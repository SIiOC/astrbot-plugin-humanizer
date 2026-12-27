# -*- coding: utf-8 -*-
"""单轴情绪时间衰减单调性与持久化迁移测试。"""

import json
import tempfile
import unittest
from pathlib import Path

from humanizer_core.emotion import decay_time, reunion_directive
from humanizer_core.state import PersonaStateStore


class TestMonotonicSingleHalfLifeDecay(unittest.TestCase):
    def test_exact_half_life(self):
        st = {"mood": -0.8}
        after = decay_time(st, 6 * 3600, half_life_hours=6.0)
        self.assertAlmostEqual(after["mood"], -0.4, places=3)

    def test_no_rebound_across_two_day_boundary(self):
        """回归 R8-C F5：2 天边界附近必须严格单调，绝不出现 32 倍反弹。"""
        st = {"mood": -0.8}
        before_2d = abs(decay_time(st, 1.999 * 86400, half_life_hours=6.0)["mood"])
        at_2d = abs(decay_time(st, 2.000 * 86400, half_life_hours=6.0)["mood"])
        after_2d = abs(decay_time(st, 2.001 * 86400, half_life_hours=6.0)["mood"])
        self.assertGreaterEqual(before_2d, at_2d)
        self.assertGreaterEqual(at_2d, after_2d)

    def test_reunion_works_even_after_mood_decayed_to_zero(self):
        decayed = decay_time({"mood": -0.6}, 5 * 86400, half_life_hours=6.0)
        self.assertAlmostEqual(decayed["mood"], 0.0, places=3)
        self.assertTrue(reunion_directive(decayed, "days"))


class TestPersonaStateStoreMigration(unittest.TestCase):
    def test_load_migrates_legacy_format_and_reads_new_format(self):
        with tempfile.TemporaryDirectory() as tmp:
            p = Path(tmp) / "persona_state.json"
            p.write_text(
                json.dumps(
                    {
                        "version": 1,
                        "emotions": {
                            "u_old_sulky": {"emotion": "sulky", "intensity": 0.5, "ts": 1000.0},
                            "u_old_appy": {"emotion": "appy", "intensity": 0.4, "ts": 1001.0},
                            "u_new": {"mood": -0.35, "ts": 1002.0},
                            "u_bad": {"emotion": "unknown", "intensity": "x"},
                        },
                    }
                ),
                encoding="utf-8",
            )
            store = PersonaStateStore(p)
            loaded = store.load()
            self.assertEqual(loaded["u_old_sulky"], {"mood": -0.5, "ts": 1000.0})
            self.assertEqual(loaded["u_old_appy"], {"mood": 0.4, "ts": 1001.0})
            self.assertEqual(loaded["u_new"], {"mood": -0.35, "ts": 1002.0})
            self.assertNotIn("u_bad", loaded)


if __name__ == "__main__":
    unittest.main()
