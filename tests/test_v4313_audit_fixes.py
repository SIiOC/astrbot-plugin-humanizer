# -*- coding: utf-8 -*-
"""v4.3.13 精简重构后的自审修复回归测试（P0 + 4×P1 + P2）。"""

import asyncio
import json
import os
import sys
import time
import types
import unittest
from types import SimpleNamespace

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from humanizer_core.config_migrate import (
    merge_legacy_raw,
    migrate_simplified_schema,
)
from humanizer_core.debounce import DebounceEngine
from humanizer_core.presets import (
    EMOTION_MODES,
    explain_override,
    preset_value,
    profile_value,
)

try:
    import main as plugin_main

    HAS_HOST = True
except ImportError:
    plugin_main = None
    HAS_HOST = False


class TestP0EmotionColdWarNotShadowed(unittest.TestCase):
    """P0：emotion_mode 强度档（light/balanced/expressive）不得静默覆盖 emotion_cold_war。"""

    def test_intensity_modes_do_not_override_cold_war(self):
        for mode in ("light", "balanced", "expressive"):
            with self.subTest(mode=mode):
                self.assertIsNone(preset_value(EMOTION_MODES, mode, "emotion_cold_war"))
                r = explain_override(
                    "emotion",
                    "emotion_cold_war",
                    profile="custom",
                    mode=mode,
                    raw=True,
                    default=False,
                )
                self.assertTrue(r["value"])
                self.assertEqual(r["source"], "config")
                self.assertFalse(r["overridden"])

    def test_profiles_still_enforce_cold_war(self):
        self.assertIs(profile_value("clingy", "emotion", "emotion_cold_war"), True)
        self.assertIs(profile_value("reserved", "emotion", "emotion_cold_war"), False)
        self.assertIs(profile_value("natural", "emotion", "emotion_cold_war"), False)
        self.assertIs(profile_value("work", "emotion", "emotion_cold_war"), False)
        self.assertIsNone(profile_value("custom", "emotion", "emotion_cold_war"))

    @unittest.skipUnless(HAS_HOST, "需要宿主 venv（astrbot 包）")
    def test_main_emo_flag_honors_user_cold_war_under_default_balanced(self):
        for mode in ("light", "balanced", "expressive"):
            for saved_val in (True, False):
                with self.subTest(mode=mode, saved_val=saved_val):
                    stub = SimpleNamespace(
                        _profile=lambda: "custom",
                        _group=lambda g, k, d=None: {
                            ("emotion", "emotion_mode"): mode,
                            ("emotion", "emotion_cold_war"): saved_val,
                        }.get((g, k), d),
                    )
                    got = plugin_main.HumanizerPlugin._emo_flag(
                        stub, "emotion_cold_war", False
                    )
                    self.assertIs(got, saved_val)


class TestP1ConfigMigrationSimplifiedSchema(unittest.TestCase):
    """P1：旧 emotion_mode 枚举自动迁移，且已下线顶层分组与死键被安全清理。"""

    def test_emotion_mode_legacy_values_migrated_to_valid_schema_options(self):
        with open(os.path.join(_ROOT, "_conf_schema.json"), encoding="utf-8") as f:
            valid_opts = set(json.load(f)["emotion"]["items"]["emotion_mode"]["options"])
        cases = {
            "custom": "balanced",
            "standard": "balanced",
            "simple": "light",
            "full": "expressive",
        }
        for old_val, expected in cases.items():
            with self.subTest(old=old_val):
                cfg = {"emotion": {"emotion_mode": old_val, "emotion_cold_war": True}}
                self.assertTrue(migrate_simplified_schema(cfg))
                self.assertEqual(cfg["emotion"]["emotion_mode"], expected)
                self.assertIn(cfg["emotion"]["emotion_mode"], valid_opts)
                self.assertTrue(cfg["emotion"]["emotion_cold_war"])
                # 二次调用幂等
                self.assertFalse(migrate_simplified_schema(cfg))

    def test_strips_dead_keys_and_growth_group_while_keeping_live_keys(self):
        cfg = {
            "growth": {"growth_enable": True, "growth_diary_enable": True},
            "time": {
                "enable_gap": True,
                "include_wall_clock": True,
                "include_first_seen": True,
                "rhythm_delay_hot_min": 0.5,
            },
            "emotion": {
                "emotion_enable": True,
                "emotion_mode": "custom",
                "emotion_cold_war": True,
                "emotion_decay": 0.2,
                "emotion_absent_tier_days": 2.0,
            },
            "typing": {
                "enable": True,
                "delay_min": 1.5,
                "delay_max": 12.0,
                "total_delay_cap": 15.0,
                "split_enable": True,
                "split_threshold": 60,
            },
        }
        self.assertTrue(migrate_simplified_schema(cfg))
        self.assertNotIn("growth", cfg)
        self.assertEqual(cfg["time"], {"enable_gap": True})
        self.assertEqual(
            cfg["emotion"],
            {
                "emotion_enable": True,
                "emotion_mode": "balanced",
                "emotion_cold_war": True,
            },
        )
        self.assertEqual(
            cfg["typing"],
            {"enable": True, "delay_min": 1.5, "delay_max": 12.0},
        )
        self.assertFalse(migrate_simplified_schema(cfg))

    def test_merge_legacy_raw_also_normalizes_emotion_mode_and_growth(self):
        cfg = {
            "growth": {"growth_enable": False},
            "emotion": {"emotion_mode": "custom"},
        }
        raw = {"emotion": {"emotion_mode": "custom"}}
        self.assertTrue(merge_legacy_raw(cfg, raw))
        self.assertNotIn("growth", cfg)
        self.assertEqual(cfg["emotion"]["emotion_mode"], "balanced")


