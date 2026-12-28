# -*- coding: utf-8 -*-
"""time minimal 极简档位与 typing_preset 发送节奏预设测试。"""

from __future__ import annotations

import json
import unittest
from pathlib import Path

from humanizer_core.config_facade import TypedConfig
from humanizer_core.presets import (
    TIME_MODES,
    TYPING_PRESETS,
    explain_override,
    preset_value,
)

_ROOT = Path(__file__).resolve().parent.parent


class TestTimeMinimalAndTypingPreset(unittest.TestCase):
    """档位事实源 + schema + main.py getter 覆盖行为验证。"""

    def test_time_minimal_disables_life_and_secondary_blocks(self):
        self.assertIn("minimal", TIME_MODES)
        for key in (
            "rhythm_enable",
            "continuity_inject",
            "include_calendar",
            "include_last_chat",
            "enable_life",
        ):
            self.assertIs(preset_value(TIME_MODES, "minimal", key), False)

    def test_typing_presets_define_three_rhythms_and_custom(self):
        self.assertEqual(
            set(TYPING_PRESETS), {"custom", "snappy", "natural", "unhurried"}
        )
        self.assertEqual(TYPING_PRESETS["custom"], {})
        self.assertLess(
            TYPING_PRESETS["snappy"]["delay_max"],
            TYPING_PRESETS["natural"]["delay_max"],
        )
        self.assertLess(
            TYPING_PRESETS["natural"]["delay_max"],
            TYPING_PRESETS["unhurried"]["delay_max"],
        )
        # explain_override 支持 typing 域
        exp = explain_override(
            "typing", "delay_max", mode="snappy", raw=12.0, default=12.0
        )
        self.assertTrue(exp["overridden"])
        self.assertEqual(exp["source"], "preset")
        self.assertEqual(exp["value"], 4.0)

    def test_schema_exposes_minimal_and_typing_preset(self):
        schema = json.loads((_ROOT / "_conf_schema.json").read_text(encoding="utf-8"))
        self.assertIn("minimal", schema["time"]["items"]["awareness_mode"]["options"])
        tp = schema["typing"]["items"]["typing_preset"]
        self.assertEqual(tp["default"], "custom")
        self.assertEqual(tp["options"], ["custom", "snappy", "natural", "unhurried"])

    def test_main_getters_apply_minimal_and_typing_preset_without_mutating_config(self):
        from main import HumanizerPlugin

        h = HumanizerPlugin.__new__(HumanizerPlugin)
        h.config = {
            "persona": {"preset": "custom"},
            "time": {
                "awareness_mode": "minimal",
                "enable_life": True,
                "rhythm_enable": True,
            },
            "typing": {
                "typing_preset": "snappy",
                "delay_min": 3.0,
                "delay_max": 12.0,
                "debounce_time": 4.0,
                "adaptive_max_total_wait": 18.0,
                "debounce_enable": True,
            },
        }
        h._typed_config = TypedConfig(h.config)

        # minimal 档关闭虚拟日程和节律，但磁盘/config 原始值未改动
        self.assertIs(h._life("enable_life", True), False)
        self.assertIs(h._time_flag("rhythm_enable", True), False)
        self.assertIs(h.config["time"]["enable_life"], True)

        # snappy 档覆盖延迟与防抖阈值，但不影响 debounce_enable 独立开关
        self.assertAlmostEqual(h._t_num("delay_min", 1.5), 0.5)
        self.assertAlmostEqual(h._t_num("delay_max", 12.0), 4.0)
        self.assertAlmostEqual(h._d_num("debounce_time", 2.0), 1.5)
        self.assertAlmostEqual(h._d_num("adaptive_max_total_wait", 12.0), 8.0)
        self.assertIs(h._d("enable", False), True)
        self.assertEqual(h.config["typing"]["delay_max"], 12.0)

        # 切回 custom 档立即恢复用户原配置
        h.config["typing"]["typing_preset"] = "custom"
        self.assertAlmostEqual(h._t_num("delay_max", 12.0), 12.0)
        self.assertAlmostEqual(h._d_num("debounce_time", 2.0), 4.0)


if __name__ == "__main__":
    unittest.main()
