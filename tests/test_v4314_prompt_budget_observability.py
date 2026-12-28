# -*- coding: utf-8 -*-
"""提示词注入预算器、最近一轮注入预览与 QC 规则级命中聚合测试。"""

from __future__ import annotations

import asyncio
import unittest
from collections import deque
from types import SimpleNamespace

from humanizer_core.inject_pipeline import (
    INJECTORS,
    MAX_CHARS_BY_NAME,
    TOTAL_INJECT_BUDGET,
    apply_turn_budget,
    clamp_inject_text,
)
from humanizer_core.metrics import INJECT_KEYS, MetricsSink


class TestFenceSafeClampAndTurnBudget(unittest.TestCase):
    """单项围栏安全截断 + 跨项总预算优先级裁剪。"""

    def test_clamp_preserves_closing_fence_tag(self):
        lines = ["【人类对话风格】", "这是一段很长的风格说明。"]
        lines.extend(f"- 句式规则第 {i} 条：保持短句口语和自然语气" for i in range(40))
        lines.append("【/人类对话风格】")
        text = "\n".join(lines)

        out = clamp_inject_text("style", text, budgets={"style": 200})
        self.assertLessEqual(len(out), 200)
        self.assertTrue(out.startswith("【人类对话风格】"))
        self.assertTrue(out.endswith("…\n【/人类对话风格】"))

    def test_apply_turn_budget_passes_normal_turn_untouched(self):
        produced = {
            "time": "【时间】刚聊过",
            "discipline": "【发送纪律】只发一次\n【/发送纪律】",
            "emotion": "当前语气偏轻松",
            "style": "【人类对话风格】\n自然口语\n【/人类对话风格】",
            "examples": "【参考示例】\n- 刚下课\n【/参考示例】",
        }
        items = apply_turn_budget(produced, total_budget=TOTAL_INJECT_BUDGET)
        by_name = {i["name"]: i for i in items}
        self.assertEqual(set(by_name), set(produced))
        for name, raw in produced.items():
            self.assertEqual(by_name[name]["text"], raw)
            self.assertFalse(by_name[name]["truncated"])
            self.assertFalse(by_name[name]["dropped"])

    def test_apply_turn_budget_trims_low_priority_first(self):
        produced = {
            "discipline": "【发送纪律】\n" + "规" * 120 + "\n【/发送纪律】",
            "emotion": "情" * 40,
            "style": "【人类对话风格】\n" + "风" * 200 + "\n【/人类对话风格】",
            "lang": "语" * 100,
            "examples": "【参考示例】\n" + "\n".join(f"- 示例句子第{i}条内容" for i in range(30)) + "\n【/参考示例】",
        }
        # 总预算 520：优先保 discipline + emotion + style，先裁 examples / lang
        items = apply_turn_budget(produced, total_budget=520)
        by_name = {i["name"]: i for i in items}
        total = sum(i["chars"] for i in items)
        self.assertLessEqual(total, 520)
        self.assertFalse(by_name["discipline"]["truncated"])
        self.assertFalse(by_name["emotion"]["truncated"])
        self.assertFalse(by_name["style"]["truncated"])
        self.assertTrue(by_name["examples"]["truncated"])

    def test_apply_turn_budget_drops_tiny_remainder_cleanly(self):
        produced = {
            "discipline": "纪" * 200,
            "style": "风" * 200,
            "examples": "示" * 180,
        }
        # 总预算 430：style+discipline 已占 400，剩余 30 < 60，应直接跳过 examples
        items = apply_turn_budget(produced, total_budget=430, min_keep_chars=60)
        by_name = {i["name"]: i for i in items}
        self.assertEqual(by_name["examples"]["text"], "")
        self.assertEqual(by_name["examples"]["chars"], 0)
        self.assertTrue(by_name["examples"]["dropped"])
        self.assertEqual(sum(i["chars"] for i in items), 400)


class TestMetricsPreviewAndQcSummary(unittest.TestCase):
    """MetricsSink 注入预览快照（含 PII 掩码）与 QC 规则级命中聚合。"""

    def test_record_inject_preview_masks_pii_and_counts_trimmed(self):
        sink = MetricsSink(("qc_hits",), inject_keys=INJECT_KEYS)
        sink.record_inject_preview(
            [
                {
                    "name": "time",
                    "label": "时间上下文",
                    "placement": "extra_tail",
                    "raw_chars": 120,
                    "chars": 80,
                    "budget": 900,
                    "truncated": True,
                    "dropped": False,
                    "text": "联系 13800138000 聊聊",
                }
            ],
            ts=1700000000.0,
        )
        self.assertEqual(sink.inject_trimmed_turns, 1)
        self.assertEqual(sink.inject_last_ts, 1700000000.0)
        self.assertEqual(len(sink.inject_last_preview), 1)
        self.assertNotIn("13800138000", sink.inject_last_preview[0]["text"])

    def test_record_qc_hits_ranks_by_count_and_clears_on_reset(self):
        sink = MetricsSink(("qc_hits", "qc_rule_hits"), inject_keys=INJECT_KEYS)
        r1 = {"id": "r1", "name": "禁用客服腔", "severity": "S1"}
        r2 = {"id": "r2", "name": "避免分点列表", "severity": "S2"}
        sink.record_qc_hits([r1, r2], text="首先第一点，请问有什么可以帮您 13800138000", ts=100.0)
        sink.record_qc_hits([r2], text="1. 首先\n2. 其次", ts=200.0)

        summary = sink.qc_summary()
        self.assertEqual([x["id"] for x in summary["by_rule"]], ["r2", "r1"])
        self.assertEqual(summary["by_rule"][0]["hits"], 2)
        self.assertEqual(summary["by_rule"][1]["hits"], 1)
        self.assertEqual(len(summary["recent"]), 2)
        self.assertNotIn("13800138000", summary["recent"][1]["excerpt"])

        sink.reset_counters()
        self.assertEqual(sink.qc_summary(), {"by_rule": [], "recent": []})


