# -*- coding: utf-8 -*-
"""R8-A 注入链路契约（v4.3.8）。

钉住四件事：
1. **落点分区与执行顺序**：system 3 项（growth/discipline/style）、extra_tail
   5 项（time/growth_state/emotion/lang/examples）、择机 1 项（rules）；
   运行时顺序 = priority 升序（priority 是唯一真源，不是只给测试看的注释）。
2. **声明表结构不变量**：名字/优先级唯一、落点合法、handler 约定、记录键与
   指标键同源、depends_on 只能指向更早的注入器（否则静默失效）。
3. **每项字符预算**：预算表覆盖全部注入器、未超限原样、超限按行边界截断。
4. **检索参数上界**：`lang_mirror_topk` 与 schema 提示（1~5）一致；
   `retrieve_top_k`（1-5）/`rerank_candidates`（上限 30）与夹逼常量一致。

实测依据（R8-A F1/F3/F6，2026-12-10，live 配置 + live 数据副本）：
- system 落点实测追加 2389 字 = discipline 360 + style 2027 + 2 个分隔换行；
- tail 5 项实测 time 269 / emotion 33 / rules 741 / lang 111 / examples 162；
- `inject_last` 与 `inject_turn_chars` 逐轮一致（3518 == sum(last)），
  统计口径不含 system 追加时插入的 "\n"（每项 1 个）。
"""

import json
import unittest
from dataclasses import replace
from pathlib import Path

from humanizer_core.inject_pipeline import (
    INJECTOR_BY_NAME,
    INJECTOR_NAMES,
    INJECTORS,
    MAX_CHARS_BY_NAME,
    PLACEMENTS,
    InjectorSpec,
    clamp_inject_text,
    injector_specs,
    order_injectors,
    placement_groups,
    validate_injectors,
)
from humanizer_core.metrics import INJECT_KEYS, MetricsSink
from humanizer_core.observability import EVENT_LABELS, STATS_KEYS
from humanizer_core.retrieval_plan import clamp_phrase_topk, clamp_top_k, resolve_candidates

_ROOT = Path(__file__).resolve().parent.parent


def _spec(name, priority, **over):
    base = dict(
        name=name,
        label=name,
        priority=priority,
        record_key=name,
        handler=f"_produce_{name}_text",
        placement="extra_tail",
        depends_on=(),
    )
    base.update(over)
    return InjectorSpec(**base)


class TestPlacementAndOrder(unittest.TestCase):
    """F1：9 个注入器的真实落点与执行顺序。"""

    def test_placement_partition_matches_declaration(self):
        groups = placement_groups()
        self.assertEqual(
            groups["system"], ("growth", "discipline", "style"),
            "system 落点必须是 3 项且按执行顺序",
        )
        self.assertEqual(
            groups["extra_tail"],
            ("time", "growth_state", "emotion", "lang", "examples"),
            "extra_tail 落点必须是 5 项且按执行顺序",
        )
        self.assertEqual(
            groups["extra_tail_or_system"], ("rules",),
            "择机落点必须是 1 项（规则）",
        )
        self.assertEqual(set(PLACEMENTS), set(groups))

    def test_partition_covers_registry_exactly(self):
        groups = placement_groups()
        merged = [name for names in groups.values() for name in names]
        self.assertEqual(sorted(merged), sorted(INJECTOR_NAMES))
        self.assertEqual(len(merged), len(set(merged)), "每项只能属于一个落点")

    def test_execution_order_is_priority_order(self):
        priorities = [spec.priority for spec in INJECTORS]
        self.assertEqual(priorities, sorted(priorities), "运行时顺序必须按 priority 升序")
        self.assertEqual(INJECTOR_NAMES, tuple(spec.name for spec in order_injectors(INJECTORS)))
        self.assertEqual(
            INJECTOR_NAMES,
            ("growth", "time", "growth_state", "discipline", "emotion",
             "rules", "lang", "style", "examples"),
        )

    def test_priority_is_the_single_source_of_order(self):
        """乱序声明 + 改 priority 都必须改运行时顺序（v4.3.8 前不会）。"""
        shuffled = (_spec("b", 30), _spec("a", 10), _spec("c", 20))
        self.assertEqual([s.name for s in order_injectors(shuffled)], ["a", "c", "b"])

        promoted = [replace(spec, priority=-5) for spec in INJECTORS if spec.name == "examples"]
        mutated = order_injectors(promoted + [s for s in INJECTORS if s.name != "examples"])
        self.assertEqual(mutated[0].name, "examples", "priority 必须真的决定执行顺序")

    def test_priority_ties_break_by_name(self):
        tied = (_spec("zeta", 10), _spec("alpha", 10))
        self.assertEqual([s.name for s in order_injectors(tied)], ["alpha", "zeta"])

    def test_specs_are_plain_dicts_for_console(self):
        for item in injector_specs():
            for key in ("name", "label", "priority", "placement", "depends_on"):
                self.assertIn(key, item)
            self.assertEqual(item["depends_on"], list(item["depends_on"]))


