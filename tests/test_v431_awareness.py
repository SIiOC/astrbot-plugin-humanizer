# -*- coding: utf-8 -*-
"""v4.3.1 修复批 · 轨 B 感知模块回归（审查 A1/A2/A3/A5/A6/A7/A8）。

覆盖：
- A3：ProactiveState.emotion_config_getter 注入（emotion 组键跨组读取修复）
- A1：prune_stale 弧线感知（签名不变；cold_war 开时保留窗口 ≥ 弧线最大阈值+1 天）
- A2：full 档补键（time/emotion），standard 主动档保持空表（hint 语义=默认）
- A6：状态解析 Infinity/NaN 条目级过滤（纯函数不抛异常、单条坏值不清空全表）
- A7：旧扁平格式 load 回填 last_user_ts（首 tick 不再全回收）
- A5：life 时段表与 time_flow 单一事实源一致（全景对照另见
  test_time_slot_boundaries.py，本文件钉派生关系）
- A8：三个死函数标 deprecated 但保留且行为不变
"""

import inspect
import json
import math
import os
import sys
import tempfile
import unittest
from datetime import datetime
from pathlib import Path

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from humanizer_core import lang_mirror, life, time_flow
from humanizer_core.emotion import cold_war_stage
from humanizer_core.presets import (
    EMOTION_MODES,
    PROACTIVE_PRESETS,
    TIME_MODES,
    preset_value,
    profile_value,
)
from humanizer_core.proactive import parse_proactive_extras, parse_proactive_state
from services.proactive_state import ProactiveState

# 基准时刻取得足够大：cold_war_stage 对 base<=0 有 0 哨兵守卫，
# 15 天以上的沉默回推必须仍为正时间戳（100M 秒 ≈ 3.17 年 > 400 天）。
_NOW = 100_000_000.0


def _make_state(proactive_cfg=None, emotion_cfg=None, **ports):
    """构造离线 ProactiveState：proactive/emotion 两组配置分端口注入。"""
    p = proactive_cfg or {}
    e = emotion_cfg or {}
    kwargs = dict(
        state_file=None,
        config_getter=lambda k, d=None: p.get(k, d),
        clock=lambda: _NOW,
        randint=lambda lo, hi: lo,
    )
    if emotion_cfg is not None:
        kwargs["emotion_config_getter"] = lambda k, d=None: e.get(k, d)
    kwargs.update(ports)
    return ProactiveState(**kwargs)


# ---------------------------------------------------------------------------
# A3：emotion 键跨组读取
# ---------------------------------------------------------------------------


