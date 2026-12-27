# -*- coding: utf-8 -*-
"""跨天冷落弧线与短周期 max_unanswered 解耦测试。"""

import unittest

from humanizer_core.emotion import (
    cold_war_proactive_directive,
    cold_war_stage,
    cold_war_stage_rank,
    parse_thresholds_days,
)
from services.proactive_state import ProactiveState


class TestColdWarThresholdsAndStages(unittest.TestCase):
    def test_parse_thresholds_valid_and_fallback(self):
        self.assertEqual(parse_thresholds_days("1,3,7,14"), (1.0, 3.0, 7.0, 14.0))
        self.assertEqual(parse_thresholds_days("2，5，10"), (2.0, 5.0, 10.0))
        self.assertEqual(parse_thresholds_days("invalid"), (1, 3, 7, 14))
        self.assertEqual(parse_thresholds_days("3"), (1, 3, 7, 14))

    def test_stage_progression(self):
        base = 1_700_000_000.0
        self.assertEqual(cold_war_stage(base, base + 0.5 * 86400), "")
        self.assertEqual(cold_war_stage(base, base + 1.1 * 86400), "miss")
        self.assertEqual(cold_war_stage(base, base + 3.1 * 86400), "probe")
        self.assertEqual(cold_war_stage(base, base + 7.1 * 86400), "disappoint")
        self.assertEqual(cold_war_stage(base, base + 14.1 * 86400), "withdraw")

    def test_directive_suppressed_only_when_happy(self):
        self.assertTrue(cold_war_proactive_directive("probe", {"mood": 0.0}))
        self.assertTrue(cold_war_proactive_directive("probe", {"mood": -0.4}))
        self.assertEqual(cold_war_proactive_directive("probe", {"mood": 0.35}), "")


class TestColdWarDecoupledFromMaxUnanswered(unittest.TestCase):
    def _make_state(self, now_box, *, cold_war=True):
        cfg = {"proactive_max_unanswered": 6}
        emo = {
            "emotion_enable": True,
            "emotion_cold_war": cold_war,
            "cold_war_thresholds_days": "1,3,7,14",
        }
        return ProactiveState(
            config_getter=lambda k, d=None: cfg.get(k, d),
            emotion_config_getter=lambda k, d=None: emo.get(k, d),
            clock=lambda: now_box[0],
        )

    def test_pending_stage_allows_one_touch_per_tier_and_resets_on_reply(self):
        t0 = 1_700_000_000.0
        now = [t0]
        ps = self._make_state(now, cold_war=True)
        umo = "qq:FriendMessage:10001"
        ps.note_user_message(umo, t0)
        ps.unanswered[umo] = 6  # 已打满短周期上限

        # 未满 1 天：不豁免
        now[0] = t0 + 12 * 3600
        self.assertEqual(ps.pending_cold_war_stage(umo), "")

        # 满 1 天：允许 miss 档触发 1 次
        now[0] = t0 + 1.2 * 86400
        self.assertEqual(ps.pending_cold_war_stage(umo), "miss")
        ps.mark_cold_war_stage_sent(umo, "miss")
        self.assertEqual(ps.pending_cold_war_stage(umo), "")

        # 满 3 天：跨入 probe 档再允许 1 次
        now[0] = t0 + 3.2 * 86400
        self.assertEqual(ps.pending_cold_war_stage(umo), "probe")
        ps.mark_cold_war_stage_sent(umo, "probe")
        self.assertEqual(ps.pending_cold_war_stage(umo), "")

        # 用户一旦回复：计数与已发冷落档位同步清零
        ps.note_user_message(umo, now[0])
        self.assertEqual(ps.unanswered[umo], 0)
        self.assertNotIn(umo, ps.cold_war_sent_stage)

    def test_disabled_cold_war_never_bypasses(self):
        t0 = 1_700_000_000.0
        now = [t0 + 5 * 86400]
        ps = self._make_state(now, cold_war=False)
        ps.last_user_ts["u1"] = t0
        self.assertEqual(ps.pending_cold_war_stage("u1"), "")

    def test_rank_order(self):
        self.assertEqual(
            [cold_war_stage_rank(s) for s in ("", "miss", "probe", "disappoint", "withdraw")],
            [0, 1, 2, 3, 4],
        )


if __name__ == "__main__":
    unittest.main()
