# -*- coding: utf-8 -*-
"""单轴情绪温度引擎单元测试（humanizer_core/emotion.py）。"""

import math
import unittest

from humanizer_core.emotion import (
    DEFAULT_SOOTHE_WORDS,
    NEUTRAL_FLOOR,
    SULKY_STRONG_THRESHOLD,
    advance_on_user_message,
    bump_sulky,
    bump_warm,
    cold_war_proactive_directive,
    cold_war_stage,
    cold_war_stage_rank,
    decay_time,
    emotion_directive,
    hit_soothe,
    mood_label,
    mood_value,
    neutral_state,
    normalize_state,
    parse_soothe_words,
    resolve_mode_params,
    reunion_directive,
)


class TestNormalizeAndLegacyMigration(unittest.TestCase):
    def test_neutral_state(self):
        self.assertEqual(neutral_state(), {"mood": 0.0})
        self.assertEqual(mood_label(neutral_state()), "neutral")

    def test_legacy_sulky_and_appy_migration(self):
        self.assertEqual(
            normalize_state({"emotion": "sulky", "intensity": 0.6, "ts": 100.0}),
            {"mood": -0.6, "ts": 100.0},
        )
        self.assertEqual(
            normalize_state({"emotion": "appy", "intensity": 0.45, "ts": 200.0}),
            {"mood": 0.45, "ts": 200.0},
        )
        self.assertEqual(
            normalize_state({"emotion": "neutral", "intensity": 0.0}),
            {"mood": 0.0},
        )

    def test_invalid_or_nan_clamped(self):
        self.assertEqual(normalize_state(None), {"mood": 0.0})
        self.assertEqual(normalize_state({"mood": float("nan")}), {"mood": 0.0})
        self.assertEqual(normalize_state({"mood": 5.0}), {"mood": 1.0})
        self.assertEqual(normalize_state({"mood": -5.0}), {"mood": -1.0})


class TestModeResolution(unittest.TestCase):
    def test_modes_and_legacy_aliases(self):
        self.assertEqual(resolve_mode_params("light")["half_life_hours"], 4.0)
        self.assertEqual(resolve_mode_params("balanced")["half_life_hours"], 6.0)
        self.assertEqual(resolve_mode_params("expressive")["half_life_hours"], 10.0)
        self.assertEqual(resolve_mode_params("simple"), resolve_mode_params("light"))
        self.assertEqual(resolve_mode_params("standard"), resolve_mode_params("balanced"))
        self.assertEqual(resolve_mode_params("custom"), resolve_mode_params("balanced"))
        self.assertEqual(resolve_mode_params("full"), resolve_mode_params("expressive"))


class TestBumpsAndSmoothRecovery(unittest.TestCase):
    def test_bump_sulky_moves_negative_and_caps(self):
        st = bump_sulky(neutral_state(), step=0.3, cap=0.85)
        self.assertAlmostEqual(st["mood"], -0.3)
        st = bump_sulky(st, step=0.3, cap=0.85)
        self.assertAlmostEqual(st["mood"], -0.6)
        st = bump_sulky(st, step=0.5, cap=0.85)
        self.assertAlmostEqual(st["mood"], -0.85)

    def test_bump_warm_smoothly_recovers_from_sulky(self):
        st = {"mood": -0.6}
        st1 = bump_warm(st, step=0.25, cap=0.85)
        self.assertAlmostEqual(st1["mood"], -0.35)
        self.assertEqual(mood_label(st1), "mild_sulky")
        st2 = bump_warm(st1, step=0.25, cap=0.85)
        self.assertAlmostEqual(st2["mood"], -0.10)
        self.assertEqual(mood_label(st2), "neutral")
        st3 = bump_warm(st2, step=0.35, cap=0.85)
        self.assertAlmostEqual(st3["mood"], 0.25)
        self.assertEqual(mood_label(st3), "happy")