class TestA3EmotionGetter(unittest.TestCase):
    def test_cold_withdraw_reads_emotion_group(self):
        """注入 emotion getter 后 cold_withdraw 按 emotion 组值生效。

        回归背景：config_getter 只读 proactive 组（TypedConfig 严格组内），
        emotion_cold_war 经它读取恒回落默认 False → 抽离档停追守卫失效。
        """
        seen = []

        def detector(last_ts, now_ts, thresholds):
            seen.append(thresholds)
            return "withdraw"

        st = _make_state(
            proactive_cfg={},  # proactive 组没有任何 emotion 键
            emotion_cfg={
                "emotion_cold_war": True,
                "cold_war_thresholds_days": "2,5,9,15",
            },
            cold_withdraw_detector=detector,
        )
        st.last_user_ts["u1"] = _NOW - 16 * 86400
        self.assertTrue(st.cold_withdraw("u1"))
        self.assertEqual(seen, ["2,5,9,15"], "自定义阈值必须经 emotion getter 读到")

    def test_cold_withdraw_custom_thresholds_change_stage(self):
        """emotion 组自定义阈值真实参与判定（不再被忽略）。"""
        st = _make_state(
            emotion_cfg={
                "emotion_cold_war": True,
                "cold_war_thresholds_days": "1,2,3,4",
            },
        )
        st.last_user_ts["u1"] = _NOW - 4.5 * 86400
        # 默认 1,3,7,14 下 4.5 天只是 probe；自定义 1,2,3,4 下已到 withdraw
        self.assertTrue(st.cold_withdraw("u1"))

    def test_cold_withdraw_emotion_group_off(self):
        st = _make_state(emotion_cfg={"emotion_cold_war": False})
        st.last_user_ts["u1"] = _NOW - 100 * 86400
        self.assertFalse(st.cold_withdraw("u1"))

    def test_emotion_getter_overrides_config_getter(self):
        """两组值冲突时以 emotion getter 为准（键归属 emotion 组）。"""
        st = _make_state(
            proactive_cfg={"emotion_cold_war": False},
            emotion_cfg={"emotion_cold_war": True},
        )
        st.last_user_ts["u1"] = _NOW - 15 * 86400
        self.assertTrue(st.cold_withdraw("u1"))

    def test_feed_sulky_emotion_enable_false_blocks(self):
        """emotion_enable=False（emotion 组）时 sulky 不喂入。"""
        fed = []
        st = _make_state(
            proactive_cfg={"proactive_pout_on_unanswered": True},
            emotion_cfg={"emotion_enable": False},
            sulky_feed=lambda umo: fed.append(umo),
        )
        st.feed_sulky("u1")
        self.assertEqual(fed, [])

    def test_feed_sulky_emotion_enable_true_feeds(self):
        fed = []
        st = _make_state(
            proactive_cfg={"proactive_pout_on_unanswered": True},
            emotion_cfg={"emotion_enable": True},
            sulky_feed=lambda umo: fed.append(umo),
        )
        st.feed_sulky("u1")
        self.assertEqual(fed, ["u1"])

    def test_feed_sulky_pout_gate_still_proactive_group(self):
        """pout 总闸仍归 proactive 组：emotion 组开了也挡不住 proactive 关。"""
        fed = []
        st = _make_state(
            proactive_cfg={"proactive_pout_on_unanswered": False},
            emotion_cfg={"emotion_enable": True},
            sulky_feed=lambda umo: fed.append(umo),
        )
        st.feed_sulky("u1")
        self.assertEqual(fed, [])

    def test_none_emotion_getter_falls_back_to_config_getter(self):
        """向后兼容：未注入 emotion getter 时回落 config_getter（旧行为）。"""
        fed = []
        st = _make_state(
            proactive_cfg={
                "proactive_pout_on_unanswered": True,
                "emotion_enable": False,  # 旧式单 getter 混读
            },
            sulky_feed=lambda umo: fed.append(umo),
        )
        st.feed_sulky("u1")
        self.assertEqual(fed, [])
        st2 = _make_state(
            proactive_cfg={"emotion_cold_war": True},
        )
        st2.last_user_ts["u1"] = _NOW - 15 * 86400
        self.assertTrue(st2.cold_withdraw("u1"))

    def test_emotion_getter_exception_falls_back_default(self):
        def boom(k, d=None):
            raise RuntimeError("x")

        st = _make_state(emotion_cfg={}, cold_withdraw_detector=lambda *a: "withdraw")
        st._emotion_config = boom
        st.last_user_ts["u1"] = _NOW - 15 * 86400
        # emotion_cold_war 读失败 → 默认 False → 不判定、不抛异常
        self.assertFalse(st.cold_withdraw("u1"))

    def test_emotion_getter_single_arg_signature(self):
        """与 config_getter 相同的 TypeError 降级单参容错。"""
        st = _make_state(emotion_cfg={"emotion_cold_war": True})
        st._emotion_config = lambda k: {"emotion_cold_war": True}.get(k)
        st.last_user_ts["u1"] = _NOW - 15 * 86400
        self.assertTrue(st.cold_withdraw("u1"))


# ---------------------------------------------------------------------------
# A1：24h prune 致弧线不可达
# ---------------------------------------------------------------------------


