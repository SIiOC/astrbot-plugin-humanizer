# -*- coding: utf-8 -*-
"""v4.3.6 回归：省略号频率表述改「绝对频率」+ 风格档案去施压。

背景（2026-11-20 实测）：bot 回复含省略号比例
  11-17 71.9% → 11-18 72.0% → 11-19 82.1% → 11-20 84.2%
而真实语料只有 43%。位置已全在句中（句首 0），问题变成「频率过高」。

根因：①裸百分比「省略号 43%」被读成「接近一半，多写点」；
②风格档案里 5 个字段反复强调省略号（description「多省略号」/
sentence_patterns「多用省略号」/decision_rules「用省略号缓冲」/
avoid「缺少停顿和缓冲」（反向施压）/catchphrases「那个……」起手式）。
"""

import os
import unittest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TestEllipsisAbsoluteLine(unittest.TestCase):
    """绝对频率表述：准确、不激进、措辞统一。"""

    def _f(self, ratio):
        from style_core.fingerprint import _ellipsis_absolute_line

        return _ellipsis_absolute_line({"ellipsis_ratio": ratio})

    def test_real_corpus_43pct_reads_every_2_3(self):
        """真实语料 43% 应表述为「每 2–3 条里 1 条」，而不是「每 2 条」（会被读成一半）。"""
        line = self._f(0.43)
        self.assertIn("每 2–3 条里 1 条", line)
        self.assertNotIn("每 2 条消息里", line)

    def test_low_ratio_not_aggressive(self):
        """5% 不能被说成「每 2 条」，必须是「每 20 条」。"""
        line = self._f(0.05)
        self.assertIn("20", line)
        self.assertNotIn("每 2 条", line)

    def test_high_ratio_uses_percent(self):
        """60%+ 区间会塌缩，改用百分比保持准确。"""
        line = self._f(0.60)
        self.assertIn("60%", line)

    def test_zero_ratio_says_dont_add(self):
        self.assertIn("不要主动加", self._f(0.0))

    def test_no_double_about(self):
        """措辞不能出现「大约……大约」这种重复。"""
        for r in (0.05, 0.1, 0.2, 0.43):
            with self.subTest(ratio=r):
                self.assertLessEqual(self._f(r).count("大约"), 1)

    def test_always_states_position_and_density(self):
        """每条表述都要带「句中」与「一条最多一次」两个约束。"""
        for r in (0.2, 0.43, 0.6):
            with self.subTest(ratio=r):
                line = self._f(r)
                self.assertIn("句中", line)
                self.assertIn("一条最多一次", line)


class TestPromptNoBareRatio(unittest.TestCase):
    """提示词里不应再出现裸「省略号 43%」这种容易被放大的写法。"""

    def test_prompt_uses_absolute_not_bare_pct(self):
        from style_core.fingerprint import fingerprint_prompt

        prompt = fingerprint_prompt(
            {"sample_size": 100, "avg_chars": 20, "ellipsis_ratio": 0.43}
        )
        self.assertNotIn("省略号 43%", prompt)
        self.assertIn("省略号用得克制", prompt)

    def test_prompt_keeps_particle_ratio(self):
        """语气词的比例行不受影响。"""
        from style_core.fingerprint import fingerprint_prompt

        prompt = fingerprint_prompt(
            {"sample_size": 100, "avg_chars": 20, "particle_ratio": 0.47}
        )
        self.assertIn("47%", prompt)


if __name__ == "__main__":
    unittest.main()
