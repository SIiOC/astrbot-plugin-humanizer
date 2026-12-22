# -*- coding: utf-8 -*-
"""v4.3.5 回归：省略号位置——不给硬配额、few-shot 不示范句首起手式。

背景（2026-11-19 实测）：bot 回复 **93.8% 以「……」开头、句尾 0%**；而真实语料
2210 条里省略号**全部在句中**（句首 0 / 句尾 0）。根因两条：
1. 提示词硬配额「每 2–3 条至少 1 条用「……」」与统计行重复约束 → 模型过度补偿；
2. `select_exemplars` 前两条强制从「带省略号」的样本里挑 → 示范了起手式。
"""

import os
import unittest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TestNoEllipsisQuota(unittest.TestCase):
    """硬配额必须已被移除（它是过度补偿的直接诱因）。"""

    def test_prompt_has_no_ellipsis_quota(self):
        from style_core.fingerprint import fingerprint_prompt

        prompt = fingerprint_prompt(
            {"sample_size": 100, "avg_chars": 20, "ellipsis_ratio": 0.43,
             "particle_ratio": 0.47}
        )
        self.assertNotIn("每 2–3 条至少 1 条用「……」", prompt)
        self.assertNotIn("每 2–3 条至少 1 条用「...」", prompt)

    def test_ellipsis_example_not_head_style(self):
        """「……好」是句首起手式，不能作为示例出现在提示词里。"""
        from style_core.fingerprint import fingerprint_prompt

        prompt = fingerprint_prompt({"sample_size": 100, "avg_chars": 20})
        self.assertNotIn("「……好」", prompt)

    def test_ratio_line_kept(self):
        """频次约束仍要存在，但 v4.3.6 起改为绝对频率而非裸百分比。"""
        from style_core.fingerprint import fingerprint_prompt

        prompt = fingerprint_prompt({"sample_size": 100, "ellipsis_ratio": 0.43})
        self.assertIn("省略号", prompt)
        # 裸百分比已被绝对频率取代（避免被读成「接近一半，多写点」）
        self.assertNotIn("省略号 43%", prompt)
        self.assertIn("省略号用得克制", prompt)


class TestExemplarSkipsHeadEllipsis(unittest.TestCase):
    """few-shot 不得示范以省略号开头的样本。"""

    def test_head_ellipsis_samples_excluded(self):
        from style_core.fingerprint import select_exemplars

        texts = [
            "……好",                       # 句首省略号——应被排除
            "……嗯",                       # 句首省略号——应被排除
            "为什么......?",                # 句中
            "我明白了......",               # 句尾
            "行吧",                        # 无
            "今天有点累啊",                 # 无
        ]
        picked = select_exemplars(texts, {"ellipsis_ratio": 0.4}, limit=3)
        for item in picked:
            with self.subTest(item=item):
                self.assertFalse(
                    item.lstrip().startswith(("……", "...")),
                    f"few-shot 不得示范句首省略号：{item!r}",
                )

    def test_returns_up_to_limit(self):
        from style_core.fingerprint import select_exemplars

        texts = ["为什么......?", "我明白了......", "行吧", "今天有点累啊", "吃了吗"]
        picked = select_exemplars(texts, {"ellipsis_ratio": 0.4}, limit=3)
        self.assertLessEqual(len(picked), 3)
        self.assertGreaterEqual(len(picked), 1)


class TestEllipsisPositionsMetric(unittest.TestCase):
    """style_audit 的位置分布指标。"""

    def test_counts_head_mid_tail(self):
        from tools.style_audit import ellipsis_positions

        texts = [
            "……好",          # head
            "……嗯",          # head
            "为什么......?",   # mid
            "我明白了......",  # tail
            "行吧",           # none
        ]
        pos = ellipsis_positions(texts)
        self.assertEqual(pos["head_ratio"], 0.4)
        self.assertEqual(pos["mid_ratio"], 0.2)
        self.assertEqual(pos["tail_ratio"], 0.2)
        self.assertEqual(pos["with_ellipsis_ratio"], 0.8)

    def test_all_head_regression(self):
        """复现 2026-11-19 现场：全句首。"""
        from tools.style_audit import ellipsis_positions

        texts = [f"……第{i}句" for i in range(10)]
        pos = ellipsis_positions(texts)
        self.assertEqual(pos["head_ratio"], 1.0)
        self.assertEqual(pos["mid_ratio"], 0.0)

    def test_empty_input(self):
        from tools.style_audit import ellipsis_positions

        pos = ellipsis_positions([])
        self.assertEqual(pos["head_ratio"], 0.0)
        self.assertEqual(pos["with_ellipsis_ratio"], 0.0)


if __name__ == "__main__":
    unittest.main()