@unittest.skipUnless(HAS_HOST, "需要宿主 venv（astrbot 包）")
class TestP1WebDashboardLiveEmotionDecay(unittest.TestCase):
    """P1：web_dashboard 对情绪做只读半衰期衰减，不再把过期情绪展示为活跃态。"""

    def _make_stub(self, emotions: dict):
        from humanizer_core.metrics import MetricsSink
        from humanizer_core.observability import EVENT_LABELS, STATS_KEYS

        h = SimpleNamespace()
        h._metrics = MetricsSink(STATS_KEYS, EVENT_LABELS)
        h._events_ring = h._metrics.events
        h._stats = h._metrics.counters
        h._p_int = lambda key, default: default
        h._time = lambda key, default: default
        h._effective_emotion_mode = lambda: "balanced"
        h._prev_seen = {}
        h._emotions = emotions
        h._next_trigger_ts = {}
        h._dash = types.MethodType(plugin_main.HumanizerPlugin.web_dashboard, h)
        return h

    def test_stale_emotion_decays_to_neutral_readonly(self):
        now = time.time()
        raw_stale = {"mood": -0.6, "ts": now - 48 * 3600}
        raw_fresh = {"mood": 0.5, "ts": now - 60}
        h = self._make_stub(
            {
                "qq:FriendMessage:10001": dict(raw_stale),
                "qq:FriendMessage:10002": dict(raw_fresh),
            }
        )
        dash = h._dash()
        emos = dash["emotions"]
        self.assertEqual(len(emos), 1)
        self.assertEqual(emos[0]["umo"], "qq:FriendMessage:10002")
        self.assertEqual(emos[0]["emotion"], "happy")
        # 只读校验：原始状态字典未被原地改写
        self.assertEqual(h._emotions["qq:FriendMessage:10001"]["mood"], -0.6)
        self.assertEqual(h._emotions["qq:FriendMessage:10002"]["mood"], 0.5)


class TestP1DebounceRemoveMessageRollsBackTimestamp(unittest.TestCase):
    """P1：撤回防抖队列末尾消息时，last_message_ts 必须回滚到剩余末条时间。"""

    def test_remove_last_and_all_messages_updates_last_message_ts(self):
        async def _run():
            eng = DebounceEngine(debounce_time=5.0, enable_adaptive_debounce=False)
            try:
                eng.submit("u1", "第一句", message_id="m1", arrived_ts=1000.0)
                eng.submit("u1", "第二句", message_id="m2", arrived_ts=1005.0)
                eng.absorb_activity("u1", message_id="m3", arrived_ts=1008.0)
                self.assertEqual(eng.get_session("u1")["last_message_ts"], 1008.0)

                removed, empty = eng.remove_message("u1", "m3")
                self.assertEqual((removed, empty), (1, False))
                self.assertEqual(eng.get_session("u1")["last_message_ts"], 1005.0)

                removed, empty = eng.remove_message("u1", "m2")
                self.assertEqual((removed, empty), (1, False))
                self.assertEqual(eng.get_session("u1")["last_message_ts"], 1000.0)

                removed, empty = eng.remove_message("u1", "m1")
                self.assertEqual((removed, empty), (1, True))
                self.assertIsNone(eng.get_session("u1")["last_message_ts"])
            finally:
                eng.shutdown()

        asyncio.run(_run())


