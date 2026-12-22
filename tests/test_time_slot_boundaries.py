# -*- coding: utf-8 -*-
"""v4.3.1（A5）：自然时段表统一后的边界行为钉死。

历史背景：插件内曾存在两张**刻意不同**的时段划分表——
- humanizer_core/life.py  _NATURAL_SLOTS（basic_life_slot，tuple 表）：
  深夜 00:00-05:00 / 凌晨 05:00-08:00 / 上午 08:00-11:00 / 中午 11:00-13:00 /
  下午 13:00-17:00 / 傍晚 17:00-19:00 / 晚上 19:00-23:00 / 深夜 23:00-24:00；
- humanizer_core/time_flow.py _NATURAL_SLOTS（timeline_slot，dict 表，
  proactive.py 投递表与之同界）：
  凌晨 00:00-06:00 / 早上 06:00-09:00 / 上午 09:00-12:00 / 中午 12:00-14:00 /
  下午 14:00-18:00 / 傍晚 18:00-20:00 / 晚上 20:00-23:00 / 深夜 23:00-24:00。

审查 A5 认定该分歧为 bug：life 注释自称「与 proactive.py 保持一致」实则
不同，两块可同注一个 prompt 致时段自相矛盾。v4.3.1 起 life 表改为引用
time_flow 单一事实源（派生同构元组），本文件按原 docstring 约定
「合并必须先改本文件的预期」同步改写：差异点断言全部翻转为一致性断言。
"""

import os
import sys
import unittest
from datetime import datetime

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from humanizer_core.life import _NATURAL_SLOTS as life_table
from humanizer_core.life import time_slot_of as life_slot
from humanizer_core.proactive import time_slot_of as proactive_slot
from humanizer_core.time_flow import _NATURAL_SLOTS as timeline_table
from humanizer_core.time_flow import section_of as timeline_section


def _minutes(hhmm: str) -> int:
    h, m = map(int, hhmm.split(":"))
    return h * 60 + m


def _dt(hhmm: str) -> datetime:
    h, m = map(int, hhmm.split(":"))
    return datetime(2026, 9, 11, h, m)


# 统一后的唯一边界规格（time_flow 事实源）：0/6/9/12/14/18/20/23 点
UNIFIED_CASES = {
    "00:00": "凌晨",
    "05:59": "凌晨",
    "06:00": "早上",
    "08:59": "早上",
    "09:00": "上午",
    "11:59": "上午",
    "12:00": "中午",
    "13:59": "中午",
    "14:00": "下午",
    "17:59": "下午",
    "18:00": "傍晚",
    "19:59": "傍晚",
    "20:00": "晚上",
    "22:59": "晚上",
    "23:00": "深夜",
    "23:59": "深夜",
}


class TestLifeBasicSlots(unittest.TestCase):
    """basic_life_slot（life.py）：v4.3.1 起与 timeline 同界，datetime 入参。"""

    def test_boundaries(self):
        for hhmm, want in UNIFIED_CASES.items():
            with self.subTest(hhmm):
                self.assertEqual(life_slot(_dt(hhmm)), want)


class TestTimelineSections(unittest.TestCase):
    """timeline_slot（time_flow.section_of）：0/6/9/12/14/18/20/23 点边界，分钟入参。"""

    def test_boundaries(self):
        for hhmm, want in UNIFIED_CASES.items():
            with self.subTest(hhmm):
                self.assertEqual(timeline_section(_minutes(hhmm)), want)


class TestCrossTableConsistency(unittest.TestCase):
    """v4.3.1（A5）：两表（含 proactive 投递表）任意时刻归属一致。"""

    def test_former_divergence_points_now_agree(self):
        # 原分歧代表点（旧 life 表 vs timeline 表）统一后必须一致
        for hhmm in ("00:30", "06:30", "13:30", "17:30", "19:30", "23:30"):
            with self.subTest(hhmm):
                self.assertEqual(
                    life_slot(_dt(hhmm)),
                    timeline_section(_minutes(hhmm)),
                    f"{hhmm} 两表归属必须一致",
                )

    def test_tables_are_isomorphic(self):
        """life 元组表必须是 time_flow dict 表的逐段同构派生（小时口径）。"""
        derived = tuple(
            (start // 60, end // 60, name)
            for name, (start, end) in timeline_table.items()
        )
        self.assertEqual(life_table, derived)

    def test_full_day_minute_sweep(self):
        """全天 1440 分钟逐点对照：life / time_flow / proactive 三处一致。"""
        for minute in range(1440):
            dt = datetime(2026, 9, 11, minute // 60, minute % 60)
            want = timeline_section(minute)
            self.assertEqual(life_slot(dt), want, msg=f"minute={minute}")
            self.assertEqual(proactive_slot(dt), want, msg=f"minute={minute}")


if __name__ == "__main__":
    unittest.main()