class TestDependencies(unittest.TestCase):
    """depends_on 只能指向更早执行的注入器，否则永远不满足。"""

    def test_declared_dependencies(self):
        self.assertEqual(INJECTOR_BY_NAME["examples"].depends_on, ("style",))
        self.assertEqual(INJECTOR_BY_NAME["growth_state"].depends_on, ("growth",))

    def test_dependencies_run_earlier(self):
        position = {name: index for index, name in enumerate(INJECTOR_NAMES)}
        for spec in INJECTORS:
            for dep in spec.depends_on:
                self.assertIn(dep, position)
                self.assertLess(position[dep], position[spec.name])

    def test_registry_validates_clean(self):
        self.assertEqual(validate_injectors(), [])
        self.assertEqual(validate_injectors(metric_keys=INJECT_KEYS), [])

    def test_record_keys_match_names_and_metric_keys(self):
        for spec in INJECTORS:
            self.assertEqual(spec.record_key, spec.name, "记录键必须与注入器名同源")
            self.assertIn(spec.record_key, INJECT_KEYS)


class TestValidatorCatchesDishonestTables(unittest.TestCase):
    """声明表被改坏时必须报出可定位的问题码，而不是静默按错顺序执行。"""

    def test_forward_dependency(self):
        table = (_spec("style", 60, depends_on=("examples",)), _spec("examples", 70))
        self.assertIn("depends_on_forward:style:examples", validate_injectors(table))

    def test_unknown_dependency(self):
        table = (_spec("examples", 70, depends_on=("nope",)),)
        self.assertIn("depends_on_unknown:examples:nope", validate_injectors(table))

    def test_duplicate_name_and_priority(self):
        table = (_spec("a", 10), _spec("a", 20), _spec("b", 20))
        problems = validate_injectors(table)
        self.assertIn("duplicate_name:a", problems)
        self.assertIn("duplicate_priority:b:20", problems)

    def test_unknown_placement_and_handler(self):
        table = (
            _spec("a", 10, placement="system_prompt", handler="produce_a"),
        )
        problems = validate_injectors(table)
        self.assertIn("unknown_placement:a:system_prompt", problems)
        self.assertIn("handler_not_produce:a:produce_a", problems)

    def test_unsorted_table_is_reported(self):
        table = (_spec("b", 20), _spec("a", 10))
        self.assertIn(
            "order_not_sorted_by_priority",
            validate_injectors(table),
            "priority 是顺序真源，传入表必须已是排序结果",
        )

    def test_unknown_metric_key(self):
        table = (_spec("a", 10, record_key="not_a_metric"),)
        self.assertIn(
            "metric_key_unknown:a:not_a_metric",
            validate_injectors(table, metric_keys=INJECT_KEYS),
        )


class TestCharBudget(unittest.TestCase):
    """F3：每项注入的字符预算（style 段是唯一无自身上限的一项）。"""

    def test_budget_table_covers_every_injector(self):
        self.assertEqual(set(MAX_CHARS_BY_NAME), set(INJECTOR_NAMES))
        for name, budget in MAX_CHARS_BY_NAME.items():
            self.assertGreater(int(budget), 0, f"{name} 预算必须为正")

    def test_under_budget_returns_unchanged(self):
        text = "【时间上下文】很短的一段"
        self.assertEqual(clamp_inject_text("time", text), text)

    def test_empty_text_stays_empty(self):
        self.assertEqual(clamp_inject_text("style", ""), "")
        self.assertEqual(clamp_inject_text("style", None), None)

    def test_over_budget_is_truncated_with_mark(self):
        text = "很" * (MAX_CHARS_BY_NAME["style"] + 500)
        out = clamp_inject_text("style", text)
        self.assertLessEqual(len(out), MAX_CHARS_BY_NAME["style"])
        self.assertTrue(out.endswith("…"))
        self.assertTrue(text.startswith(out[:-1].rstrip()))

    def test_truncation_prefers_line_boundary(self):
        line = "这是二三十个字的一整行内容"
        text = "\n".join(line for _ in range(400))  # 远超 style 预算
        out = clamp_inject_text("style", text)
        body = out[:-1].rstrip()
        self.assertTrue(body.endswith(line), "截断不得把一整行切成两半")
        self.assertLessEqual(len(out), MAX_CHARS_BY_NAME["style"])

    def test_unknown_injector_has_no_budget(self):
        text = "x" * 10_000
        self.assertEqual(clamp_inject_text("mystery", text), text)

    def test_budget_can_be_overridden(self):
        text = "abcdefghij"
        self.assertEqual(clamp_inject_text("time", text, budgets={"time": 4}), "abc…")
        self.assertEqual(clamp_inject_text("time", text, budgets={"time": 0}), text)

    def test_accepts_spec_object(self):
        text = "y" * (MAX_CHARS_BY_NAME["rules"] + 10)
        self.assertLessEqual(
            len(clamp_inject_text(INJECTOR_BY_NAME["rules"], text)),
            MAX_CHARS_BY_NAME["rules"],
        )

    def test_live_scale_texts_are_not_truncated(self):
        """live 实测各段长度必须落在预算内（否则预算会把正常轮切掉）。"""
        measured = {
            "time": 269, "emotion": 33, "rules": 745, "lang": 111,
            "style": 2027, "examples": 162, "discipline": 360,
        }
        for name, size in measured.items():
            self.assertGreaterEqual(
                MAX_CHARS_BY_NAME[name], size, f"{name} 预算小于 live 实测长度"
            )