class TestP1OverviewOnboardingAndP2Cleanup(unittest.TestCase):
    """P1（OverviewView 引导判定）与 P2（死代码/残留注释清理）。"""

    def test_overview_onboarding_treats_balanced_emotion_mode_as_default(self):
        vue_path = os.path.join(_ROOT, "webui", "src", "views", "OverviewView.vue")
        with open(vue_path, encoding="utf-8") as f:
            src = f.read()
        self.assertIn("!['custom', 'balanced'].includes", src)

    def test_dead_inbound_len_and_stale_growth_comment_removed(self):
        with open(os.path.join(_ROOT, "main.py"), encoding="utf-8") as f:
            src = f.read()
        self.assertNotIn("_inbound_len_store", src)
        self.assertNotIn("_last_inbound_len", src)
        self.assertNotIn("growth.observe_delivery", src)


class TestSecondAuditFixes(unittest.TestCase):
    """二次审查修复：衰减后冷落弧线不被误杀、bool/NaN 防御、WebUI 必填枚举不可清空。"""

    @unittest.skipUnless(HAS_HOST, "需要宿主 venv（astrbot 包）")
    def test_proactive_cold_war_uses_decayed_emotion_not_stale_happy(self):
        from humanizer_core.proactive_prompt import ARC, emotion_block

        now = time.time()
        three_days_ago = now - 3 * 86400
        stub = SimpleNamespace(
            _emotions={"qq:FriendMessage:10001": {"mood": 0.55, "ts": three_days_ago}},
            _effective_emotion_mode=lambda: "balanced",
        )
        decayed = plugin_main.HumanizerPlugin._decayed_emotion_state(
            stub, "qq:FriendMessage:10001", now=now
        )
        self.assertLess(abs(decayed["mood"]), 0.01)
        # 原始字典未被原地篡改
        self.assertEqual(stub._emotions["qq:FriendMessage:10001"]["mood"], 0.55)
        text, kind = emotion_block(
            followup_stage=0,
            unanswered=2,
            silence_hours=72,
            pout_on=False,
            cold_war_enabled=True,
            last_user_ts=three_days_ago,
            now_ts=now,
            thresholds="1,3,7,14",
            emotion_state=decayed,
        )
        self.assertEqual(kind, ARC)
        self.assertIn("冷落降温", text)

    def test_bool_and_nonfinite_rejected_in_emotion_and_state_stores(self):
        import tempfile
        from pathlib import Path
        from humanizer_core.emotion import normalize_state
        from humanizer_core.state import PersonaStateStore, TimeStateStore

        self.assertEqual(normalize_state({"mood": True, "ts": True}), {"mood": 0.0})
        self.assertEqual(
            normalize_state({"emotion": "appy", "intensity": True}), {"mood": 0.0}
        )
        self.assertEqual(
            normalize_state({"mood": float("nan"), "ts": float("inf")}), {"mood": 0.0}
        )

        self.assertEqual(
            TimeStateStore._filter_ts(
                {"a": True, "b": float("inf"), "c": float("nan"), "ok": 1234.5}
            ),
            {"ok": 1234.5},
        )

        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "persona_state.json"
            p.write_text(
                json.dumps(
                    {
                        "version": 2,
                        "emotions": {
                            "bad_bool": {"mood": True, "ts": 1000.0},
                            "bad_old": {"emotion": "appy", "intensity": True, "ts": 1000.0},
                            "good": {"mood": -0.4, "ts": 2000.0},
                        },
                    }
                ),
                encoding="utf-8",
            )
            store = PersonaStateStore(p)
            loaded = store.load()
            self.assertEqual(list(loaded.keys()), ["good"])
            self.assertEqual(loaded["good"]["mood"], -0.4)
            pruned = PersonaStateStore.prune(
                {"bool_ts": {"mood": 0.5, "ts": True}, "ok": {"mood": 0.5, "ts": 2000.0}},
                now_ts=2010.0,
            )
            self.assertEqual(list(pruned.keys()), ["ok"])

    def test_config_view_disables_clearable_on_static_enums_and_labels_granularity(self):
        vue_path = os.path.join(_ROOT, "webui", "src", "views", "ConfigView.vue")
        with open(vue_path, encoding="utf-8") as f:
            src = f.read()
        self.assertIn(':clearable="meta.clearable !== false"', src)
        self.assertIn("clearable: kind === 'select' ? schemaOpts.length === 0 : undefined", src)
        self.assertIn("coarse: '粗略分档'", src)
        self.assertIn("precise: '精确到分钟'", src)
        self.assertNotIn("规则质检开关也在本组", src)


if __name__ == "__main__":
    unittest.main()
