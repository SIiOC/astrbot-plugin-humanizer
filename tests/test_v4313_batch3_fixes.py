# -*- coding: utf-8 -*-
"""v4.3.13 第三批审查修复与控制台交互打磨回归测试（E-1~E-3 + P2 + Vite manifest）。

全部使用合成 ID / 合成文本，不包含任何个人隐私数据。
"""

import asyncio
import json
import sys
import time
import unittest
from datetime import datetime
from pathlib import Path
from types import SimpleNamespace

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

import main as plugin_main
from humanizer_core.debounce import DebounceEngine
from humanizer_core.metrics import MetricsSink
from humanizer_core.observability import EVENT_LABELS, STATS_KEYS
from humanizer_core.privacy import mask_pii
from humanizer_core.proactive import in_quiet
from humanizer_core.typing_presence import TypingPresence


class TestP2PrivacyMasking(unittest.TestCase):
    def test_masks_chinese_id_and_bank_card_numbers(self):
        # 合成 18 位证件号（含数字与末位 X）及 16/19 位卡号
        text = "证件 11010519900307123X 卡号 6222021234567890123 和 6222021234567890"
        masked = mask_pii(text)
        self.assertNotIn("11010519900307123X", masked)
        self.assertNotIn("6222021234567890123", masked)
        self.assertNotIn("6222021234567890", masked)
        self.assertIn("1101**********123X", masked)
        self.assertIn("6222****0123", masked)
        self.assertIn("6222****7890", masked)


class TestP2ObservabilityAndDashboard(unittest.TestCase):
    def test_proactive_model_error_registered_in_stats_keys(self):
        self.assertIn("proactive_model_error", STATS_KEYS)
        self.assertIn("proactive_model_error", EVENT_LABELS)
        sink = MetricsSink(STATS_KEYS, EVENT_LABELS)
        sink.bump("proactive_model_error")
        self.assertEqual(sink.counters["proactive_model_error"], 1)

    def test_rhythm_score_monotonically_decreases_with_silence(self):
        now = time.time()

        def _score_for(gap_minutes: float) -> tuple[str, float]:
            stub = SimpleNamespace(
                _p_int=lambda k, d=45: 45,
                _time=lambda k, d=None: {"rhythm_hot_ratio": 0.2, "rhythm_cold_ratio": 0.667}.get(k, d),
                _prev_seen={"qq_main:FriendMessage:10001": now - gap_minutes * 60.0},
                _emotions={},
                _next_trigger_ts={},
                _retrieve_cache=SimpleNamespace(hits=0, misses=0, history=[]),
                _inject_stats={"turns": 0},
                _inject_recent=[],
                _inject_last={},
                _cleanup_ring=[],
                _events_ring=[],
            )
            dash = plugin_main.HumanizerPlugin.web_dashboard(stub)
            return dash["rhythm"]["mode"], dash["rhythm"]["score"]

        samples = [_score_for(m) for m in (0.1, 5.0, 12.0, 25.0, 35.0, 60.0)]
        scores = [s for _, s in samples]
        self.assertEqual(samples[0][0], "hot")
        self.assertEqual(samples[2][0], "warm")
        self.assertEqual(samples[4][0], "cold")
        for earlier, later in zip(scores, scores[1:]):
            self.assertGreaterEqual(earlier, later, f"活跃度应随静默时长单调递减: {samples}")

    def test_web_status_reports_effective_modes_for_preset_profile(self):
        stub = SimpleNamespace(
            _cfg=lambda k, d=None: {"active_style": "demo", "enabled": True}.get(k, d),
            _h=lambda k, d=None: True,
            _p=lambda k, d=None: {"enable_proactive": False, "proactive_preset": "custom"}.get(k, d),
            _life=lambda k, d=None: True,
            _time=lambda k, d=None: "custom",
            _emo=lambda k, d=None: "custom",
            _profile=lambda: "clingy",
            _effective_active_style=lambda: "demo",
            _next_trigger_ts={},
            _plugin_version="4.3.13",
            _started_ts=1700000000,
            _list_profiles_cached=lambda: [{"name": "demo"}],
        )
        st = plugin_main.HumanizerPlugin.web_status(stub)
        self.assertEqual(st["awareness_mode"], "full")
        self.assertEqual(st["emotion_mode"], "expressive")
        self.assertEqual(st["proactive_preset"], "clingy")