class TestA1PruneArcAware(unittest.TestCase):
    def test_signature_unchanged(self):
        sig = inspect.signature(ProactiveState.prune_stale)
        params = list(sig.parameters)
        self.assertEqual(params, ["self", "now", "max_age_seconds"])
        self.assertEqual(sig.parameters["max_age_seconds"].default, 24 * 3600)

    def test_cold_war_on_keeps_25h_silent_session(self):
        """cold_war 开 + 25h 沉默会话保留，且弧线 stage 可达。"""
        st = _make_state(emotion_cfg={"emotion_cold_war": True})
        st.last_user_ts["u1"] = _NOW - 25 * 3600
        st.triggers["u1"] = _NOW + 3600
        st.unanswered["u1"] = 1
        self.assertEqual(st.prune_stale(_NOW), [], "25h 沉默不得被 24h 回收")
        self.assertIn("u1", st.last_user_ts)
        self.assertIn("u1", st.triggers)
        # 弧线首档（1 天）可达
        self.assertEqual(
            cold_war_stage(st.last_user_ts["u1"], _NOW, "1,3,7,14"), "miss"
        )

    def test_cold_war_on_withdraw_stage_reachable(self):
        """功能链级：沉默 14.5 天 → 会话保留 + 抽离档信号可达。"""
        st = _make_state(emotion_cfg={"emotion_cold_war": True})
        st.last_user_ts["u1"] = _NOW - 14.5 * 86400
        st.triggers["u1"] = _NOW + 3600
        self.assertEqual(st.prune_stale(_NOW), [])
        self.assertTrue(st.cold_withdraw("u1"), "抽离档停追守卫必须可达")

    def test_cold_war_off_still_prunes_24h(self):
        st = _make_state(emotion_cfg={"emotion_cold_war": False})
        st.last_user_ts["old"] = _NOW - 25 * 3600
        st.triggers["old"] = _NOW + 3600
        st.last_user_ts["fresh"] = _NOW - 60
        st.triggers["fresh"] = _NOW + 3600
        self.assertEqual(st.prune_stale(_NOW), ["old"])
        self.assertNotIn("old", st.triggers)
        self.assertIn("fresh", st.triggers)

    def test_no_emotion_config_defaults_24h(self):
        """未配置 emotion 组（getter 缺省）→ 默认 24h 回收不变。"""
        st = _make_state()
        st.last_user_ts["old"] = _NOW - 25 * 3600
        self.assertEqual(st.prune_stale(_NOW), ["old"])

    def test_custom_thresholds_extend_window(self):
        """阈值 1,3,7,20 → 保留窗口 21 天；20.5 天保留、21.5 天回收。"""
        st = _make_state(
            emotion_cfg={
                "emotion_cold_war": True,
                "cold_war_thresholds_days": "1,3,7,20",
            }
        )
        st.last_user_ts["keep"] = _NOW - 20.5 * 86400
        st.last_user_ts["drop"] = _NOW - 21.5 * 86400
        self.assertEqual(st.prune_stale(_NOW), ["drop"])
        self.assertIn("keep", st.last_user_ts)

    def test_thresholds_accept_list(self):
        st = _make_state(
            emotion_cfg={
                "emotion_cold_war": True,
                "cold_war_thresholds_days": [1, 3, 7, 20],
            }
        )
        st.last_user_ts["keep"] = _NOW - 20.5 * 86400
        self.assertEqual(st.prune_stale(_NOW), [])

    def test_invalid_thresholds_fall_back_default_window(self):
        for raw in ("garbage", "", None, "1", "nan,abc"):
            with self.subTest(raw=raw):
                st = _make_state(
                    emotion_cfg={
                        "emotion_cold_war": True,
                        "cold_war_thresholds_days": raw,
                    }
                )
                st.last_user_ts["keep"] = _NOW - 14.5 * 86400
                st.last_user_ts["drop"] = _NOW - 15.5 * 86400
                self.assertEqual(st.prune_stale(_NOW), ["drop"])

    def test_non_finite_thresholds_never_give_infinite_window(self):
        st = _make_state(
            emotion_cfg={
                "emotion_cold_war": True,
                "cold_war_thresholds_days": "1,Infinity",
            }
        )
        st.last_user_ts["drop"] = _NOW - 400 * 86400
        removed = st.prune_stale(_NOW)
        self.assertIn("drop", removed, "非有限阈值不得产生无限保留窗口")

    def test_explicit_larger_max_age_respected(self):
        """有效窗口 = max(调用方传入, 弧线窗口)——只扩不缩。"""
        st = _make_state(emotion_cfg={"emotion_cold_war": True})
        st.last_user_ts["keep"] = _NOW - 30 * 86400
        self.assertEqual(st.prune_stale(_NOW, max_age_seconds=40 * 86400), [])
        st.last_user_ts["drop"] = _NOW - 41 * 86400
        self.assertEqual(st.prune_stale(_NOW, max_age_seconds=40 * 86400), ["drop"])

    def test_arc_window_via_fallback_config_getter(self):
        """未注入 emotion getter 时经 config_getter 回落同样生效。"""
        st = _make_state(proactive_cfg={"emotion_cold_war": True})
        st.last_user_ts["u1"] = _NOW - 25 * 3600
        self.assertEqual(st.prune_stale(_NOW), [])


