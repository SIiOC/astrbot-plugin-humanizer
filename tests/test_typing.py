# -*- coding: utf-8 -*-
"""极简拟人打字延迟单元测试（humanizer_core/typing.py）。"""

import random
import unittest

from humanizer_core.typing import (
    DEFAULT_DELAY_MAX,
    HOT_FACTOR,
    NIGHT_FACTOR,
    clamp_delay,
    compute_delay,
    heat_factor,
    settle_delay,
    time_factor,
)


class TestFactorsAndClamp(unittest.TestCase):
    def test_time_factor(self):
        self.assertEqual(time_factor(None), 1.0)
        self.assertEqual(time_factor(14), 1.0)
        self.assertEqual(time_factor(23), NIGHT_FACTOR)
        self.assertEqual(time_factor(2), NIGHT_FACTOR)
        self.assertEqual(time_factor(7), 1.0)

    def test_heat_factor(self):
        self.assertEqual(heat_factor("hot"), HOT_FACTOR)
        self.assertEqual(heat_factor("warm"), 1.0)
        self.assertEqual(heat_factor("cold"), 1.0)

    def test_clamp_delay_swaps_and_handles_zero(self):
        self.assertEqual(clamp_delay(20.0, delay_min=1.5, delay_max=12.0), 12.0)
        self.assertEqual(clamp_delay(0.5, delay_min=1.5, delay_max=12.0), 1.5)
        self.assertEqual(clamp_delay(5.0, delay_min=10.0, delay_max=2.0), 5.0)
        self.assertEqual(clamp_delay(20.0, delay_min=0.0, delay_max=0.0), 20.0)


class TestComputeDelay(unittest.TestCase):
    def test_deterministic_with_seed(self):
        a = compute_delay("今天天气不错", delay_min=1.0, delay_max=12.0, rng=random.Random(42))
        b = compute_delay("今天天气不错", delay_min=1.0, delay_max=12.0, rng=random.Random(42))
        self.assertEqual(a, b)

    def test_longer_reply_takes_longer(self):
        short = compute_delay("嗯", delay_min=0.0, delay_max=30.0, rng=random.Random(1))
        long_ = compute_delay("这是一段稍微长一点的回复内容用来测试长度正相关", delay_min=0.0, delay_max=30.0, rng=random.Random(1))
        self.assertGreater(long_, short)

    def test_hot_faster_and_night_slower(self):
        warm = compute_delay("这是一句正常长度的回复内容", delay_min=0.0, delay_max=30.0, heat="warm", hour=14, rng=random.Random(7))
        hot = compute_delay("这是一句正常长度的回复内容", delay_min=0.0, delay_max=30.0, heat="hot", hour=14, rng=random.Random(7))
        night = compute_delay("这是一句正常长度的回复内容", delay_min=0.0, delay_max=30.0, heat="warm", hour=1, rng=random.Random(7))
        self.assertLess(hot, warm)
        self.assertGreater(night, warm)

    def test_respects_bounds(self):
        d = compute_delay("字" * 200, delay_min=1.5, delay_max=DEFAULT_DELAY_MAX, rng=random.Random(3))
        self.assertLessEqual(d, DEFAULT_DELAY_MAX)
        d2 = compute_delay("", delay_min=1.5, delay_max=DEFAULT_DELAY_MAX, rng=random.Random(3))
        self.assertGreaterEqual(d2, 1.5)


class TestSettleDelay(unittest.TestCase):
    def test_subtracts_elapsed_and_floors_zero(self):
        self.assertAlmostEqual(settle_delay(10.0, 3.0), 7.0)
        self.assertEqual(settle_delay(10.0, 35.0), 0.0)
        self.assertEqual(settle_delay(float("nan"), 3.0), 0.0)
        self.assertAlmostEqual(settle_delay(8.0, float("nan")), 8.0)


if __name__ == "__main__":
    unittest.main()
