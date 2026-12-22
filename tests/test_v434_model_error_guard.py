# -*- coding: utf-8 -*-
"""v4.3.4 回归：主动消息不得把「模型失败文本」当成模型输出。

背景（2026-11-17 实测）：抖音与 QQ 主动消息双双卡在
`主动消息非正常问候，放弃发送: 'All chat models failed: BadRequestError...'`。
真因是模型供应商内容审核拦截（`data_inspection_failed`）后，框架把错误串
塞进 `completion_text`，插件把它当模型输出做问候校验 → 丢弃 → 故障被掩盖。
更糟：短错误串可能被直接发给用户。
"""

import os
import unittest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TestModelErrorDetection(unittest.TestCase):
    """looks_like_model_error 判定。"""

    def _f(self, text):
        from humanizer_core.proactive import looks_like_model_error

        return looks_like_model_error(text)

    def test_real_world_failure_strings_detected(self):
        """真实日志里出现过的两条失败串都必须被识别。"""
        cases = [
            "All chat models failed: BadRequestError: Error code: 400 - "
            "{'error': {'code': 'data_inspection_failed', 'message': 'Input text "
            "data may contain inappropriate content.'}}",
            "All chat models failed: BadRequestError: Error cod",
            "Error code: 400 - data_inspection_failed",
            "openai.BadRequestError: Error code: 400",
            "Internal Server Error",
            "Service Unavailable",
            "Rate limit reached",
            "Traceback (most recent call last):\n  File ...",
        ]
        for text in cases:
            with self.subTest(text=text[:48]):
                self.assertTrue(self._f(text), f"应识别为失败文本：{text[:60]}")

    def test_normal_replies_not_flagged(self):
        """正常主动消息不得误判（含常见问候与中英混排）。"""
        cases = [
            "在干嘛呢",
            "刚看到消息，今天忙完了吗？",
            "早，还赖着呢",
            "点了家新开的轻食，纠结死",
            "起晚了，当早午饭啊",
            "456，该你了",
            "晚安，早点睡",
            "Hey, you around?",
            "今天 400 米跑得好累",  # 含数字但不含 error code 模式
        ]
        for text in cases:
            with self.subTest(text=text):
                self.assertFalse(self._f(text), f"不应误判：{text}")

    def test_empty_and_blank(self):
        for text in ("", "   ", None):
            self.assertFalse(self._f(text))


class TestIsPlausibleGreetingStillWorks(unittest.TestCase):
    """原有问候校验行为不得被新判据影响。"""

    def test_too_long_rejected(self):
        from humanizer_core.proactive import is_plausible_greeting

        self.assertFalse(is_plausible_greeting("啊" * 100))

    def test_reasoning_words_rejected(self):
        from humanizer_core.proactive import is_plausible_greeting

        self.assertFalse(is_plausible_greeting("根据以往记录，我已经回复过你了"))

    def test_normal_greeting_accepted(self):
        from humanizer_core.proactive import is_plausible_greeting

        self.assertTrue(is_plausible_greeting("在干嘛呢，今天忙完了吗"))


if __name__ == "__main__":
    unittest.main()