# ---------------------------------------------------------------------------
# A2：full 档空表
# ---------------------------------------------------------------------------


class TestA2FullPresets(unittest.TestCase):
    def test_time_full_enables_promised_keys(self):
        self.assertIs(preset_value(TIME_MODES, "full", "include_first_seen"), True)
        self.assertIs(preset_value(TIME_MODES, "full", "include_last_chat"), True)

    def test_emotion_full_enables_promised_keys(self):
        self.assertIs(preset_value(EMOTION_MODES, "full", "emotion_reunion_inject"), True)
        self.assertIs(preset_value(EMOTION_MODES, "full", "emotion_cold_war"), True)

    def test_full_no_longer_equals_standard(self):
        self.assertNotEqual(TIME_MODES["full"], TIME_MODES["standard"])
        self.assertNotEqual(EMOTION_MODES["full"], EMOTION_MODES["standard"])

    def test_other_modes_unchanged(self):
        self.assertEqual(TIME_MODES["custom"], {})
        self.assertEqual(EMOTION_MODES["custom"], {})
        self.assertIs(preset_value(TIME_MODES, "simple", "include_first_seen"), False)
        self.assertIs(preset_value(TIME_MODES, "standard", "include_last_chat"), False)
        self.assertIs(preset_value(EMOTION_MODES, "simple", "emotion_cold_war"), False)
        self.assertIs(preset_value(EMOTION_MODES, "standard", "emotion_cold_war"), False)

    def test_persona_clingy_composes_full(self):
        """persona clingy=full 组合：修后行为符合 hint 承诺。"""
        self.assertIs(profile_value("clingy", "time", "include_first_seen"), True)
        self.assertIs(profile_value("clingy", "time", "include_last_chat"), True)
        self.assertIs(profile_value("clingy", "emotion", "emotion_reunion_inject"), True)
        self.assertIs(profile_value("clingy", "emotion", "emotion_cold_war"), True)
        self.assertIs(profile_value("clingy", "proactive", "proactive_followup_enable"), True)

    def test_proactive_standard_stays_empty_per_hint(self):
        """standard 档语义决策：schema hint「standard=默认」未承诺含轻追问
        → 保持空表（回落细分开关），不补 True。reserved 才是强制关闭。"""
        self.assertEqual(PROACTIVE_PRESETS["standard"], {})
        self.assertIsNone(
            preset_value(PROACTIVE_PRESETS, "standard", "proactive_followup_enable")
        )
        self.assertIs(
            preset_value(PROACTIVE_PRESETS, "reserved", "proactive_followup_enable"),
            False,
        )

    def test_full_keys_exist_in_schema(self):
        schema = json.loads(
            Path(_ROOT, "_conf_schema.json").read_text(encoding="utf-8")
        )
        for key in TIME_MODES["full"]:
            self.assertIn(key, schema["time"]["items"])
        for key in EMOTION_MODES["full"]:
            self.assertIn(key, schema["emotion"]["items"])


# ---------------------------------------------------------------------------
# A6：Infinity/NaN 条目级过滤
# ---------------------------------------------------------------------------


