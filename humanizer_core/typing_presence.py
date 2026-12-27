"""QQ「对方正在输入…」状态发送器（v4.3.0）。

NapCat 扩展动作 ``set_input_status`` 可以把输入状态推给对方（仅私聊 C2C）：
``{"user_id": "<QQ号>", "event_type": 1}``。QQ 客户端的指示器按 TTL 自动
消失，想让它持续显示到回复发出，只能按固定间隔反复补发。

历史：v3.4.0 曾实现过该能力（广播给伴侣插件），2026-09-02 在
QQ 9.9.32 + NapCat 4.18.19 上实测双向都不传播（连真人打字也不显示），
v3.4.2 以「腾讯侧限制」结论移除。2026-11-13 在 NapCat 4.18.41 上重新
实测：接口返回 ``retcode=0``，对方 QQ 客户端确实显示「对方正在输入…」，
故在 v4.3.0 以「插件自主发送」的形式恢复。仅私聊、且平台为
``aiocqhttp``（OneBot v11）时生效。

实现要点：
- 单实例只保留一个活跃会话，新会话开始前先停旧的；
- 首次立即发一次，之后每 ``interval`` 秒补发，最长 ``max_seconds``；
- 纯 asyncio 实现，时钟与 sleep 可注入以便测试；日志走 astrbot.api。

v4.3.1 加固（W1/W2/W4）：
- start/stop 由 asyncio.Lock 串行化，并发 start 不再互相覆写字段/任务引用；
- 刷新循环以参数绑定 (bot, user_id, interval)，不再读 self 的可变会话字段，
  失去引用的旧任务不会向新会话错发；stop/terminate 取消全部自己创建的任务；
- 新增 stop_for(session_key)：仅会话匹配才停（空 key 不匹配任何会话），
  供延迟钩子按事件会话精确停止；stop() 保留无条件语义；
- 会话标识统一取 unified_msg_origin，不再以 user_id 兜底（空 umo 无会话
  身份，stop_for 不会误停其它会话）。

v4.3.1 修复（多平台污染 + 多账号路由，实测根因）：
- **按平台禁用**：``aiocqhttp`` 是适配器*类型*，QQ 与其它 OneBot 桥接平台
  可能共用它。旧实现用进程级布尔 ``_disabled``，某个不支持 set_input_status
  的桥接平台返回 "not found" 后会把整个进程禁用，连带 QQ 永远不再发送。改为按
  ``platform_id`` 集合禁用——单个平台失败只禁该平台，QQ 不受影响。
- **显式 self_id 路由**：aiocqhttp 反向 WS 在「后台刷新任务」里已脱离
  Quart 请求上下文（event_ws 失效），同时挂着 QQ+抖音两条连接时无法
  自动选路 → ApiNotAvailable，首帧之后的补发全部失败。call_action 显式
  传 ``self_id``（bot 自身 ID）即可稳定路由到对应连接，与上下文无关。
"""

from __future__ import annotations

import asyncio
import time
from typing import Any, Callable

from astrbot.api import logger

# 输入状态事件类型：1 = 正在输入（NapCat/QQ 内核唯一已确认的取值）
EVENT_TYPE_TYPING = 1

DEFAULT_INTERVAL = 4.0
DEFAULT_MAX_SECONDS = 150.0
MIN_INTERVAL = 1.0

# v4.3.2（P2-2）/ v4.3.3（R6-P1+R6-O1）：禁用判定。
#
# 判定「动作不被支持」不能用宽泛字符串匹配：ActionFailed.__str__ 会把
# message/wording 一并渲染，`Action set_input_status failed: group not found`
# 这类「按目标不存在」会被误判为动作不支持，从而误禁整平台（R6 实测 6 例）。
#
# 权威依据（NapCat 4 源码 napcat.mjs 动作分发层）：
#   if (!handler) return Rt.error("不支持的Api " + action, 1404)
# 即**未知动作的 retcode 为 1404 且消息为「不支持的Api <动作>」**。而 1404
# 在 NapCat 错误码表中同时表示「资源不存在」，故不能只看 retcode。
#
# 因此采用「retcode + 文案语义」双条件：
#   1) 能拿到 retcode：必须为 1404（NapCat）或 10002（OneBot 12 Unsupported
#      Action），且消息需指向动作不支持（或不含按目标实体词）；
#   2) 拿不到 retcode：退回严格的「不支持的Api/unsupported action」+ 动作名，
#      并排除一切按目标实体词（user/group/friend/member/target/account/uid）。
_ACTION_NAME = "input_status"
# 明确表示「该动作未被实现」的文案特征
_UNSUPPORTED_MARKERS = (
    "不支持的api",
    "不支持的接口",
    "unsupported api",
    "unsupported action",
    "unknown action",
    "not implemented",
)
# 按「目标实体」不存在的措辞——属业务失败，绝不禁用平台
_TARGET_MARKERS = (
    "user",
    "group",
    "friend",
    "member",
    "target",
    "account",
    "uid",
    "uin",
)
# 已知表示「动作不被支持」的返回码
_UNSUPPORTED_RETCODES = (1404, 10002)
# 禁用后多久自动恢复探测一次（秒）
DISABLE_RETRY_SECONDS = 600.0

