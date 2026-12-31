# -*- coding: utf-8 -*-
"""主动消息状态容器与持久化（v4.0 Phase 6 第一片）。

从 `main.HumanizerPlugin` 下沉 load/save 与五个状态字典的持有，保持
`proactive_state.json` 的 v3 结构与全部既有语义：

- 五个字典：triggers / unanswered / last_user_ts / followups / topic_used
- 过期触发点顺延一个周期（**非**自适应延迟，与旧实现逐字一致）
- 过期追问顺延一个追问周期（随机区间）
- topic_used 剪枝 30 天外条目
- 写入恒为 v3（`v` 键，非 version），tmp + os.replace 原子替换

`main` 侧仍持有同名属性，但**绑定到本容器持有的同一 dict 对象**（非副本），
因此现有 hook/命令对 `self._next_trigger_ts[...]` 等的读写与持久化天然一致。

不依赖 AstrBot：clock / randint / 配置读取 / 日志均为注入依赖，可离线单测。
"""

from __future__ import annotations

import json
import math
import os
import time
from pathlib import Path
from typing import Any, Callable, Optional

from humanizer_core.emotion import (
    DEFAULT_COLD_WAR_THRESHOLDS_DAYS,
    cold_war_stage,
    cold_war_stage_rank,
    parse_thresholds_days,
)
from humanizer_core.proactive import (
    RECENT_SENT_MAX_PER_SESSION,
    arm_followup_decision,
    compute_next_delay,
    compute_next_delay_adaptive,
    parse_proactive_extras,
    parse_proactive_state,
    parse_recent_sent,
)

# 预置话题使用记录的保留窗口（天）：超期不恢复，防状态文件无限增长
_TOPIC_KEEP_DAYS = 30


class _RandIntAdapter:
    """把注入的 randint 端口适配成 random.Random 形态（compute_next_delay 只用 randint）。

    v4.3.9：让 `ProactiveState(randint=...)` 的注入真正决定常规重排间隔，
    排程可离线复现（此前注入只影响追问延迟，常规间隔仍取全局 random）。
    """

    def __init__(self, randint_fn: Callable[[int, int], int]) -> None:
        self._fn = randint_fn

    def randint(self, a: int, b: int) -> int:  # noqa: D401 - 模拟 random.Random API
        return int(self._fn(a, b))