class TestA6NonFiniteFiltering(unittest.TestCase):
    def test_v2_infinity_entry_filtered_not_whole_table(self):
        data = {
            "v": 3,
            "triggers": {"good": 100.0, "bad": float("inf")},
            "unanswered": {"good": 2, "bad": float("inf")},
            "last_user_ts": {"good": 90.0, "bad": float("nan")},
        }
        triggers, unanswered, last_user_ts = parse_proactive_state(data)
        self.assertEqual(triggers, {"good": 100.0})
        self.assertEqual(unanswered, {"good": 2})
        self.assertEqual(last_user_ts, {"good": 90.0})

    def test_v2_nan_entries_filtered(self):
        data = {
            "v": 3,
            "triggers": {"good": 100.0, "bad": float("nan")},
            "unanswered": {"good": 1, "bad": float("nan")},
            "last_user_ts": {"good": 90.0, "bad": float("inf")},
        }
        triggers, unanswered, last_user_ts = parse_proactive_state(data)
        self.assertEqual(triggers, {"good": 100.0})
        self.assertEqual(unanswered, {"good": 1})
        self.assertEqual(last_user_ts, {"good": 90.0})

    def test_json_literals_infinity_nan_roundtrip(self):
        """json.loads 默认接受 Infinity/NaN 字面量——真实落盘路径不抛异常。"""
        raw = (
            '{"v": 3, "triggers": {"a": Infinity, "b": 1.0},'
            ' "unanswered": {"a": NaN, "b": 2},'
            ' "last_user_ts": {"a": -Infinity, "b": 3.0}}'
        )
        triggers, unanswered, last_user_ts = parse_proactive_state(json.loads(raw))
        self.assertEqual(triggers, {"b": 1.0})
        self.assertEqual(unanswered, {"b": 2})
        self.assertEqual(last_user_ts, {"b": 3.0})

    def test_flat_format_non_finite_filtered(self):
        data = {"good": 100.0, "inf": float("inf"), "nan": float("nan")}
        triggers, unanswered, last_user_ts = parse_proactive_state(data)
        self.assertEqual(triggers, {"good": 100.0})
        self.assertEqual(unanswered, {})
        self.assertEqual(last_user_ts, {"good": 100.0})  # A7 回填同样只含好条目

    def test_extras_followup_non_finite_entry_skipped(self):
        data = {
            "v": 3,
            "followups": {
                "good": {"stage": 1, "due_ts": 3.0, "armed_ts": 2.5},
                "inf_stage": {"stage": float("inf"), "due_ts": 1.0, "armed_ts": 1.0},
                "nan_due": {"stage": 1, "due_ts": float("nan"), "armed_ts": 1.0},
                "inf_armed": {"stage": 1, "due_ts": 1.0, "armed_ts": float("inf")},
            },
        }
        fu, used = parse_proactive_extras(data)
        self.assertEqual(fu, {"good": {"stage": 1, "due_ts": 3.0, "armed_ts": 2.5}})
        self.assertEqual(used, {})

    def test_extras_topic_used_non_finite_filtered(self):
        data = {
            "v": 3,
            "topic_used": {
                "good": 123.0,
                "inf": float("inf"),
                "nan": float("nan"),
            },
        }
        _, used = parse_proactive_extras(data)
        self.assertEqual(used, {"good": 123.0})

    def test_pure_contract_no_raise_on_any_bad_value(self):
        bad_values = (float("inf"), float("-inf"), float("nan"), 10**400, "x", None, True)
        for v in bad_values:
            with self.subTest(v=repr(v)[:40]):
                data = {
                    "v": 3,
                    "triggers": {"k": v},
                    "unanswered": {"k": v},
                    "last_user_ts": {"k": v},
                    "followups": {"k": {"stage": v, "due_ts": v, "armed_ts": v}},
                    "topic_used": {"k": v},
                }
                # 两个纯函数都不得抛异常
                parse_proactive_state(data)
                parse_proactive_extras(data)

    def test_load_with_non_finite_file_keeps_good_entries(self):
        """服务级：坏值文件 load 后好条目保留（不再整份状态丢弃）。"""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "proactive_state.json"
            path.write_text(
                '{"v": 3, "triggers": {"good": %f, "bad": Infinity},'
                ' "last_user_ts": {"good": %f, "bad": NaN}}'
                % (_NOW + 5000, _NOW - 60),
                encoding="utf-8",
            )
            st = ProactiveState(state_file=path, clock=lambda: _NOW)
            st.load()
            self.assertIn("good", st.triggers)
            self.assertNotIn("bad", st.triggers)
            self.assertIn("good", st.last_user_ts)
            self.assertNotIn("bad", st.last_user_ts)


# ---------------------------------------------------------------------------
# A7：旧扁平格式迁移回填 last_user_ts
# ---------------------------------------------------------------------------


