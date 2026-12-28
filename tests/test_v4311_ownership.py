# -*- coding: utf-8 -*-
"""v4.3.11 回归：生活状态注入的主语与归属护栏。

典型缺陷：LLM 时间线模式注入的「当前时段：下午（14:00-16:30）· 图书馆自习写作业
· 在图书馆」缺少主语，模型在推理时误将 bot 自己的日程当作用户的所在。
修复：标签改为「你自己当前时段/你自己当前状态」+ 注入归属护栏。
"""

import os
import sys
import unittest
from datetime import datetime

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from humanizer_core.time_flow import (  # noqa: E402
    CHINA_TZ,
    STATE_OWNERSHIP_GUARD,
    build_state_block,
)


class TestStateOwnershipGuard(unittest.TestCase):
    def setUp(self):
        self.now = datetime(2026, 6, 1, 14, 30, tzinfo=CHINA_TZ)
        self.slot_text = (
            "下午（14:00-16:30） · 图书馆自习写作业 · 心情专注 · 在图书馆"
        )

    def test_guard_follows_state_line(self):
        block = build_state_block(
            self.now,
            "",
            self.slot_text,
            state_label="你自己当前时段",
        )
        self.assertIn(f"你自己当前时段：{self.slot_text}", block)
        self.assertIn(STATE_OWNERSHIP_GUARD, block)
        # 护栏必须跟在状态行后面（模型读到状态时立刻看到归属约束）
        self.assertLess(block.index("你自己当前时段"), block.index(STATE_OWNERSHIP_GUARD))
        # 明确否定“对方的位置/行程”，并要求不确定时询问
        self.assertIn("不是对方的位置或行程", STATE_OWNERSHIP_GUARD)
        self.assertIn("不要替对方编", STATE_OWNERSHIP_GUARD)
        self.assertIn("不确定就直接问", STATE_OWNERSHIP_GUARD)

    def test_guard_absent_without_state(self):
        block = build_state_block(self.now, "隔了一天")
        self.assertNotIn(STATE_OWNERSHIP_GUARD, block)

    def test_guard_also_with_basic_mode_label(self):
        block = build_state_block(
            self.now,
            "",
            "你正在：在吃早饭\n心情：平静",
            state_label="你自己当前状态",
        )
        self.assertIn("你自己当前状态：你正在：在吃早饭", block)
        self.assertIn(STATE_OWNERSHIP_GUARD, block)


class TestMainOwnershipWiring(unittest.TestCase):
    """静态钉住 main.py 接线：标签与 gap 关闭路径都带归属护栏。"""

    def setUp(self):
        with open(os.path.join(_ROOT, "main.py"), encoding="utf-8") as f:
            self.src = f.read()

    def test_life_state_labels_explicit_owner(self):
        # v4.3.14：生活状态标签下沉 services/life_timeline.py。
        with open(
            os.path.join(_ROOT, "services", "life_timeline.py"), encoding="utf-8"
        ) as f:
            life_src = f.read()
        self.assertIn('"你自己当前时段"', life_src)
        self.assertIn('"你自己当前状态"', life_src)
        # 旧的无主语标签不得再作为返回值出现
        self.assertNotIn('return text, "当前时段"', life_src)
        self.assertNotIn('self._life_block(), "当前状态"', life_src)
        self.assertNotIn('return text, "当前时段"', self.src)

    def test_gap_off_path_includes_guard(self):
        # v4.3.13（A-3）：移除 enable_gap=False 的早退分支后，所有非空状态行统一经
        # resolve_context_gates → build_state_block 输出，而 build_state_block
        # 对非空 state_text 无条件附带 STATE_OWNERSHIP_GUARD。
        self.assertIn("resolve_context_gates", self.src)
        self.assertIn("build_state_block(", self.src)
        block = build_state_block(
            datetime(2026, 4, 15, 19, 30),
            "",
            "你正在：吃晚饭",
            state_label="你自己当前状态",
        )
        self.assertIn(STATE_OWNERSHIP_GUARD, block)


if __name__ == "__main__":
    unittest.main()
