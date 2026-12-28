# -*- coding: utf-8 -*-
"""主动聊天防重复 / 去套路化、近期已发持久化与拦截闭环测试。"""

from __future__ import annotations

import asyncio
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from humanizer_core.proactive import (
    build_recent_proactive_avoid_block,
    is_repetitive_proactive,
    parse_recent_sent,
)
from humanizer_core.proactive_prompt import assemble_prompt
from services.proactive_state import ProactiveState


class TestProactiveAntiRepeatPure(unittest.TestCase):
    """纯函数：反序列化、提示词防重复块与发送前相似度拦截。"""

    def test_parse_recent_sent_filters_invalid_and_caps_per_session(self):
        raw = {
            "recent_sent": {
                "s1": [
                    {"ts": 100 + i, "text": f"消息\n第{i}条"}
                    for i in range(8)
                ] + [{"ts": 999, "text": "   "}, "bad"],
                "": [{"ts": 1, "text": "ignored"}],
            }
        }
        parsed = parse_recent_sent(raw, max_per_session=5)
        self.assertEqual(list(parsed.keys()), ["s1"])
        self.assertEqual(len(parsed["s1"]), 5)
        self.assertEqual(parsed["s1"][0]["text"], "消息 第3条")
        self.assertEqual(parsed["s1"][-1]["text"], "消息 第7条")

    def test_build_avoid_block_empty_when_no_recent(self):
        self.assertEqual(build_recent_proactive_avoid_block([]), "")
        self.assertEqual(build_recent_proactive_avoid_block(None), "")

    def test_build_avoid_block_sanitizes_and_limits_items(self):
        items = [
            {"ts": 1, "text": "刚煮了碗面，你吃了吗"},
            {"ts": 2, "text": "刚打完一局游戏，你那边呢"},
            {"ts": 3, "text": "外边下雨了\n记得带伞"},
        ]
        block = build_recent_proactive_avoid_block(items, max_items=2)
        self.assertIn("【避免重复上次的开场与套路】", block)
        self.assertNotIn("刚煮了碗面", block)
        self.assertIn("刚打完一局游戏", block)
        self.assertIn("外边下雨了 记得带伞", block)

    def test_assemble_prompt_inserts_recent_avoid_between_topic_and_emotion(self):
        out = assemble_prompt(
            "BASE",
            topic_block="|TOPIC",
            recent_avoid_block="|AVOID",
            emotion_block_text="|EMO",
            late_block_text="|LATE",
        )
        self.assertEqual(out, "BASE|TOPIC|AVOID|EMO|LATE")

    def test_is_repetitive_proactive_catches_duplicates_and_allows_fresh(self):
        recent = [
            {"ts": 1, "text": "刚煮了碗面加了个蛋，你那边吃饱了没？"},
            {"ts": 2, "text": "今天下雨好冷啊，记得多穿点衣服。"},
        ]
        # 完全一致（忽略标点）
        hit, _ = is_repetitive_proactive("今天下雨好冷啊记得多穿点衣服", recent)
        self.assertTrue(hit)
        # 高度雷同/同开头套路
        hit2, _ = is_repetitive_proactive("刚煮了碗面加了个蛋，你那边吃晚饭了没？", recent)
        self.assertTrue(hit2)
        # 全新话题和句式放行
        hit3, _ = is_repetitive_proactive("刚才刷到一只超像你家那只的橘猫，笑死我了", recent)
        self.assertFalse(hit3)
        # 短句不因字符重叠误杀
        hit4, _ = is_repetitive_proactive("睡了吗", [{"ts": 3, "text": "吃饭了吗"}])
        self.assertFalse(hit4)


class TestProactiveStateRecentSentPersistence(unittest.TestCase):
    """ProactiveState 持久化 recent_sent 与清理行为。"""

    def test_record_save_load_and_drop(self):
        with tempfile.TemporaryDirectory() as tmp:
            state_path = Path(tmp) / "proactive_state.json"
            clock_val = [1700000000.0]
            st = ProactiveState(state_file=state_path, clock=lambda: clock_val[0])
            st.note_user_message("u1", clock_val[0])
            for i in range(7):
                clock_val[0] += 60
                st.record_sent("u1", f"第{i}条主动消息")
            self.assertEqual(len(st.recent_sent_for("u1", limit=10)), 5)
            self.assertTrue(st.save())

            raw = json.loads(state_path.read_text(encoding="utf-8"))
            self.assertIn("recent_sent", raw)
            self.assertEqual(len(raw["recent_sent"]["u1"]), 5)

            st2 = ProactiveState(state_file=state_path, clock=lambda: clock_val[0])
            st2.load()
            got = st2.recent_sent_for("u1", limit=4)
            self.assertEqual(len(got), 4)
            self.assertEqual(got[-1]["text"], "第6条主动消息")

            st2.drop_session("u1")
            self.assertEqual(st2.recent_sent_for("u1"), [])


class TestMainProactiveAntiRepeatIntegration(unittest.TestCase):
    """main.py 集成：防重复拦截、记录与 web_proactive_view 脱敏导出。"""

    def test_duplicate_proactive_helper_and_web_view_mask_pii(self):
        from main import HumanizerPlugin

        h = HumanizerPlugin.__new__(HumanizerPlugin)
        h._proactive_state = ProactiveState(clock=lambda: 1700000000.0)
        h._next_trigger_ts = {"u1": 1700003600.0}
        h._proactive_unanswered = {"u1": 1}
        h._last_user_ts = {"u1": 1700000000.0}
        h._state_dirty = False
        h._p = lambda k, d=None: d
        h._p_int = lambda k, d=0: int(d)
        h._p_f = lambda k, d=0.0: float(d)

        h._record_proactive_sent("u1", "刚下课准备去食堂吃饭，联系13800138000等你")
        self.assertTrue(h._state_dirty)

        dup, prev = h._is_proactive_duplicate(
            "u1", "刚下课准备去食堂吃饭，联系13800138000等你呀"
        )
        self.assertTrue(dup)
        self.assertIn("刚下课", prev)

        fresh, _ = h._is_proactive_duplicate("u1", "晚上要不要一起打两把双排")
        self.assertFalse(fresh)

        view = h.web_proactive_view()
        self.assertIn("u1", view["recent_sent"])
        exported_text = view["recent_sent"]["u1"][-1]["text"]
        self.assertNotIn("13800138000", exported_text)


if __name__ == "__main__":
    unittest.main()