class TestMainIntegrationBudgetAndQc(unittest.TestCase):
    """main.py 接入预算器、预览快照与 QC 规则级统计端到端验证。"""

    def _make_stub(self):
        from main import HumanizerPlugin, STATS_KEYS, EVENT_LABELS

        h = HumanizerPlugin.__new__(HumanizerPlugin)
        h.config = {}
        h._metrics = MetricsSink(STATS_KEYS, EVENT_LABELS, INJECT_KEYS)
        h._stats = h._metrics.counters
        h._events_ring = h._metrics.events
        h._cleanup_ring = h._metrics.cleanup
        h._inject_stats = h._metrics.inject_stats
        h._inject_recent = h._metrics.inject_recent
        h._prev_seen = {}
        h._emotions = {}
        h._next_trigger_ts = {}
        h._p_int = lambda k, d=0: int(d)
        h._time = lambda k, d=None: d
        h._retrieve_cache = SimpleNamespace(hits=0, misses=0, history=[])
        h._typing_presence = SimpleNamespace(start=lambda *a, **k: asyncio.sleep(0))
        h._humaneness_rules = [
            {
                "id": "qc_ai_tone",
                "name": "禁用客服套话",
                "type": "qc",
                "severity": "S1",
                "enabled": True,
                "content": "不要说客服套话",
                "qc_pattern": "随时为你服务,请问有什么可以帮您",
            }
        ]
        return h

    def test_on_llm_request_enforces_budget_and_populates_dashboard_preview(self):
        h = self._make_stub()
        h._t = lambda k, d=None: False if k == "presence_enable" else d
        h._inject_debug = lambda: False

        huge_style = "【人类对话风格】\n" + "\n".join(f"- 风格条目{i}：自然口语" for i in range(400)) + "\n【/人类对话风格】"

        async def _empty(event, req):
            return ""

        async def _style(event, req):
            return huge_style

        async def _emotion(event, req):
            return "当前语气偏开心"

        for spec in INJECTORS:
            if spec.name == "style":
                setattr(h, spec.handler, _style)
            elif spec.name == "emotion":
                setattr(h, spec.handler, _emotion)
            else:
                setattr(h, spec.handler, _empty)

        req = SimpleNamespace(system_prompt="", extra_user_content_parts=[])
        asyncio.run(h.on_llm_request(SimpleNamespace(), req))

        # style 被单项预算安全截断且保留闭合围栏
        self.assertLessEqual(h._inject_last["style"], MAX_CHARS_BY_NAME["style"])
        self.assertIn("【/人类对话风格】", req.system_prompt)
        self.assertEqual(h._inject_last["emotion"], len("当前语气偏开心"))

        dash = h.web_dashboard()
        self.assertEqual(dash["inject"]["budget"]["total_budget"], TOTAL_INJECT_BUDGET)
        self.assertEqual(dash["inject"]["budget"]["trimmed_turns"], 1)
        self.assertGreater(dash["inject"]["budget"]["last_system_chars"], 0)
        self.assertEqual(dash["inject"]["budget"]["last_tail_chars"], len("当前语气偏开心"))
        preview_by_name = {p["name"]: p for p in dash["inject"]["preview"]}
        self.assertTrue(preview_by_name["style"]["truncated"])
        self.assertTrue(preview_by_name["style"]["text"].endswith("【/人类对话风格】"))

    def test_qc_rules_pass_records_per_rule_summary(self):
        h = self._make_stub()
        h._rh = lambda k, d=None: True if k == "qc_enable" else d
        h._mark_stats_dirty = lambda: None

        asyncio.run(h._qc_rules_pass("好的，随时为你服务！"))
        self.assertEqual(h._stats["qc_hits"], 1)
        self.assertEqual(h._stats["qc_rule_hits"], 1)
        qc = h.web_qc_summary()
        self.assertEqual(len(qc["by_rule"]), 1)
        self.assertEqual(qc["by_rule"][0]["id"], "qc_ai_tone")
        self.assertEqual(qc["by_rule"][0]["hits"], 1)
        self.assertEqual(len(qc["recent"]), 1)


if __name__ == "__main__":
    unittest.main()