class TestA7FlatMigrationBackfill(unittest.TestCase):
    def test_flat_parse_backfills_last_user_ts(self):
        data = {"qq:FriendMessage:1": 100.0, "qq:FriendMessage:2": 200.0}
        triggers, unanswered, last_user_ts = parse_proactive_state(data)
        self.assertEqual(last_user_ts, triggers)
        self.assertEqual(unanswered, {})
        # 回填是独立副本：改 triggers 不串改 last_user_ts
        triggers["qq:FriendMessage:1"] = 999.0
        self.assertEqual(last_user_ts["qq:FriendMessage:1"], 100.0)

    def test_flat_load_first_tick_not_wiped(self):
        """迁移会话首个 tick 不再被 prune 全回收（近期活动保留）。"""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "proactive_state.json"
            # 扁平文件：触发点已过期（load 会顺延），但用户活动就在 1 小时前
            path.write_text(
                json.dumps({"qq:FriendMessage:1": _NOW - 3600}), encoding="utf-8"
            )
            st = ProactiveState(state_file=path, clock=lambda: _NOW)
            st.load()
            self.assertIn("qq:FriendMessage:1", st.triggers)
            self.assertEqual(
                st.last_user_ts["qq:FriendMessage:1"], _NOW - 3600,
                "回填必须用原始 triggers 时间戳（非顺延后的未来时刻）",
            )
            self.assertEqual(st.prune_stale(_NOW), [], "首 tick 不得全回收")

    def test_flat_load_truly_dead_session_still_pruned(self):
        """回填不豁免真死会话：沉默超窗仍回收。"""
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "proactive_state.json"
            path.write_text(
                json.dumps({"qq:FriendMessage:1": _NOW - 48 * 3600}),
                encoding="utf-8",
            )
            st = ProactiveState(state_file=path, clock=lambda: _NOW)
            st.load()
            self.assertEqual(st.prune_stale(_NOW), ["qq:FriendMessage:1"])

    def test_v2_missing_last_user_ts_semantics_unchanged(self):
        """v2+ 格式缺字段仍回空（回填仅限 ≤v2.1.2 扁平格式）。"""
        data = {"v": 2, "triggers": {"umo-a": 100.0}}
        _, _, last_user_ts = parse_proactive_state(data)
        self.assertEqual(last_user_ts, {})


# ---------------------------------------------------------------------------
# A5：时段表单一事实源（全景边界对照见 test_time_slot_boundaries.py）
# ---------------------------------------------------------------------------


class TestA5SlotSingleSource(unittest.TestCase):
    def test_life_table_derived_from_time_flow(self):
        derived = tuple(
            (a // 60, b // 60, name)
            for name, (a, b) in time_flow._NATURAL_SLOTS.items()
        )
        self.assertEqual(life._NATURAL_SLOTS, derived)

    def test_life_and_time_flow_agree_all_day(self):
        for minute in range(0, 1440, 7):  # 抽样 + 边界由 boundaries 文件全覆盖
            dt = datetime(2026, 11, 13, minute // 60, minute % 60)
            self.assertEqual(life.time_slot_of(dt), time_flow.section_of(minute))

    def test_life_api_unchanged(self):
        """对外 API 保持：build_life_context 仍输出时段标签。"""
        ctx = life.build_life_context(datetime(2026, 11, 13, 6, 30))
        self.assertIn("早上 06:30", ctx)  # 旧表会输出「凌晨」——统一后为早上


# ---------------------------------------------------------------------------
# A8：死代码标 deprecated（保留、行为不变）
# ---------------------------------------------------------------------------


class TestA8DeprecatedMarkers(unittest.TestCase):
    def test_functions_retained_and_behavior_unchanged(self):
        self.assertAlmostEqual(
            lang_mirror.convergence({"msg_count": 200, "phrase_freq": {}}), 1.0, places=6
        )
        self.assertEqual(lang_mirror.convergence(None), 0.0)
        self.assertEqual(time_flow.gap_context(0.0, 3600.0 * 3), "隔了几个小时")
        self.assertEqual(time_flow.gap_context(None, 100.0), "")
        block = time_flow.build_time_block(datetime(2026, 11, 13, 9, 0), slot_text="上午 · 工作")
        self.assertIn("当前时段：上午 · 工作", block)
        self.assertIn("<time_context>", block)

    def test_docstrings_mark_deprecated(self):
        for fn in (
            lang_mirror.convergence,
            time_flow.gap_context,
            time_flow.build_time_block,
        ):
            with self.subTest(fn=fn.__name__):
                doc = fn.__doc__ or ""
                self.assertIn("deprecated", doc)
                self.assertIn("v4.3.1", doc)


if __name__ == "__main__":
    unittest.main()
