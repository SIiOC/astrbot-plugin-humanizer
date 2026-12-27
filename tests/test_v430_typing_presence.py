"""v4.3.0 QQ 输入状态（TypingPresence）测试。

覆盖：能力探测（私聊/平台/bot）、首帧发送、按间隔补发、最长时限、
停止取消、协议端不支持时禁用、启动替换旧会话，以及 main.py/schema 接线。
"""

import asyncio
import json
import sys
from pathlib import Path

import pytest

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from humanizer_core.typing_presence import (
    EVENT_TYPE_TYPING,
    MIN_INTERVAL,
    TypingPresence,
)


class FakeBot:
    """记录 call_action 调用；可注入固定异常。"""

    def __init__(self, error: Exception | None = None):
        self.calls: list[tuple[str, dict]] = []
        self.error = error

    async def call_action(self, action: str, **params):
        if self.error is not None:
            raise self.error
        self.calls.append((action, params))
        return {"status": "ok"}


class FakeEvent:
    def __init__(
        self,
        *,
        platform: str = "aiocqhttp",
        private: bool = True,
        uid: str = "10001",
        umo: str = "aiocqhttp:FriendMessage:10001",
        bot=None,
        platform_id: str = "qq_main",
        self_id: str = "",
    ):
        self.platform = platform
        self.private = private
        self.uid = uid
        self.unified_msg_origin = umo
        self.bot = bot
        self.platform_id = platform_id
        self.self_id = self_id

    def get_platform_name(self):
        return self.platform

    def get_platform_id(self):
        return self.platform_id

    def get_self_id(self):
        return self.self_id

    def is_private_chat(self):
        return self.private

    def get_sender_id(self):
        return self.uid


class FakeClock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


def run(coro):
    return asyncio.run(coro)


def _assert_send(call, user_id: str):
    action, params = call
    assert action == "set_input_status"
    assert params == {"user_id": user_id, "event_type": EVENT_TYPE_TYPING}


# ----------------------------------------------------------------------
# 能力探测
# ----------------------------------------------------------------------
def test_resolve_target_private_aiocqhttp():
    bot = FakeBot()
    event = FakeEvent(bot=bot)
    assert TypingPresence.resolve_target(event) == (bot, "10001", "qq_main", "")


@pytest.mark.parametrize(
    "overrides",
    [
        {"platform": "telegram"},  # 非 OneBot v11
        {"private": False},  # 群聊
        {"uid": "u_6_abc"},  # 非 QQ 号
        {"uid": ""},
        {"bot": None},
        {"bot": object()},  # 无 call_action
    ],
)
def test_resolve_target_rejects(overrides):
    kwargs = {"bot": FakeBot()}
    kwargs.update(overrides)
    event = FakeEvent(**kwargs)
    assert TypingPresence.resolve_target(event) is None


# ----------------------------------------------------------------------
# 发送与刷新
# ----------------------------------------------------------------------
def test_start_sends_immediately():
    bot = FakeBot()
    event = FakeEvent(bot=bot)
    presence = TypingPresence()

    async def scenario():
        assert await presence.start(event) is True
        await presence.stop()

    run(scenario())
    assert len(bot.calls) == 1
    _assert_send(bot.calls[0], "10001")
    assert presence.active is False


def test_refresh_loop_sends_until_deadline():
    bot = FakeBot()
    clock = FakeClock()

    async def fake_sleep(seconds):
        clock.now += seconds
        await asyncio.sleep(0)

    presence = TypingPresence(sleep=fake_sleep, clock=clock)
    event = FakeEvent(bot=bot)

    async def scenario():
        assert await presence.start(event, interval=1.0, max_seconds=3.0) is True
        for _ in range(50):
            if not presence.active:
                break
            await asyncio.sleep(0)

    run(scenario())
    # t=0 首帧 + t=1、t=2 两次补发；t=3 到时限即停
    assert len(bot.calls) == 3
    for call in bot.calls:
        _assert_send(call, "10001")
    assert presence.active is False


def test_interval_clamped_to_minimum():
    bot = FakeBot()
    presence = TypingPresence()
    event = FakeEvent(bot=bot)

    async def scenario():
        await presence.start(event, interval=0.2)
        interval = presence._interval  # noqa: SLF001 - 断言夹取
        await presence.stop()
        return interval

    assert run(scenario()) == pytest.approx(MIN_INTERVAL)