class TestP2RuntimeEdges(unittest.TestCase):
    def test_debounce_arm_timer_resets_is_typing(self):
        async def scenario():
            eng = DebounceEngine(debounce_time=0.2, enable_adaptive_debounce=False)
            eng.submit("u1", text="hi", message_id=1)
            eng.pause_for_typing("u1", max_typing_wait=10.0)
            self.assertTrue(eng.get_session("u1")["is_typing"])
            eng.submit("u1", text="next", message_id=2)
            self.assertFalse(eng.get_session("u1")["is_typing"])
            eng.shutdown()

        asyncio.run(scenario())

    def test_typing_presence_backoff_skips_first_frame_and_no_double_sleep(self):
        async def scenario():
            clock = [100.0]
            sleeps = []
            calls = []

            async def fake_sleep(sec):
                sleeps.append(sec)
                clock[0] += sec
                await asyncio.sleep(0)

            class _Bot:
                def call_action(self, action, **params):
                    calls.append((clock[0], action, params))

            tp = TypingPresence(sleep=fake_sleep, clock=lambda: clock[0])
            tp._backoff_until["qq_main"] = 108.0  # 仍在 8s 退避窗口内
            ev = SimpleNamespace(
                get_platform_name=lambda: "aiocqhttp",
                is_private_chat=lambda: True,
                get_platform_id=lambda: "qq_main",
                get_sender_id=lambda: "10001",
                get_self_id=lambda: "20001",
                unified_msg_origin="qq_main:FriendMessage:10001",
                bot=_Bot(),
            )
            ok = await tp.start(ev, interval=4.0, max_seconds=10.0)
            self.assertTrue(ok)
            # 启动瞬间不得硬发首帧
            self.assertEqual(calls, [])
            # 让 _loop 走完退避并触发首次发送（不叠加 interval）
            await asyncio.sleep(0)
            await asyncio.sleep(0)
            await tp.stop()
            self.assertTrue(calls, "退避到期后应立即发送")
            self.assertAlmostEqual(calls[0][0], 108.0, places=3)
            self.assertAlmostEqual(sleeps[0], 8.0, places=3)

        asyncio.run(scenario())

    def test_quiet_hours_all_day_covers_2359_seconds(self):
        self.assertTrue(in_quiet(datetime(2026, 6, 15, 23, 59, 30), "00:00-23:59"))
        self.assertTrue(in_quiet(datetime(2026, 6, 15, 0, 0, 0), "00:00-23:59"))


class TestFrontendAndManifestContracts(unittest.TestCase):
    def test_webui_fixes_and_vite_manifest_present(self):
        overview = (_ROOT / "webui" / "src" / "views" / "OverviewView.vue").read_text(encoding="utf-8")
        self.assertIn("corpus.value.user?.pairs", overview)
        self.assertIn("corpus.value.effective?.pairs", overview)
        self.assertNotIn("Number(corpus.value.total)", overview)

        cfg_view = (_ROOT / "webui" / "src" / "views" / "ConfigView.vue").read_text(encoding="utf-8")
        self.assertIn("NDynamicTags", cfg_view)
        self.assertIn("onBeforeRouteLeave", cfg_view)
        self.assertNotIn("'split_enable'", cfg_view)

        stats_view = (_ROOT / "webui" / "src" / "views" / "StatsView.vue").read_text(encoding="utf-8")
        for key in ("typing_delay_skipped", "proactive_greeting_rejected", "proactive_model_error"):
            self.assertIn(key, stats_view)

        self.assertFalse((_ROOT / "webui" / "src" / "views" / "GrowthView.vue").exists())

        manifest_path = _ROOT / "pages" / "humanizer-console" / ".vite" / "manifest.json"
        self.assertTrue(manifest_path.is_file(), "Vite 构建必须产出 .vite/manifest.json")
        manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
        self.assertIn("index.html", manifest)


if __name__ == "__main__":
    unittest.main()
