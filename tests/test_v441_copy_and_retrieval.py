# -*- coding: utf-8 -*-
"""v4.4.1 回归测试：例句检索防复读冷却、短句上下文补全、记录页一键纠错与文案净化。"""

from __future__ import annotations

import asyncio
import json
import unittest
from pathlib import Path
from types import SimpleNamespace

from humanizer_core.retrieval_plan import (
    augment_short_query,
    is_trivial_filler_query,
)
from style_core.retrieve import diversify_rows, retrieve_section

_ROOT = Path(__file__).resolve().parent.parent


class _FakeKb:
    def __init__(self, rows: list[dict]):
        self._rows = rows
        self.calls: list[dict] = []

    async def retrieve(self, query, *, kb_names, top_k_fusion, top_m_final):
        self.calls.append(
            {
                "query": query,
                "kb_names": list(kb_names),
                "top_k_fusion": top_k_fusion,
                "top_m_final": top_m_final,
            }
        )
        return {"results": list(self._rows[:top_m_final])}


class TestRetrievalPlanEnhancements(unittest.TestCase):
    def test_trivial_fillers_skipped(self):
        for msg in ("", "   ", "嗯", "嗯嗯嗯", "好的！", "好吧~", "哈哈哈哈哈哈哈", "ok", "OK!", "收到", "666"):
            with self.subTest(msg=msg):
                self.assertTrue(is_trivial_filler_query(msg))

    def test_meaningful_short_queries_preserved(self):
        for msg in ("烧烤吧", "去吗", "吃了吗", "烦死了", "晚安呀", "明天见", "今天好冷啊"):
            with self.subTest(msg=msg):
                self.assertFalse(is_trivial_filler_query(msg))

    def test_augment_short_query_uses_prev_ai_first(self):
        out = augment_short_query("烧烤吧", prev_user="晚上吃啥", prev_ai="想吃火锅还是烧烤呀")
        self.assertEqual(out, "想吃火锅还是烧烤呀 烧烤吧")

    def test_augment_short_query_falls_back_to_prev_user(self):
        out = augment_short_query("烧烤吧", prev_user="晚上想出去吃点好的", prev_ai="")
        self.assertEqual(out, "晚上想出去吃点好的 烧烤吧")

    def test_augment_short_query_leaves_long_query_untouched(self):
        q = "今天下午去图书馆自习差点睡着了"
        self.assertEqual(augment_short_query(q, prev_ai="干嘛呢"), q)

    def test_augment_short_query_truncates_long_context(self):
        long_ai = "甲" * 100
        out = augment_short_query("行啊", prev_ai=long_ai, max_context_chars=20)
        self.assertEqual(out, ("甲" * 20) + " 行啊")


class TestCrossTurnCooldown(unittest.TestCase):
    def test_recent_exact_examples_demoted_for_fresh_ones(self):
        rows = [
            {"content": "昨晚熬夜打游戏太困了"},
            {"content": "今天天气真好想出去逛逛"},
            {"content": "中午吃了个超级辣的拌面"},
            {"content": "刚洗完澡准备躺平刷手机"},
            {"content": "周末约朋友去看场电影吧"},
        ]
        # 第一轮未冷却：取前 2 条
        turn1 = diversify_rows(rows, 2, alpha=0.7)
        t1_texts = [r["content"] for r in turn1]
        self.assertEqual(t1_texts[0], rows[0]["content"])

        # 第二轮把第一轮注入过的例句放进冷却，优先轮换到新鲜例句
        turn2 = diversify_rows(rows, 2, alpha=0.7, recent_contents=t1_texts)
        t2_texts = [r["content"] for r in turn2]
        for text in t1_texts:
            self.assertNotIn(text, t2_texts)

    def test_small_pool_gracefully_falls_back_instead_of_empty(self):
        rows = [{"content": "唯一一句示例"}]
        picked = diversify_rows(rows, 3, recent_contents=["唯一一句示例"])
        self.assertEqual(len(picked), 1)
        self.assertEqual(picked[0]["content"], "唯一一句示例")

    def test_retrieve_section_records_selected_and_rotates(self):
        rows = [
            {"content": "刚下课饿死了想去吃米粉"},
            {"content": "今天风好大吹得我头疼"},
            {"content": "晚上不想写作业只想躺着"},
            {"content": "刚才路过校门口看到一只橘猫"},
            {"content": "这周考试终于全考完了"},
            {"content": "喝了杯冰美式还是困得不行"},
        ]
        kb = _FakeKb(rows)
        sel1: list[str] = []
        sec1 = asyncio.run(
            retrieve_section(
                kb,
                kb_name="kb",
                query="好困啊",
                candidates=6,
                top_k=2,
                timeout=5.0,
                diversify=True,
                selected_out=sel1,
            )
        )
        self.assertEqual(len(sel1), 2)
        for item in sel1:
            self.assertIn(item, sec1)

        sel2: list[str] = []
        asyncio.run(
            retrieve_section(
                kb,
                kb_name="kb",
                query="好困啊",
                candidates=6,
                top_k=2,
                timeout=5.0,
                diversify=True,
                recent_contents=sel1,
                selected_out=sel2,
            )
        )
        self.assertEqual(len(sel2), 2)
        self.assertTrue(set(sel1).isdisjoint(set(sel2)))