class _BlockingSleep:
    """进入 sleep 后阻塞，直到被取消，用于验证 stop 能打断刷新。"""

    def __init__(self, clock: FakeClock):
        self.clock = clock
        self.entered = asyncio.Event()
        self.release = asyncio.Event()

    async def __call__(self, seconds):
        self.entered.set()
        await self.release.wait()
        self.clock.now += seconds


def test_stop_cancels_pending_refresh():
    bot = FakeBot()
    clock = FakeClock()

    async def scenario():
        blocker = _BlockingSleep(clock)
        presence = TypingPresence(sleep=blocker, clock=clock)
        event = FakeEvent(bot=bot)
        assert await presence.start(event, interval=1.0, max_seconds=60.0) is True
        await asyncio.wait_for(blocker.entered.wait(), timeout=2.0)
        assert presence.active is True
        await presence.stop()
        assert presence.active is False
        return presence

    presence = run(scenario())
    assert len(bot.calls) == 1
    assert presence.session_key == ""


def test_start_replaces_previous_session():
    bot = FakeBot()

    async def scenario():
        presence = TypingPresence()
        first = FakeEvent(bot=bot, uid="111", umo="aiocqhttp:FriendMessage:111")
        second = FakeEvent(bot=bot, uid="222", umo="aiocqhttp:FriendMessage:222")
        assert await presence.start(first, interval=60.0, max_seconds=60.0) is True
        assert await presence.start(second, interval=60.0, max_seconds=60.0) is True
        key = presence.session_key
        await presence.stop()
        return key

    assert run(scenario()) == "aiocqhttp:FriendMessage:222"
    _assert_send(bot.calls[0], "111")
    _assert_send(bot.calls[1], "222")


# ----------------------------------------------------------------------
# 异常与禁用
# ----------------------------------------------------------------------
def test_action_not_supported_disables():
    """动作确实不被支持时应禁用（v4.3.3 起用 NapCat 真实返回形态）。"""
    bot = FakeBot(error=Exception("不支持的Api set_input_status"))
    event = FakeEvent(bot=bot)

    async def scenario():
        presence = TypingPresence()
        first = await presence.start(event)
        second = await presence.start(event)
        await presence.stop()
        return presence, first, second

    presence, first, second = run(scenario())
    assert first is True  # 首帧失败只记录，start 本身成功
    assert second is False  # 该平台已禁用
    assert presence.is_disabled("qq_main") is True


def test_transient_error_does_not_disable():
    bot = FakeBot(error=Exception("network timeout"))
    event = FakeEvent(bot=bot)

    async def scenario():
        presence = TypingPresence()
        assert await presence.start(event) is True
        disabled = presence.is_disabled("qq_main")
        await presence.stop()
        return disabled

    assert run(scenario()) is False
    assert bot.calls == []


def test_douyin_failure_does_not_disable_qq():
    """回归：抖音桥（同为 aiocqhttp 类型）不支持该动作时，只禁抖音，QQ 不受影响。

    实测根因：旧进程级布尔禁用被抖音 "not found" 污染后，QQ 永远不再发送。

    v4.3.7（R7-P0）：live 版加了平台白名单（`_platform_may_support`），
    只认 "qq"/"napcat" 关键字，所以抖音在 `resolve_target` 阶段就被跳过，
    `start()` 返回 False 而**不会**进入禁用流程。断言随之调整——但核心回归
    不变：**抖音侧的失败绝不能让 QQ 被禁用**。
    """
    douyin_bot = FakeBot(error=Exception("不支持的Api set_input_status"))
    qq_bot = FakeBot()
    douyin_event = FakeEvent(
        bot=douyin_bot,
        uid="900000000001",
        umo="douyin_onebot:FriendMessage:900000000001",
        platform_id="douyin_onebot",
    )
    qq_event = FakeEvent(bot=qq_bot, platform_id="qq_main")

    async def scenario():
        presence = TypingPresence()
        # v4.3.7：抖音不在平台白名单内 → 直接跳过，不发起调用也不被禁用
        started = await presence.start(douyin_event)
        # QQ 不受影响，仍可正常启动并发送
        assert await presence.start(qq_event) is True
        await presence.stop()
        return started, presence

    started, presence = run(scenario())
    # 抖音被平台闸门跳过（未发起调用，也未被禁用）
    assert started is False
    assert douyin_bot.calls == []
    assert presence.is_disabled("douyin_onebot") is False
    # QQ 始终可用
    assert presence.is_disabled("qq_main") is False
    assert len(qq_bot.calls) == 1
    _assert_send(qq_bot.calls[0], "10001")


