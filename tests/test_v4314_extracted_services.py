# -*- coding: utf-8 -*-
"""v4.3.14 main.py 渐进拆分后的服务模块边界与薄委托回归测试。"""

from __future__ import annotations

import unittest
from pathlib import Path
from types import SimpleNamespace

from services import life_timeline, proactive_delivery, style_commands

_ROOT = Path(__file__).resolve().parent.parent


class TestExtractedServices(unittest.TestCase):
    """确认三个新拆出的服务模块可独立导入且主入口保持薄委托。"""

    def test_services_expose_expected_entrypoints(self):
        for fn in (
            "life_state_text",
            "life_block",
            "ensure_life_state",
            "build_life_prompt",
            "life_daily_loop",
        ):
            self.assertTrue(callable(getattr(life_timeline, fn, None)), fn)

        for fn in (
            "generate_proactive_reply",
            "save_proactive_history",
            "resolve_platform_self_id",
            "send_aiocqhttp_with_self_id",
            "send_via_stages",
            "get_curr_persona_prompt",
        ):
            self.assertTrue(callable(getattr(proactive_delivery, fn, None)), fn)

        for fn in (
            "resolve_allowed_corpus_path",
            "load_custom_corpus_files",
            "maybe_extract_from_config",
            "load_colleague_input",
            "cmd_style_import",
            "cmd_style_learn",
            "cmd_style_refine",
            "build_profile",
        ):
            self.assertTrue(callable(getattr(style_commands, fn, None)), fn)

    def test_life_timeline_persona_prompt_text_handles_dict_and_object(self):
        self.assertEqual(life_timeline.persona_prompt_text({"prompt": " 设定A "}), "设定A")
        self.assertEqual(
            life_timeline.persona_prompt_text(SimpleNamespace(system_prompt=" 设定B ")),
            "设定B",
        )
        self.assertEqual(life_timeline.persona_prompt_text(None), "")

    def test_main_py_line_count_reduced_below_5500(self):
        lines = (_ROOT / "main.py").read_text(encoding="utf-8").splitlines()
        self.assertLess(len(lines), 5500, f"main.py 行数应显著瘦身，实际 {len(lines)}")


if __name__ == "__main__":
    unittest.main()