class TestMainRetrievalMemoryAndWiring(unittest.TestCase):
    def test_recent_examples_store_bounded(self):
        import main as main_mod

        plugin = main_mod.HumanizerPlugin.__new__(main_mod.HumanizerPlugin)
        for i in range(20):
            plugin._remember_examples("u1", [f"例句{i}"])
        rec = plugin._recent_examples_for("u1")
        self.assertEqual(len(rec), 12)
        self.assertEqual(rec[-1], "例句19")

        # 全局会话上限 200
        for s in range(210):
            plugin._remember_examples(f"sess_{s}", ["句"])
        self.assertLessEqual(len(plugin._recent_injected_examples), 200)

    def test_retrieve_examples_skips_trivial_filler_before_kb(self):
        import main as main_mod

        plugin = main_mod.HumanizerPlugin.__new__(main_mod.HumanizerPlugin)
        kb_called = []

        async def _fake_ensure(*_a, **_kw):
            kb_called.append(True)
            return object()

        plugin._ensure_kb = _fake_ensure
        plugin._kb_name = lambda name: f"kb_{name}"
        ev = SimpleNamespace(
            message_str="嗯嗯嗯！",
            unified_msg_origin="qq:Friend:1",
            get_platform_name=lambda: "aiocqhttp",
        )
        out = asyncio.run(plugin._retrieve_examples(ev, {"name": "默认风格"}))
        self.assertEqual(out, "")
        self.assertEqual(kb_called, [], "纯应答短词不应触发知识库检索")


class TestCopyAndRecordsContracts(unittest.TestCase):
    def test_schema_cleans_stale_jargon_and_version_tags(self):
        raw = (_ROOT / "_conf_schema.json").read_text(encoding="utf-8")
        for stale in ("情绪惯性引擎", "注入当前时间+距上次交流", "（v3.", "（v4.0.1", "会话硬死线"):
            self.assertNotIn(stale, raw, f"_conf_schema.json 不应残留过时文案: {stale}")
        # 合法 JSON
        data = json.loads(raw)
        self.assertIn("proactive", data)

    def test_records_view_has_filter_and_one_click_correct(self):
        src = (_ROOT / "webui/src/views/RecordsView.vue").read_text(encoding="utf-8")
        for token in (
            "apiPost('styles/correct'",
            "纠错这句",
            "一键纠错",
            "roleFilter",
            "filteredMessages",
        ):
            self.assertIn(token, src)

    def test_rules_and_proactive_views_have_plain_guides(self):
        rules = (_ROOT / "webui/src/views/RulesView.vue").read_text(encoding="utf-8")
        self.assertIn("S1 核心必注", rules)
        self.assertIn("不会改写消息", rules)
        proactive = (_ROOT / "webui/src/views/ProactiveView.vue").read_text(encoding="utf-8")
        self.assertIn("当前主动策略一览", proactive)
        self.assertIn("policy-grid", proactive)


if __name__ == "__main__":
    unittest.main()
