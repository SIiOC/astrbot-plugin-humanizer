# -*- coding: utf-8 -*-
"""发送前决策纯函数测试（humanizer_core/send_pipeline.py）。"""

import unittest

from humanizer_core.send_pipeline import (
    clamp_delay,
    dedupe_hit,
    match_observability,
    voice_only_sent,
)


class TestSendPipeline(unittest.TestCase):
    def test_voice_only_sent(self):
        self.assertTrue(voice_only_sent(["record:/tmp/a.mp3"]))
        self.assertFalse(voice_only_sent(["image:/tmp/a.png"]))
        self.assertFalse(voice_only_sent([]))
        self.assertFalse(voice_only_sent(None))

    def test_dedupe_hit_and_observability(self):
        score = dedupe_hit("好的我明白了这就去办。", ["好的我明白了这就去办"], 0.82)
        self.assertGreaterEqual(score, 0.82)
        obs = match_observability("好的我明白了这就去办。", ["好的我明白了这就去办"], 0.82)
        self.assertTrue(obs["hit"])
        self.assertGreaterEqual(obs["score"], 0.82)
        self.assertEqual(dedupe_hit("完全不同的一句测试内容", ["好的我明白了这就去办"], 0.82), 0.0)

    def test_clamp_delay(self):
        self.assertEqual(clamp_delay(25.0, 1.5, 12.0), 12.0)
        self.assertEqual(clamp_delay(0.2, 1.5, 12.0), 1.5)
        self.assertEqual(clamp_delay(5.0, 12.0, 1.5), 5.0)


if __name__ == "__main__":
    unittest.main()