class ProactiveState:
    """持有主动消息运行时状态并负责其磁盘往返。"""

    def __init__(
        self,
        *,
        state_file: str | os.PathLike[str] | None = None,
        config_getter: Optional[Callable[..., Any]] = None,
        # v4.3.1（A3）：emotion 组专用读取端口，签名 (key, default=None)->Any，
        # 与 config_getter 相同。emotion_enable/emotion_cold_war/
        # cold_war_thresholds_days 属 emotion 组，经 proactive 组 getter 读取
        # 会恒回落默认（cold_withdraw 恒 False）。None 时回落 config_getter
        # 保持向后兼容；main 侧注入 _emo getter。
        emotion_config_getter: Optional[Callable[..., Any]] = None,
        logger: Any = None,
        clock: Callable[[], float] = time.time,
        randint: Callable[[int, int], int] | None = None,
        followup_decision: Optional[Callable[..., Any]] = None,
        sulky_feed: Optional[Callable[[Any], Any]] = None,
        cold_withdraw_detector: Optional[Callable[..., str]] = None,
    ) -> None:
        self.state_file = Path(state_file) if state_file else None
        self._config = config_getter
        self._emotion_config = emotion_config_getter  # v4.3.1（A3）
        self._logger = logger
        self._clock = clock
        self._randint = randint
        # 纯判定/情绪喂点为可注入端口（不满足时安全降级），服务保持离线可测。
        self._followup_decision = (
            followup_decision if followup_decision is not None else arm_followup_decision
        )
        self._sulky_feed = sulky_feed
        self._cold_withdraw_detector = (
            cold_withdraw_detector if cold_withdraw_detector is not None else cold_war_stage
        )

        # 公开的状态字典；调用方直接持有这些对象。
        self.triggers: dict[str, float] = {}
        self.unanswered: dict[str, int] = {}
        self.last_user_ts: dict[str, float] = {}
        self.followups: dict[str, dict] = {}
        self.topic_used: dict[str, float] = {}
        # v4.3.13（C-4）：持久化多连接 aiocqhttp 会话观测到的真实 self_id，
        # 重启后未收到新消息前主动发送仍能精确路由，避免 ApiNotAvailable。
        self.umo_self_ids: dict[str, str] = {}
        # 跨天冷落弧线已触达的最高档位（与短周期 max_unanswered 解耦，用户回复即清零）
        self.cold_war_sent_stage: dict[str, str] = {}
        # v4.3.14：每会话最近已发主动消息摘要（防开场/套路复读，最多保留 5 条）
        self.recent_sent: dict[str, list[dict]] = {}

    # -- 依赖适配 ---------------------------------------------------------
    def _cfg_value(self, key: str, default: Any) -> Any:
        getter = self._config
        if getter is None:
            return default
        try:
            return getter(key, default)
        except TypeError:
            try:
                return getter(key)
            except Exception:  # noqa: BLE001
                return default
        except Exception:  # noqa: BLE001
            return default

    def _emo_value(self, key: str, default: Any) -> Any:
        """v4.3.1（A3）：emotion 组键读取；未注入专用 getter 时回落 config_getter。

        容错口径与 _cfg_value 逐字一致（TypeError 降级单参调用、异常回默认）。
        """
        getter = self._emotion_config
        if getter is None:
            return self._cfg_value(key, default)
        try:
            return getter(key, default)
        except TypeError:
            try:
                return getter(key)
            except Exception:  # noqa: BLE001
                return default
        except Exception:  # noqa: BLE001
            return default

    def _emo_bool(self, key: str, default: bool) -> bool:
        return bool(self._emo_value(key, default))

    def _cfg_int(self, key: str, default: int) -> int:
        try:
            return int(self._cfg_value(key, default))
        except (TypeError, ValueError):
            return default

    def _cfg_float(self, key: str, default: float) -> float:
        try:
            return float(self._cfg_value(key, default))
        except (TypeError, ValueError):
            return default

    def _cfg_bool(self, key: str, default: bool) -> bool:
        return bool(self._cfg_value(key, default))

    def _rand(self, lo: int, hi: int) -> int:
        if self._randint is not None:
            return int(self._randint(lo, hi))
        import random

        return random.randint(lo, hi)

    def _log(self, level: str, message: str) -> None:
        if self._logger is None:
            return
        fn = getattr(self._logger, level, None)
        if fn is not None:
            try:
                fn(message)
            except Exception:  # noqa: BLE001
                pass

    # -- 持久化 -----------------------------------------------------------
    def load(self) -> None:
        """从文件恢复状态；缺失/损坏时静默保留空状态。

        语义与旧 `_load_proactive_state` 逐字一致：过期触发点顺延一个周期
        （`compute_next_delay`，非自适应）、过期追问顺延随机周期、话题记录
        剪枝；旧扁平/v2 文件由 parse_proactive_state 自动迁移。
        """
        path = self.state_file
        if path is None or not path.exists():
            return
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            triggers, unanswered, last_user_ts = parse_proactive_state(data)
            followups, topic_used = parse_proactive_extras(data)
            now = self._clock()
            idle = self._cfg_int("silence_after_minutes", 45)
            fluc = self._cfg_int("silence_fluctuation_minutes", 15)
            for umo, ts in triggers.items():
                if ts <= now:
                    # 已过期触发点：顺延一个周期，避免重启后立即补发
                    ts = now + compute_next_delay(idle, fluc) * 60
                self.triggers[umo] = float(ts)
            self.unanswered.update(unanswered)
            self.last_user_ts.update(last_user_ts)
            fu_lo = self._cfg_int("proactive_followup_delay_min_minutes", 12)
            fu_hi = max(self._cfg_int("proactive_followup_delay_max_minutes", 20), fu_lo)
            for umo, fu in followups.items():
                if fu.get("due_ts", 0.0) <= now:
                    # 已到期的追问不立即补发：顺延一个追问周期（比常规轮轻）
                    fu["due_ts"] = now + self._rand(fu_lo, fu_hi) * 60
                self.followups[umo] = fu
            cutoff = now - _TOPIC_KEEP_DAYS * 86400
            self.topic_used.update(
                {t: ts for t, ts in topic_used.items() if ts >= cutoff}
            )
            raw_sids = data.get("umo_self_ids") if isinstance(data, dict) else None
            if isinstance(raw_sids, dict):
                for umo, sid in raw_sids.items():
                    u = str(umo or "").strip()
                    s = str(sid or "").strip()
                    if u and s and s != "astrbot":
                        self.umo_self_ids[u] = s
            raw_cw = data.get("cold_war_sent_stage") if isinstance(data, dict) else None
            if isinstance(raw_cw, dict):
                for umo, stg in raw_cw.items():
                    u = str(umo or "").strip()
                    s = str(stg or "").strip()
                    if u and cold_war_stage_rank(s) > 0:
                        self.cold_war_sent_stage[u] = s
            self.recent_sent.update(parse_recent_sent(data))
            self._log(
                "info",
                f"[Humanizer] 已恢复 {len(self.triggers)} 个会话的主动聊天状态",
            )
        except Exception as e:  # noqa: BLE001
            self._log("warning", f"[Humanizer] 加载主动聊天状态失败（忽略）: {e}")

    def save(self) -> bool:
        """原子写入 v3 状态（tmp + os.replace）；成功返回 True。

        结构兼容既有 v3 键名（v/triggers/unanswered/last_user_ts/followups/topic_used），
        v4.3.13 附加 umo_self_ids 用于重启恢复多连接 self_id。失败静默记 debug。
        """
        path = self.state_file
        if path is None:
            return False
        try:
            tmp = path.with_suffix(".json.tmp")
            payload = {
                "v": 3,
                "triggers": self.triggers,
                "unanswered": self.unanswered,
                "last_user_ts": self.last_user_ts,
                "followups": self.followups,
                "topic_used": self.topic_used,
            }
            if self.umo_self_ids:
                payload["umo_self_ids"] = self.umo_self_ids
            if self.cold_war_sent_stage:
                payload["cold_war_sent_stage"] = self.cold_war_sent_stage
            if self.recent_sent:
                payload["recent_sent"] = self.recent_sent
            tmp.write_text(
                json.dumps(
                    payload,
                    ensure_ascii=False,
                    indent=2,
                ),
                encoding="utf-8",
            )
            os.replace(tmp, path)
            return True
        except Exception as e:  # noqa: BLE001
            self._log("debug", f"[Humanizer] 保存主动聊天状态失败: {e}")
            return False


    # -- 调度状态操作（v4.0 Phase 6 第二片）-------------------------------
    def _adaptive_delay(self, unanswered: int) -> int:
        """未回复缩放后的下一周期（分钟）——三个重排入口共用（v4.3.9/R8-B）。

        此前同一个 compute_next_delay_adaptive 调用块在三处逐字重复，且倍率
        固定 min(n,3)（最高 1.9×），使 `proactive_silence_scale_cap_minutes`
        在任何合理配置下都不可达（R7-B P1-3）。现统一为：
        cap>0 → max_scale_steps=0（档数不预先封顶，由 cap 兜底）；
        cap=0（不设上限）→ 传 None 保留旧的 3 档封顶，避免间隔无界放大。
        """
        enabled = self._cfg_bool("proactive_silence_scale_enable", True)
        step = self._cfg_float("proactive_silence_scale_step", 0.3) if enabled else 0.0
        cap = self._cfg_int("proactive_silence_scale_cap_minutes", 240)
        # 注入的 randint 也要穿透到 compute_next_delay（此前该端口只影响追问延迟，
        # 常规重排始终走全局 random → 排程不可复现、也无法离线断言具体分钟数）。
        return compute_next_delay_adaptive(
            self._cfg_int("silence_after_minutes", 45),
            self._cfg_int("silence_fluctuation_minutes", 15),
            int(unanswered or 0),
            scale_step=step,
            cap_minutes=cap,
            max_scale_steps=0 if cap > 0 else None,
            rng=_RandIntAdapter(self._rand) if self._randint is not None else None,
        )

    def note_user_message(self, umo: str, now: float) -> float:
        """用户发言：清零未回复计数、记录最后发言、作废追问链、排下次触发。

        返回下次触发的延迟分钟数（调用方可用于日志/测试）。顺序与旧
        `_track_activity` 逐字一致——**先**清零计数再算延迟（v3.9.0：否则
        刚回复就吃未回复缩放）。
        """
        self.unanswered[umo] = 0
        self.last_user_ts[umo] = now
        self.cold_war_sent_stage.pop(umo, None)
        # 用户回复 → 该会话待发追问链整体作废（追问只追"没回"）
        if umo in self.followups:
            self.followups.pop(umo, None)
        delay_minutes = self._adaptive_delay(0)
        self.triggers[umo] = now + delay_minutes * 60
        return delay_minutes

    def reschedule_next(self, umo: str, now: float) -> float:
        """触发后重排下次触发（按沉默自适应缩放；未回复计数参与放大）。

        返回延迟分钟数。与旧 `_proactive_loop` 内联计算逐字一致。
        """
        delay_minutes = self._adaptive_delay(
            int(self.unanswered.get(umo, 0) or 0)
        )
        self.triggers[umo] = now + delay_minutes * 60
        return delay_minutes

    def reschedule_regular_after_followup(self, umo: str, now: float) -> float:
        """追问发送成功后，把常规时钟至少顺延一个自适应周期（v4.9.2）。

        此前追问链与常规链各自独立：常规轮在发送前就重排好下一次触发，
        追问成功不会推迟它，于是会出现「常规 → 19 分钟后追问 → 51 分钟后
        又一条常规」的密集连发。这里在追问成功后按**当前未回复计数**重算
        一个常规间隔，并只向更晚的方向取 max：

        - 不会提前既有触发（避免把用户刚回复后重排的更晚时间拉近）；
        - 用户回复会清零计数并由 `note_user_message` 重排，无需额外处理；
        - 追问本身仍按 12–20 分钟轻碰，不改变「问一次够不够」的语义。

        返回新算出的延迟分钟数（供日志/测试）。
        """
        delay_minutes = self._adaptive_delay(
            int(self.unanswered.get(umo, 0) or 0)
        )
        candidate = now + delay_minutes * 60
        existing = self.triggers.get(umo)
        if existing is None or candidate > float(existing):
            self.triggers[umo] = candidate
        return delay_minutes

    def _cold_war_retention_seconds(self) -> float:
        """v4.3.1（A1）：冷落弧线的保留窗口 =（最大阈值天数 + 1）× 86400。

        阈值经 emotion getter 读 cold_war_thresholds_days，复用
        emotion.parse_thresholds_days 的容错解析（非法/不足 2 档回落默认
        1,3,7,14）；list/tuple 先归一成逗号串；NaN/Infinity 阈值剔除，
        全非法时回落默认——保证保留窗口恒为有限正数。
        """
        raw = self._emo_value("cold_war_thresholds_days", "1,3,7,14")
        if isinstance(raw, (list, tuple)):
            raw = ",".join(str(x) for x in raw)
        ths = [v for v in parse_thresholds_days(raw) if math.isfinite(v)]
        if not ths:
            ths = list(DEFAULT_COLD_WAR_THRESHOLDS_DAYS)
        return (max(ths) + 1.0) * 86400.0

    def prune_stale(self, now: float, max_age_seconds: float = 24 * 3600) -> list[str]:
        """清理超过 max_age 未活动的会话跟踪条目；返回被清理的会话列表。

        v4.0.1：以 **last_user_ts**（用户最后发言）判过期。原先用 triggers
        （下次触发时间）判断——但 triggers 恒被重排到未来（触发即
        reschedule_next），主动开启时 `now - ts` 永远为负，死会话四表
        永不回收；只有功能关闭、触发时间停在过去时清理才碰巧生效。
        机器人自己持续发送的主动消息不算"活动"（那正是要回收的对象）。

        v4.3.1（A1）：emotion_cold_war 开启时把有效 max_age 扩为
        max(原值, 弧线最大阈值天数+1 天)——否则 24h 回收先于天级弧线
        （首档 1 天、抽离 14 天）触发，沉默会话被整体回收、弧线永不可达，
        且沉默 >24h 即永久停发（违背「抽离档也留极轻量触点」）。签名不变，
        调用点无需修改；弧线关闭时行为与旧版逐字一致。
        """
        effective_max_age = max_age_seconds
        if self._emo_bool("emotion_cold_war", False):
            effective_max_age = max(effective_max_age, self._cold_war_retention_seconds())
        stale = [
            umo for umo in set(self.triggers) | set(self.last_user_ts)
            if now - float(self.last_user_ts.get(umo, 0.0)) > effective_max_age
        ]
        for umo in stale:
            self.triggers.pop(umo, None)
            self.unanswered.pop(umo, None)
            self.last_user_ts.pop(umo, None)
            self.followups.pop(umo, None)
            self.cold_war_sent_stage.pop(umo, None)
            self.recent_sent.pop(umo, None)
            self.umo_self_ids.pop(umo, None)
        # 限制未跟踪会话（如群聊/白名单外）的 self_id 缓存，防止磁盘与内存无限增长
        if len(self.umo_self_ids) > 300:
            active_umos = set(self.triggers) | set(self.last_user_ts)
            for u in list(self.umo_self_ids):
                if len(self.umo_self_ids) <= 300:
                    break
                if u not in active_umos:
                    self.umo_self_ids.pop(u, None)
        return stale

    def drop_session(self, umo: str) -> None:
        """整体移除一个会话的全部跟踪状态（白名单外/过期回收共用）。"""
        self.triggers.pop(umo, None)
        self.unanswered.pop(umo, None)
        self.last_user_ts.pop(umo, None)
        self.followups.pop(umo, None)
        self.cold_war_sent_stage.pop(umo, None)
        self.recent_sent.pop(umo, None)
        self.umo_self_ids.pop(umo, None)

    def recent_sent_for(self, umo: str, limit: int = 4) -> list[dict]:
        """返回某会话最近已发主动消息的只读副本。"""
        rows = self.recent_sent.get(str(umo or "").strip()) or []
        lim = max(1, int(limit or 4))
        return [dict(item) for item in rows[-lim:]]

    def record_sent(
        self,
        umo: str,
        text: str,
        *,
        now: float | None = None,
        max_items: int = RECENT_SENT_MAX_PER_SESSION,
        max_chars: int = 100,
    ) -> None:
        """记录一条已确认发出的主动消息（用于后续防开场与套路重复）。"""
        u = str(umo or "").strip()
        cleaned = " ".join(str(text or "").split()).strip()
        if not u or not cleaned:
            return
        ts = round(self._clock() if now is None else float(now), 1)
        bucket = self.recent_sent.setdefault(u, [])
        bucket.append({"ts": ts, "text": cleaned[:max_chars]})
        cap = max(1, int(max_items or RECENT_SENT_MAX_PER_SESSION))
        if len(bucket) > cap:
            del bucket[:-cap]

    def pending_cold_war_stage(self, umo: str, now: float | None = None) -> str:
        """若跨过新的冷落天数档位（1/3/7/14 天）且尚未触达，返回新档位名，否则空串。

        用于与短周期 ``proactive_max_unanswered`` 解耦：常规追问打满后停止密集打扰，
        但每跨入新一档跨天冷落阈值仍允许触达 1 次，用户回复即重置。
        """
        if not self._emo_bool("emotion_enable", True):
            return ""
        if not self._emo_bool("emotion_cold_war", False):
            return ""
        last_ts = self.last_user_ts.get(umo)
        if not last_ts:
            return ""
        cur_now = self._clock() if now is None else float(now)
        try:
            stage = self._cold_withdraw_detector(
                last_ts,
                cur_now,
                self._emo_value("cold_war_thresholds_days", "1,3,7,14"),
            )
        except Exception:  # noqa: BLE001
            return ""
        if cold_war_stage_rank(stage) <= cold_war_stage_rank(
            self.cold_war_sent_stage.get(umo, "")
        ):
            return ""
        return stage

    def mark_cold_war_stage_sent(self, umo: str, stage: str) -> None:
        """记录已触达的冷落弧线档位（仅向更高档推进）。"""
        if cold_war_stage_rank(stage) > cold_war_stage_rank(
            self.cold_war_sent_stage.get(umo, "")
        ):
            self.cold_war_sent_stage[umo] = stage

    def drop_followup(self, umo: str) -> None:
        """只作废某会话的追问链（用户已回复/开关关闭等）。"""
        self.followups.pop(umo, None)

    def clear_topic_used(self) -> None:
        """清空预置话题使用记录（测试/维护用）。"""
        self.topic_used.clear()

    def prune_topic_used(self, max_items: int = 200) -> bool:
        """话题使用记录的容量护栏：超过 max_items 条丢最旧一半。

        **原地 clear+update**（不重新赋值）——`main._topic_used` 与本容器的
        `topic_used` 是同一 dict 对象，重新赋值会让别名指向旧 dict，导致
        save() 落盘过期数据（v4.0 Phase 6 期引入的回归，此处修复）。保留语义
        逐字对齐旧内联实现：按时间戳中位数丢弃更旧的一半。返回是否发生裁剪。
        """
        if len(self.topic_used) <= max_items:
            return False
        keep_after = sorted(self.topic_used.values())[len(self.topic_used) // 2]
        kept = {
            t: ts for t, ts in self.topic_used.items() if ts >= keep_after
        }
        self.topic_used.clear()
        self.topic_used.update(kept)
        return True

    # -- 未回复计数 / 追问布防（v4.0 Phase 6 第三片）---------------------
    def bump_unanswered(self, umo: str, started_ts: float = 0.0) -> dict[str, object]:
        """主动消息确认发送后递增未回复计数，失败/被拦截的发送不递增。

        竞态守卫：发送耗时数十秒，若期间用户恰好回复（计数已被清零），
        本次递增作废——以 started_ts 与 last_user_ts 比较判断，避免
        "用户刚回复却收到你没理我"的档位错乱。

        返回 ``{"race": bool}``；调用方据此设置落盘脏标记（`_state_dirty`
        刻意留在 main——它是 proactive 与 stats 共享的 bool 触发器）。
        """
        if started_ts and self.last_user_ts.get(umo, 0.0) >= started_ts:
            self._log("debug", f"[Humanizer] 发送期间用户已回复，跳过未回复计数递增: {umo}")
            return {"race": True}
        try:
            self.unanswered[umo] = int(self.unanswered.get(umo, 0)) + 1
        except (TypeError, ValueError):  # noqa: BLE001
            self.unanswered[umo] = 1
        return {"race": False}

    def feed_sulky(self, umo: str) -> None:
        """未回复事件喂入情绪引擎（sulky）；总闸沿用 proactive_pout_on_unanswered。

        该开关同时管主动消息文案（pout）与对话侧情绪（sulky）——保持
        "微微生气是可选"的初衷。喂点函数由构造注入（`sulky_feed`），缺省
        时静默跳过（纯离线场景）。
        """
        if not self._cfg_bool("proactive_pout_on_unanswered", False):
            return
        # v4.3.1（A3）：emotion_enable 属 emotion 组，改经专用 getter 读取
        if not self._emo_bool("emotion_enable", True):
            return
        if self._sulky_feed is None:
            return
        try:
            self._sulky_feed(umo)
        except Exception as e:  # noqa: BLE001
            self._log("debug", f"[Humanizer] 情绪喂入(sulky)失败: {e}")

    def cold_withdraw(self, umo: str) -> bool:
        """冷落弧线"抽离档"信号：关系收着不归零但不再追问。

        与弧线"留极轻触点"的分寸一致，追问会打破它。仅在 emotion_cold_war
        开启且数据源（last_user_ts）可用时判定；任何异常回落 False（不干预）。
        """
        # v4.3.1（A3）：emotion_cold_war/cold_war_thresholds_days 属 emotion 组，
        # 改经专用 getter 读取（此前经 proactive 组恒回落默认 → 恒 False）
        if not self._emo_bool("emotion_cold_war", False):
            return False
        last_ts = self.last_user_ts.get(umo)
        if not last_ts:
            return False
        try:
            return (
                self._cold_withdraw_detector(
                    last_ts,
                    self._clock(),
                    self._emo_value("cold_war_thresholds_days", "1,3,7,14"),
                )
                == "withdraw"
            )
        except Exception:  # noqa: BLE001
            return False

    def arm_followup(self, umo: str, just_sent_stage: int, cold_withdraw: bool) -> bool:
        """发送成功后决定是否布防下一条轻追问（v3.9.0，纯调度无 IO）。

        判定委托可注入的 `followup_decision`（默认 proactive.arm_followup_decision，
        可离线测试）；任何拒绝（功能关/抽离档/超上限/抽签不中）都清掉该会话
        残留的旧链。返回是否发生状态变更（供调用方置脏标记）。
        """
        if not self._cfg_bool("proactive_followup_enable", False):
            changed = umo in self.followups
            self.followups.pop(umo, None)
            return changed
        fu_max = self._cfg_int("proactive_followup_max_unanswered", 2)
        global_max = self._cfg_int("proactive_max_unanswered", 6)
        unanswered_now = int(self.unanswered.get(umo, 0) or 0)
        if global_max > 0 and unanswered_now >= global_max:
            changed = umo in self.followups
            self.followups.pop(umo, None)
            return changed
        eff_max = min(fu_max, global_max) if global_max > 0 else fu_max
        decision = self._followup_decision(
            just_sent_stage,
            enabled=True,
            unanswered_after=unanswered_now,
            max_unanswered=eff_max,
            prob=self._cfg_float("proactive_followup_prob", 0.6),
            delay_min_minutes=self._cfg_int("proactive_followup_delay_min_minutes", 12),
            delay_max_minutes=self._cfg_int("proactive_followup_delay_max_minutes", 20),
            cold_withdraw=cold_withdraw,
        )
        if decision is None:
            changed = umo in self.followups
            self.followups.pop(umo, None)
            return changed
        next_stage, delay_minutes = decision
        now = self._clock()
        self.followups[umo] = {
            "stage": next_stage,
            "due_ts": now + delay_minutes * 60,
            "armed_ts": now,
        }
        return True


__all__ = ["ProactiveState"]