# v4.3.7（R7 复核）：ApiNotAvailable 的真实语义是「本次调用没有可用连接」，
# 不是「协议端不支持该动作」。权威依据 aiocqhttp/api_impl.py:129-142：
#   api_ws = self._api_clients.get(str(params['self_id']))  ... 
#   if not api_ws: raise ApiNotAvailable
# 即反向 WS 连接尚未注册、断线重连中、或 self_id 路由不到时抛出，
# **属于可恢复的连接竞态**。把它当作能力缺失而停用平台 600s 是错的
# （实测曾因此将平台连续停用 110 分钟）。
# 正确处置：本次发送跳过，按指数退避短暂静默本平台，退避结束自动恢复。
API_BACKOFF_BASE_SECONDS = 5.0
API_BACKOFF_MAX_SECONDS = 60.0


def _error_text(error) -> str:
    """取异常的可判定文本：优先 message/wording 字段，退回 str()。"""
    result = getattr(error, "result", None)
    if isinstance(result, dict):
        parts = [
            str(result.get(key) or "")
            for key in ("message", "wording", "error")
        ]
        text = " ".join(p for p in parts if p).strip()
        if text:
            return text
    return str(error or "")


def _is_unsupported_action_error(error) -> bool:
    """动作是否「不被支持」（而非一次业务失败）。

    Args:
        error: 捕获到的异常对象，或错误文本（测试/日志兼容）。

    Returns:
        仅当可确证「该动作未被实现」时返回 True。
    """
    # v4.3.7（R7-P0）：连接类错误一律**不**判为「动作不支持」。
    # 旧 v4.3.4 在此处 `if _is_api_not_available(error): return True`，
    # 把可恢复的连接竞态误判为能力缺失，实测曾长时间误停用平台。
    if _is_connection_unavailable_error(error):
        return False
    text = error if isinstance(error, str) else _error_text(error)
    lowered = (text or "").lower()
    if not lowered:
        return False
    # 按目标实体不存在的措辞优先否决（业务失败，不是能力问题）
    if any(marker in lowered for marker in _TARGET_MARKERS):
        return False
    retcode = getattr(error, "retcode", None)
    if not isinstance(retcode, int):
        result = getattr(error, "result", None)
        raw = result.get("retcode") if isinstance(result, dict) else None
        retcode = raw if isinstance(raw, int) else None
    if retcode is not None:
        # 拿到结构化返回码：必须是「动作不支持」的码，且文案不否认
        if retcode not in _UNSUPPORTED_RETCODES:
            return False
        return any(m in lowered for m in _UNSUPPORTED_MARKERS) or (
            _ACTION_NAME in lowered
        )
    # 无返回码：必须同时有「不支持」语义 + 动作名，才认定
    has_marker = any(m in lowered for m in _UNSUPPORTED_MARKERS)
    return has_marker and _ACTION_NAME in lowered


def _is_api_not_available(error) -> bool:
    """是否 ApiNotAvailable（本次调用没有可用连接）。

    同时按类型名与文案判定：宿主可能抛 astrbot 的 ApiNotAvailable，
    也可能在包装后只保留类名；文案为空时只能靠类型名。
    """
    if isinstance(error, str):
        return "apinotavailable" in error.replace(" ", "").lower()
    for cls in type(error).__mro__:
        if cls.__name__.lower() == "apinotavailable":
            return True
    return False


def _is_connection_unavailable_error(error) -> bool:
    """是否「本次没有可用连接/连接断线」这类**可恢复**错误。

    v4.3.7（R7-P0）：此前把 ApiNotAvailable 并入「动作不支持」，
    导致一次连接竞态就把整个平台停用 600s。真实语义见模块顶部注释。
    这里单列出来，交给指数退避处理，绝不进入「禁用平台」分支。

    同时收 NetworkError（网络错误）与超时类文案——它们同样是可恢复的，
    旧实现把它们只当作「下轮重试」虽然方向对，但没有退避，会每 4s 刷一次。

    判定双路（文案 + 类型名）：`NetworkError("ws closed")` 的 str() 只有
    "ws closed"，不含类名，只靠文案会漏。
    """
    if _is_api_not_available(error):
        return True
    if not isinstance(error, str):
        for cls in type(error).__mro__:
            if cls.__name__.lower() in ("networkerror", "apierror"):
                return True
    text = (error if isinstance(error, str) else str(error or "")).lower()
    return any(
        marker in text
        for marker in ("networkerror", "network error", "websocket", "timeout", "timed out")
    )