def test_api_not_available_backs_off_instead_of_disabling():
    """v4.3.7（R7-P0）核心回归：ApiNotAvailable 是连接竞态，不得停用平台。

    真实语义见 aiocqhttp/api_impl.py：反向 WS 未注册/重连中/self_id 路由不到时
    都会 `raise ApiNotAvailable`，属**可恢复**错误。旧 v4.3.4 把它判为「动作不
    支持」，旧实现曾因此将平台连续误停用 110 分钟。
    现改为指数退避：平台不禁用，退避 5s→10s→…→60s 封顶。
    """
    from aiocqhttp.exceptions import ApiNotAvailable

    bot = FakeBot(error=ApiNotAvailable())
    event = FakeEvent(bot=bot, platform_id="qq_main")

    async def scenario():
        presence = TypingPresence()
        await presence.start(event)
        await presence.stop()
        return presence

    presence = run(scenario())
    # 关键断言：平台**没有**被禁用
    assert presence.is_disabled("qq_main") is False
    # 但确实进入了退避
    assert presence._backoff_level.get("qq_main", 0) >= 1
    assert presence._backoff_until.get("qq_main") is not None


def test_unsupported_action_still_disables_platform():
    """对照：真正「动作不支持」仍应停用平台（不能因为修 P0-1 而放过它）。"""
    bot = FakeBot(error=Exception("不支持的Api set_input_status"))
    event = FakeEvent(bot=bot, platform_id="qq_main")

    async def scenario():
        presence = TypingPresence()
        await presence.start(event)
        await presence.stop()
        return presence

    presence = run(scenario())
    assert presence.is_disabled("qq_main") is True


def test_self_id_passed_for_routing():
    """多账号反向 WS：显式 self_id 随 call_action 传出，供后台任务选路。"""
    bot = FakeBot()
    event = FakeEvent(bot=bot, self_id="20001")
    presence = TypingPresence()

    async def scenario():
        assert await presence.start(event) is True
        await presence.stop()

    run(scenario())
    assert len(bot.calls) == 1
    action, params = bot.calls[0]
    assert action == "set_input_status"
    assert params == {
        "user_id": "10001",
        "event_type": EVENT_TYPE_TYPING,
        "self_id": "20001",
    }


# ----------------------------------------------------------------------
# 接线（main.py / schema 契约）
# ----------------------------------------------------------------------
def test_main_wiring_and_schema_keys():
    source = (_ROOT / "main.py").read_text(encoding="utf-8")
    assert "TypingPresence()" in source
    assert "self._typing_presence.start(" in source
    # v4.3.1（W1）：无条件 stop() 仅保留给 terminate；延迟钩子四处 +
    # after_message_sent + 流式补停均改为会话匹配 stop_for。
    assert "self._typing_presence.stop()" in source
    assert source.count("self._typing_presence.stop()") == 1
    # 延迟钩子统一 finally 收口 + after_message_sent + 流式补停共 3 处 stop_for
    assert source.count("self._typing_presence.stop_for(") >= 3
    assert "from humanizer_core.typing_presence import TypingPresence" in source
    presence_source = (
        _ROOT / "humanizer_core" / "typing_presence.py"
    ).read_text(encoding="utf-8")
    assert "async def stop_for(self, session_key: str)" in presence_source

    schema = json.loads((_ROOT / "_conf_schema.json").read_text(encoding="utf-8"))
    items = schema["typing"]["items"]
    assert items["presence_enable"]["default"] is True
    assert items["presence_enable"]["type"] == "bool"
    assert items["presence_interval"]["type"] == "float"
    assert items["presence_interval"]["default"] == pytest.approx(4.0)
    assert items["presence_max_seconds"]["type"] == "float"