class TestAdvanceOnUserMessage(unittest.TestCase):
    def test_cold_gap_never_pushes_negative(self):
        """普通间隔 / cold 档绝不扣分摆脸色。"""
        now = 10_000.0
        st = advance_on_user_message(
            neutral_state(),
            "刚忙完回来",
            now_ts=now,
            mode="balanced",
            heat="cold",
            prev_seen_ts=now - 1800,
        )
        self.assertEqual(st["mood"], 0.0)
        self.assertEqual(emotion_directive(st), "")

    def test_hot_chat_warms_gradually(self):
        now = 10_000.0
        st = neutral_state()
        for i in range(3):
            st = advance_on_user_message(
                st,
                "嗯嗯对的",
                now_ts=now + i * 30,
                mode="balanced",
                heat="hot",
                prev_seen_ts=now + i * 30 - 30,
            )
            st["ts"] = now + i * 30
        self.assertGreaterEqual(st["mood"], NEUTRAL_FLOOR)
        self.assertEqual(mood_label(st), "happy")

    def test_first_contact_guard_prevents_hot_boost(self):
        st = advance_on_user_message(
            neutral_state(),
            "你好",
            now_ts=10_000.0,
            mode="balanced",
            heat="hot",
            prev_seen_ts=None,
        )
        self.assertEqual(st["mood"], 0.0)

    def test_soothe_smoothly_calms_sulky(self):
        now = 10_000.0
        sulky = {"mood": -0.7, "ts": now - 60}
        after_one = advance_on_user_message(
            sulky,
            "抱抱对不起啦",
            now_ts=now,
            mode="balanced",
            heat="warm",
            prev_seen_ts=now - 60,
        )
        self.assertGreater(after_one["mood"], sulky["mood"])
        self.assertLess(after_one["mood"], 0.0)  # 不会一次性从委屈硬跳大开心

    def test_time_decay_is_strictly_monotonic(self):
        st = {"mood": -0.8}
        prev_abs = abs(st["mood"])
        for hours in (1, 6, 12, 24, 47.9, 48.0, 48.1, 72, 168):
            decayed = decay_time(st, hours * 3600.0, half_life_hours=6.0)
            cur_abs = abs(decayed["mood"])
            self.assertLessEqual(cur_abs, prev_abs)
            prev_abs = cur_abs

    def test_clock_rollback_and_nan_safe(self):
        st = {"mood": -0.5}
        self.assertEqual(decay_time(st, -100, 6.0)["mood"], -0.5)
        self.assertEqual(decay_time(st, float("nan"), 6.0)["mood"], -0.5)
        self.assertEqual(decay_time(st, 3600, 0.0)["mood"], -0.5)


class TestDirectivesAndSoothe(unittest.TestCase):
    def test_directives_for_all_bands(self):
        self.assertEqual(emotion_directive({"mood": 0.0}), "")
        self.assertEqual(emotion_directive({"mood": 0.19}), "")
        self.assertEqual(emotion_directive({"mood": -0.19}), "")
        self.assertIn("心情不错", emotion_directive({"mood": 0.25}))
        self.assertIn("略微淡淡", emotion_directive({"mood": -0.30}))
        self.assertIn("小委屈", emotion_directive({"mood": -SULKY_STRONG_THRESHOLD}))

    def test_reunion_directive_triggers_directly_on_days_absence(self):
        self.assertEqual(reunion_directive(neutral_state(), "continuous"), "")
        self.assertIn("开心", reunion_directive(neutral_state(), "days"))
        self.assertIn("早就淡了", reunion_directive({"mood": -0.4}, "long_absence"))

    def test_soothe_words_parse_and_match(self):
        self.assertEqual(parse_soothe_words("乖，抱抱, 摸摸 "), ["乖", "抱抱", "摸摸"])
        self.assertTrue(hit_soothe("哈哈笑死我了"))
        self.assertTrue(hit_soothe("自定义词命中", ["自定义词"]))
        self.assertFalse(hit_soothe("普通一句", DEFAULT_SOOTHE_WORDS))

    def test_cold_war_rank_and_directive(self):
        now = 1_700_000_000.0
        self.assertEqual(cold_war_stage(now - 10 * 3600, now), "")
        self.assertEqual(cold_war_stage(now - 2 * 86400, now), "miss")
        self.assertEqual(cold_war_stage(now - 4 * 86400, now), "probe")
        self.assertEqual(cold_war_stage(now - 8 * 86400, now), "disappoint")
        self.assertEqual(cold_war_stage(now - 15 * 86400, now), "withdraw")
        self.assertEqual(cold_war_stage_rank("withdraw"), 4)
        self.assertTrue(cold_war_proactive_directive("miss", neutral_state()))
        self.assertEqual(cold_war_proactive_directive("miss", {"mood": 0.5}), "")


if __name__ == "__main__":
    unittest.main()