# 已知不支持 NapCat set_input_status 的非 QQ 桥接平台关键字（即使走 aiocqhttp 适配器）。
# v4.3.13（D-1）：改为黑名单跳过已知非 QQ 桥接平台，未知或默认 aiocqhttp/onebot
# platform_id 允许首次探测（若协议端确实不支持，仍由 _is_unsupported_error 按平台自动停用）。
_UNSUPPORTED_PLATFORM_HINTS = (
    "douyin",
    "tiktok",
    "wechat",
    "wecom",
    "telegram",
    "discord",
    "lark",
    "feishu",
    "dingtalk",
    "slack",
    "bilibili",
    "line",
    "matrix",
)


def _platform_may_support(platform_id: str) -> bool:
    """该 platform_id 是否可能支持 set_input_status。

    仅前置跳过已知的非 QQ 桥接平台（抖音/微信/Telegram/Discord 等）；
    默认 ``aiocqhttp`` / ``onebot`` 或自定义 QQ 实例名允许首次探测，
    不支持时由错误判定自动按平台停用。
    """
    pid = str(platform_id or "").strip().lower()
    if not pid:
        return True
    return not any(h in pid for h in _UNSUPPORTED_PLATFORM_HINTS)


class TypingPresence:
    """管理单个会话的「对方正在输入…」发送与停止。

    Args:
        sleep: asyncio.sleep 的替代（测试注入），签名 ``async (seconds)``。
        clock: 单调时钟替代（测试注入），签名 ``() -> float``。
    """

    def __init__(
        self,
        *,
        sleep: Callable[[float], Any] | None = None,
        clock: Callable[[], float] | None = None,
    ) -> None:
        self._sleep = sleep or asyncio.sleep
        self._clock = clock or time.monotonic
        self._task: asyncio.Task | None = None
        # v4.3.1（W2）：start/stop 串行锁 + 全部自建任务的引用集。
        self._lock = asyncio.Lock()
        self._tasks: set[asyncio.Task] = set()
        self._bot: Any = None
        self._user_id: str = ""
        self._session_key: str = ""
        self._interval: float = DEFAULT_INTERVAL
        # v4.3.1（多平台污染修复）：按 platform_id 禁用，而非进程级布尔。
        # 某个平台（如抖音桥）不支持该动作时只禁用它自己，不连带其它平台。
        self._disabled_platforms: set[str] = set()
        # v4.3.2（P2-2）：禁用时刻，用于 DISABLE_RETRY_SECONDS 后的自动恢复探测。
        self._disabled_at: dict[str, float] = {}
        # v4.3.7（R7-P0）：连接类错误的指数退避（按平台）。
        # 与 _disabled_at 语义不同：那个是「能力缺失，长时间停用」，
        # 这个是「连接暂不可用，短暂静默后自动恢复」，不会禁用平台。
        self._backoff_until: dict[str, float] = {}
        self._backoff_level: dict[str, int] = {}
        self._sends: int = 0

    # ------------------------------------------------------------------
    # 只读状态
    # ------------------------------------------------------------------
    def is_disabled(self, platform_id: str) -> bool:
        """指定平台是否因不支持 set_input_status 而被禁用。"""
        return str(platform_id or "") in self._disabled_platforms

    def _disable_expired(self, platform_id: str) -> bool:
        """v4.3.2（P2-2）：该平台的禁用是否已到期（可恢复探测）。"""
        ts = self._disabled_at.get(str(platform_id or ""))
        if ts is None:
            return True
        return (self._clock() - ts) >= DISABLE_RETRY_SECONDS

    @property
    def active(self) -> bool:
        """当前是否有活跃的刷新循环。"""
        return bool(self._task is not None and not self._task.done())

    @property
    def sends(self) -> int:
        """本实例累计成功发送次数（调试/统计用）。"""
        return self._sends

    @property
    def session_key(self) -> str:
        """当前活跃会话标识（umo），空串表示无活跃会话。"""
        return self._session_key

    # ------------------------------------------------------------------
    # 能力探测
    # ------------------------------------------------------------------
    @staticmethod
    def resolve_target(event: Any) -> tuple[Any, str, str, str] | None:
        """解析事件对应的 (bot, QQ号, platform_id, self_id)。

        仅接受：平台类型 aiocqhttp、私聊会话、发送者 id 为纯数字、bot 具备
        通用 ``call_action``。任一条件不满足返回 ``None``（静默跳过）。
        platform_id 用于按平台禁用；self_id 用于多账号反向 WS 显式路由。
        """
        try:
            if event is None:
                return None
            if event.get_platform_name() != "aiocqhttp":
                return None
            if not event.is_private_chat():
                return None
            get_pid = getattr(event, "get_platform_id", None)
            platform_id = str(get_pid() or "") if callable(get_pid) else ""
            # v4.3.4：能力前置判断。set_input_status 是 NapCat 对 QQ 的扩展动作，
            # 抖音等同样跑在 aiocqhttp 适配器上的平台并不具备。仅靠「失败后禁用」
            # 会让每个新会话先白跑一轮（实测每 4s 刷 ApiNotAvailable）。
            # 这里按 platform_id 白名单直接跳过，未知平台仍允许探测一次再由
            # 错误判定兜底（保留将来其它协议端支持该动作的可能）。
            if platform_id and not _platform_may_support(platform_id):
                return None
            user_id = str(event.get_sender_id() or "").strip()
            if not user_id.isdigit():
                return None
            bot = getattr(event, "bot", None)
            if bot is None or not callable(getattr(bot, "call_action", None)):
                return None
            get_sid = getattr(event, "get_self_id", None)
            self_id = str(get_sid() or "") if callable(get_sid) else ""
            return bot, user_id, platform_id, self_id
        except Exception:  # noqa: BLE001
            return None

    # ------------------------------------------------------------------
    # 生命周期
    # ------------------------------------------------------------------
    async def start(
        self,
        event: Any,
        *,
        interval: float = DEFAULT_INTERVAL,
        max_seconds: float = DEFAULT_MAX_SECONDS,
    ) -> bool:
        """开始向该私聊会话发送输入状态。

        Returns:
            是否已开始（条件不满足/该平台已禁用时返回 False，不抛异常）。
        """
        target = self.resolve_target(event)
        if target is None:
            return False
        bot, user_id, platform_id, self_id = target
        # v4.3.2（P2-2）：禁用不是永久的——到期后自动恢复探测一次。
        if platform_id in self._disabled_platforms:
            if not self._disable_expired(platform_id):
                return False
            self._disabled_platforms.discard(platform_id)
            self._disabled_at.pop(platform_id, None)
            logger.info(
                f"[TypingPresence] 平台 {platform_id or '(未知)'} 禁用到期，重新探测"
            )
        # v4.3.1（W4）：会话标识统一取 umo，不再以 user_id 兜底。
        session_key = str(getattr(event, "unified_msg_origin", "") or "")
        # v4.3.1（W2）：整个「停旧→设字段→首帧→建任务」在锁内完成。
        async with self._lock:
            await self._stop_locked()
            try:
                self._bot = bot
                self._user_id = user_id
                self._session_key = session_key
                self._interval = max(MIN_INTERVAL, float(interval or DEFAULT_INTERVAL))
                # v4.3.13（P2）：退避窗口内不再硬发首帧，交由 _loop 等退避到期再试。
                if self._backoff_until.get(platform_id, 0.0) <= self._clock():
                    await self._send_once(bot, user_id, platform_id, self_id)
                task = asyncio.create_task(
                    self._loop(
                        bot,
                        user_id,
                        self._interval,
                        max(1.0, float(max_seconds or DEFAULT_MAX_SECONDS)),
                        platform_id,
                        self_id,
                    ),
                    name="humanizer-typing-presence",
                )
                self._task = task
                self._tasks.add(task)
                task.add_done_callback(self._tasks.discard)
                return True
            except Exception as e:  # noqa: BLE001
                logger.debug(f"[TypingPresence] 启动失败(忽略): {e}")
                await self._stop_locked()
                return False

    async def stop(self) -> None:
        """无条件停止刷新循环（terminate / start 替换用）。

        不发送「停止输入」，QQ 侧 TTL 自动消失。
        """
        async with self._lock:
            await self._stop_locked()

    async def stop_for(self, session_key: str) -> None:
        """v4.3.1（W1）：仅当会话匹配时停止；空 key 不匹配任何会话。"""
        key = str(session_key or "")
        if not key:
            return
        async with self._lock:
            if self._session_key != key:
                return
            await self._stop_locked()

    async def _stop_locked(self) -> None:
        """停全部自建任务并清空会话字段（调用方必须已持有 self._lock）。"""
        tasks = list(self._tasks)
        self._tasks.clear()
        self._task = None
        self._bot = None
        self._user_id = ""
        self._session_key = ""
        for task in tasks:
            if not task.done():
                task.cancel()
        for task in tasks:
            try:
                await task
            except asyncio.CancelledError:
                pass
            except Exception:  # noqa: BLE001
                pass

    # ------------------------------------------------------------------
    # 内部
    # ------------------------------------------------------------------
    async def _send_once(
        self, bot: Any, user_id: str, platform_id: str, self_id: str
    ) -> None:
        # v4.3.1（W2）：目标以参数绑定，不再读 self._bot/self._user_id。
        if bot is None or not user_id:
            return
        params: dict[str, Any] = {
            "user_id": user_id,
            "event_type": EVENT_TYPE_TYPING,
        }
        # v4.3.1（多账号路由）：显式 self_id，后台任务脱离请求上下文也能选路。
        if self_id:
            params["self_id"] = self_id
        try:
            result = bot.call_action("set_input_status", **params)
            if asyncio.iscoroutine(result) or isinstance(result, asyncio.Future):
                await result
            self._sends += 1
            # v4.3.7：成功后清退避，避免一次抖动长期抬高间隔。
            self._backoff_until.pop(platform_id, None)
            self._backoff_level.pop(platform_id, None)
        except Exception as e:  # noqa: BLE001
            # v4.3.3（R6-P1/O1）：传异常对象而非字符串，以便读 retcode 结构化判定。
            if _is_unsupported_action_error(e):
                self._disabled_platforms.add(platform_id)
                self._disabled_at[platform_id] = self._clock()
                # v4.3.2（P2-1）：记录触发错误原文，便于实机核验（此前缺失
                # 原文，导致一轮审查把测试夹具串误当成实机失败）。
                logger.info(
                    f"[TypingPresence] 平台 {platform_id or '(未知)'} 不支持 "
                    f"set_input_status，已对该平台停用（不影响其它平台；"
                    f"{int(DISABLE_RETRY_SECONDS)}s 后自动重探测）；触发错误={e!r}"
                )
            elif _is_connection_unavailable_error(e):
                # v4.3.7（R7-P0）：连接暂不可用 → 指数退避，不禁用平台。
                level = self._backoff_level.get(platform_id, 0) + 1
                self._backoff_level[platform_id] = level
                delay = min(
                    API_BACKOFF_BASE_SECONDS * (2 ** (level - 1)),
                    API_BACKOFF_MAX_SECONDS,
                )
                self._backoff_until[platform_id] = self._clock() + delay
                logger.debug(
                    f"[TypingPresence] 平台 {platform_id or '(未知)'} 连接暂不可用"
                    f"（第 {level} 次），退避 {delay:.0f}s 后重试；触发错误={e!r}"
                )
            else:
                # v4.3.2（P3）：repr 兼容 ApiNotAvailable 这类空消息异常。
                logger.debug(f"[TypingPresence] 发送输入状态失败(下轮重试): {e!r}")

    async def _loop(
        self,
        bot: Any,
        user_id: str,
        interval: float,
        max_seconds: float,
        platform_id: str,
        self_id: str,
    ) -> None:
        # v4.3.1（W2）：目标全部参数绑定；_disabled_platforms 为按平台共享标记。
        clock = self._clock
        deadline = clock() + max_seconds
        try:
            while platform_id not in self._disabled_platforms:
                remaining = deadline - clock()
                if remaining <= 0:
                    break
                # v4.3.7（R7-P0）：连接类错误退避期间不发送，也不空转——
                # 直接按剩余退避时长等待，避免每 4s 刷一次失败。
                backoff = self._backoff_until.get(platform_id, 0.0) - clock()
                if backoff > 0:
                    await self._sleep(float(min(backoff, remaining)))
                    if platform_id in self._disabled_platforms or clock() >= deadline:
                        break
                    # v4.3.13（P2）：退避睡完直接发下一帧，避免 backoff + interval 双睡。
                    await self._send_once(bot, user_id, platform_id, self_id)
                    continue
                await self._sleep(float(min(interval, max(0.0, deadline - clock()))))
                if platform_id in self._disabled_platforms or clock() >= deadline:
                    break
                await self._send_once(bot, user_id, platform_id, self_id)
        except asyncio.CancelledError:
            raise
        except Exception as e:  # noqa: BLE001
            logger.debug(f"[TypingPresence] 刷新循环异常结束: {e}")
        finally:
            if self._task is asyncio.current_task():
                self._task = None