class TestRegistrySkipSemantics(unittest.TestCase):
    """main 的循环语义：空产出不记入 injected → depends_on 后续项跳过。"""

    def test_examples_skipped_when_style_empty(self):
        produced = {"style": "", "examples": "示例段"}
        injected = {}
        for spec in INJECTORS:
            if any(dep not in injected for dep in spec.depends_on):
                continue
            text = produced.get(spec.name, "")
            if not text:
                continue
            injected[spec.name] = len(text)
        self.assertNotIn("style", injected)
        self.assertNotIn("examples", injected, "风格未产出时检索示例必须跳过")

    def test_examples_included_when_style_present(self):
        produced = {"style": "风格段", "examples": "示例段"}
        injected = {}
        for spec in INJECTORS:
            if any(dep not in injected for dep in spec.depends_on):
                continue
            text = produced.get(spec.name, "")
            if not text:
                continue
            injected[spec.name] = len(text)
        self.assertIn("examples", injected)


class TestStatKeysConsistency(unittest.TestCase):
    """F6：指标键 / inject_last 键 / 注入字符口径同源。"""

    def test_inject_keys_cover_all_injectors(self):
        for name in INJECTOR_NAMES:
            self.assertIn(name, INJECT_KEYS)
        self.assertIn("turns", INJECT_KEYS)

    def test_record_inject_matches_written_lengths(self):
        sink = MetricsSink(STATS_KEYS, EVENT_LABELS, INJECT_KEYS)
        sink.start_turn()
        texts = {"time": "时间" * 10, "style": "风格" * 40, "rules": "规则" * 5}
        for name, text in texts.items():
            sink.record_inject(INJECTOR_BY_NAME[name].record_key, text)
        self.assertEqual(sink.inject_turn_chars, sum(len(v) for v in texts.values()))
        for name, text in texts.items():
            self.assertEqual(sink.inject_stats[name], len(text))

    def test_start_turn_settles_previous_round(self):
        sink = MetricsSink(STATS_KEYS, EVENT_LABELS, INJECT_KEYS)
        sink.start_turn()
        sink.record_inject("time", "abc")
        sink.start_turn()
        self.assertEqual(list(sink.inject_recent), [3], "上一轮字符数在下一轮开头结算")
        self.assertEqual(sink.inject_turn_chars, 0)


class TestRetrievalPlanBounds(unittest.TestCase):
    """F3/P2：检索参数的配置上限必须与代码夹逼一致。"""

    def test_phrase_topk_clamped_to_schema_range(self):
        self.assertEqual(clamp_phrase_topk(3), 3)
        self.assertEqual(clamp_phrase_topk(1), 1)
        self.assertEqual(clamp_phrase_topk(5), 5)
        self.assertEqual(clamp_phrase_topk(99), 5, "schema 提示上限 5，必须夹逼")
        self.assertEqual(clamp_phrase_topk(0), 3)
        self.assertEqual(clamp_phrase_topk(-4), 3)
        self.assertEqual(clamp_phrase_topk(None), 3)
        self.assertEqual(clamp_phrase_topk("x"), 3)
        self.assertEqual(clamp_phrase_topk("4"), 4)

    def test_top_k_and_candidates_still_bounded(self):
        self.assertEqual(clamp_top_k(99), 5)
        self.assertEqual(clamp_top_k(0), 1)
        self.assertEqual(clamp_top_k(None), 3)
        self.assertEqual(resolve_candidates(True, 5, 99), 30)
        self.assertEqual(resolve_candidates(False, 4, 24), 4)

    def test_schema_hints_match_code_caps(self):
        schema = json.loads((_ROOT / "_conf_schema.json").read_text(encoding="utf-8"))
        style = schema["style"]["items"]
        self.assertIn("1-5", style["retrieve_top_k"]["hint"])
        self.assertIn("1~5", style["lang_mirror_topk"]["hint"])
        self.assertIn("上限 30", style["rerank_candidates"]["hint"])
        # 行为断言：超界配置被夹到与提示一致的边界
        self.assertEqual(clamp_top_k(10), 5)
        self.assertEqual(clamp_phrase_topk(10), 5)
        self.assertEqual(resolve_candidates(True, 3, 300), 30)


if __name__ == "__main__":
    unittest.main()
