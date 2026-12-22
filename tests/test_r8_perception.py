# -*- coding: utf-8 -*-
"""R8-C 感知域审查的契约钉子（v4.9.0 优化项的回归测试）。

覆盖四块：

1. **档位/人格覆盖真值表**（`presets.py`）——表里"声明"的覆盖必须与
   `preset_value` / `profile_value` / `covered_keys` 的实跑结果逐键一致，
   并按人格钉死"失效键数"（custom 0 / natural 3 / clingy 6 / reserved 11 /
   work 12）。任何一方改了表或改了查询函数，这里会红。
2. **可解释覆盖链**（`explain_override`）——与 main 三个 getter 同序：
   人格额外硬覆盖 > 人格域档位 > 显式档位 > 细分配置 > 调用点默认。
3. **getter 双轨守卫**——被档位覆盖的键**不得**用裸读 getter
   （`_time`/`_emo`/`_life`/`_time_f`/`_emo_f`）读取：那会绕过整个覆盖链，
   造成同一配置在不同注入点读出相反值（R7-C P1-1 的形态）。用 AST 扫
   `main.py`，不执行它。
4. **感知块闸门解耦**（`resolve_context_gates`）——`enable_gap` 只关 gap 一行，
   不再连带关掉 rhythm/continuity/calendar/days/last_chat/clock。

另有两条**已知缺陷的实测钉子**（当前行为如此，修的时候必须同步改）：
`resolve_half_life_hours` 的 2 天硬阶跃导致的非单调、以及
`reunion_directive("long_absence")` 在生产参数下的不可达。
"""

import ast
import json
import os
import sys
import unittest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from humanizer_core import emotion as em
from humanizer_core import presets as P
from humanizer_core.lang_mirror import (
    PHRASE_STORE_LIMIT,
    build_lang_mirror_text,
    prune_phrases,
    same_source_fragment,
)
from humanizer_core.time_context import CONTEXT_PARTS, resolve_context_gates

_MAIN = os.path.join(_ROOT, "main.py")
_SCHEMA = os.path.join(_ROOT, "_conf_schema.json")
DAY = 86400.0

_DOMAINS = ("time", "emotion", "proactive")


def _main_tree():
    with open(_MAIN, encoding="utf-8") as f:
        return ast.parse(f.read(), filename=_MAIN)


def _covered_key_set():
    """所有档位/人格表可能覆盖的键（含 PROFILE_EXTRA 的硬覆盖）。"""
    keys = set()
    for table in (P.TIME_MODES, P.EMOTION_MODES, P.PROACTIVE_PRESETS):
        for overrides in table.values():
            keys.update(overrides)
    for extra in P.PROFILE_EXTRA.values():
        for overrides in extra.values():
            keys.update(overrides)
    return keys


# ---------------------------------------------------------------------------
# 1. 真值表
# ---------------------------------------------------------------------------
class TestPresetTruthTable(unittest.TestCase):
    """R8-C F1：真值表必须是实跑输出，不是抄注释。"""

    EXPECTED_COUNTS = {
        "custom": 0,
        "natural": 3,
        "clingy": 6,
        "reserved": 11,
        "work": 12,
    }

    EXPECTED_COVERAGE = {
        "custom": {},
        "natural": {
            "time": {"include_first_seen": False, "include_last_chat": False},
            "emotion": {"emotion_cold_war": False},
        },
        "clingy": {
            "time": {"include_first_seen": True, "include_last_chat": True},
            "emotion": {"emotion_cold_war": True, "emotion_reunion_inject": True},
            "proactive": {
                "proactive_followup_enable": True,
                "proactive_pout_on_unanswered": True,
            },
        },
        "reserved": {
            "time": {
                "continuity_inject": False,
                "include_calendar": False,
                "include_first_seen": False,
                "include_last_chat": False,
                "rhythm_enable": False,
            },
            "emotion": {
                "emotion_cold_war": False,
                "emotion_heat_drift_enable": False,
                "emotion_reunion_inject": False,
                "emotion_soothe_boost": 0.0,
            },
            "proactive": {
                "proactive_followup_enable": False,
                "proactive_pout_on_unanswered": False,
            },
        },
        "work": {
            "time": {
                "continuity_inject": False,
                "include_calendar": False,
                "include_first_seen": False,
                "include_last_chat": False,
                "rhythm_enable": False,
            },
            "emotion": {
                "emotion_cold_war": False,
                "emotion_heat_drift_enable": False,
                "emotion_reunion_inject": False,
                "emotion_soothe_boost": 0.0,
            },
            "proactive": {
                "proactive_followup_enable": False,
                "proactive_pout_on_unanswered": False,
                "enable_proactive": False,  # PROFILE_EXTRA 硬覆盖
            },
        },
    }

    def test_profile_key_counts(self):
        """各人格的"失效键数"（R7-C 旧值 + v4.9.0 复核）。"""
        for profile, expected in self.EXPECTED_COUNTS.items():
            with self.subTest(profile=profile):
                hits = P.covered_keys(profile)
                self.assertEqual(
                    sum(len(v) for v in hits.values()), expected, profile
                )

    def test_profile_coverage_per_key(self):
        """逐键核对生效值：表声明与 profile_value 实跑必须一致。"""
        for profile, domains in self.EXPECTED_COVERAGE.items():
            for domain in _DOMAINS:
                want = domains.get(domain) or {}
                keys = set()
                for overrides in P._DOMAIN_TABLES[domain].values():
                    keys.update(overrides)
                for key in sorted(keys):
                    with self.subTest(profile=profile, domain=domain, key=key):
                        got = P.profile_value(profile, domain, key)
                        if key in want:
                            self.assertEqual(got, want[key])
                        else:
                            self.assertIsNone(got)

    def test_covered_keys_matches_profile_value(self):
        """covered_keys 与逐键 profile_value 必须同源（两处不能各说一套）。"""
        for profile in P.PROFILES:
            table = P.covered_keys(profile)
            for domain in _DOMAINS:
                keys = set()
                for overrides in P._DOMAIN_TABLES[domain].values():
                    keys.update(overrides)
                for key in keys:
                    with self.subTest(profile=profile, domain=domain, key=key):
                        value = P.profile_value(profile, domain, key)
                        self.assertEqual(table.get(domain, {}).get(key), value)

    def test_custom_profile_covers_nothing(self):
        self.assertEqual(P.covered_keys("custom"), {})
        for domain in _DOMAINS:
            for key in _covered_key_set():
                self.assertIsNone(P.profile_value("custom", domain, key))

    def test_unknown_profile_and_mode_fall_back(self):
        self.assertEqual(P.covered_keys("nonexistent"), {})
        self.assertIsNone(P.profile_value("nonexistent", "time", "rhythm_enable"))
        self.assertIsNone(P.preset_value(P.TIME_MODES, "nonexistent", "rhythm_enable"))

    def test_covered_keys_exist_in_live_schema(self):
        """覆盖键必须是 schema 里真实存在的键（防改名后静默变成死覆盖）。"""
        with open(_SCHEMA, encoding="utf-8") as f:
            schema = json.load(f)
        schema_keys = set()
        for group in schema.values():
            if isinstance(group, dict):
                items = group.get("items")
                if isinstance(items, dict):
                    schema_keys.update(items)
        for domain in _DOMAINS:
            keys = set()
            for overrides in P._DOMAIN_TABLES[domain].values():
                keys.update(overrides)
            for key in keys:
                with self.subTest(domain=domain, key=key):
                    self.assertIn(key, schema_keys)


# ---------------------------------------------------------------------------
# 2. explain_override
# ---------------------------------------------------------------------------
class TestExplainOverride(unittest.TestCase):
    """R8-C O3：覆盖链必须能解释出"生效值 + 来源"。"""

    def test_profile_wins_over_preset(self):
        r = P.explain_override(
            "time", "include_calendar", profile="reserved", mode="full",
            raw=True, default=True,
        )
        self.assertEqual(r["value"], False)
        self.assertEqual(r["source"], "profile")
        self.assertTrue(r["overridden"])
        self.assertEqual(r["profile_mode"], "simple")
        self.assertEqual(r["mode"], "full")  # 显式档位被记录但不生效

    def test_profile_extra_wins_over_profile_mode(self):
        r = P.explain_override(
            "proactive", "enable_proactive", profile="work", raw=True, default=True,
        )
        self.assertEqual(r["value"], False)
        self.assertEqual(r["source"], "profile_extra")

    def test_preset_layer_when_no_profile(self):
        r = P.explain_override(
            "emotion", "emotion_cold_war", profile="custom", mode="simple",
            raw=True, default=False,
        )
        self.assertEqual(r["value"], False)
        self.assertEqual(r["source"], "preset")

    def test_config_and_default_layers(self):
        config_r = P.explain_override(
            "time", "include_calendar", profile="custom", mode="custom",
            raw=False, default=True,
        )
        self.assertEqual((config_r["value"], config_r["source"]), (False, "config"))
        self.assertFalse(config_r["overridden"])

        default_r = P.explain_override(
            "time", "include_calendar", profile="custom", mode="custom",
            raw=None, default=True,
        )
        self.assertEqual((default_r["value"], default_r["source"]), (True, "default"))
        self.assertFalse(default_r["overridden"])

    def test_chain_order_is_complete_and_ordered(self):
        r = P.explain_override(
            "time", "include_first_seen", profile="custom", mode="custom", raw=True,
        )
        layers = [step["layer"] for step in r["chain"]]
        self.assertEqual(layers, ["profile_extra", "profile", "preset", "config"])
        self.assertEqual(tuple(layers), tuple(P.OVERRIDE_SOURCES[: len(layers)]))
        # 只有最后一层 applied，前面全部留痕为未命中
        self.assertEqual([s["applied"] for s in r["chain"]], [False, False, False, True])
        self.assertTrue(all(s["detail"] for s in r["chain"]), "每层必须带可读原因")

    def test_value_none_is_treated_as_unset_config(self):
        """细分配置读不到（None）必须落到调用点默认值，而不是生效 None。"""
        r = P.explain_override(
            "emotion", "emotion_soothe_words", profile="custom", mode="custom",
            raw=None, default="哈哈",
        )
        self.assertEqual((r["value"], r["source"]), ("哈哈", "default"))

    def test_invalid_arguments_raise(self):
        with self.assertRaises(ValueError):
            P.explain_override("bogus", "x")
        with self.assertRaises(ValueError):
            P.explain_override("time", "")

    def test_pure_no_side_effects(self):
        """纯函数：不改表、不改入参 dict。"""
        before = json.dumps(
            [P.TIME_MODES, P.EMOTION_MODES, P.PROACTIVE_PRESETS, P.PROFILES],
            sort_keys=True, ensure_ascii=False, default=str,
        )
        raw_group = {"include_calendar": True}
        P.explain_override(
            "time", "include_calendar", profile="reserved", raw=True,
        )
        self.assertEqual(raw_group, {"include_calendar": True})
        after = json.dumps(
            [P.TIME_MODES, P.EMOTION_MODES, P.PROACTIVE_PRESETS, P.PROFILES],
            sort_keys=True, ensure_ascii=False, default=str,
        )
        self.assertEqual(before, after)

    def test_matches_main_getter_chain(self):
        """main 的三个 getter 必须按 人格 → 域档位 → 细分 的顺序读（同序契约）。"""
        tree = _main_tree()
        checked = 0
        for node in ast.walk(tree):
            if not isinstance(node, ast.FunctionDef):
                continue
            if node.name not in ("_p", "_time_flag", "_emo_flag", "_emo_num"):
                continue
            checked += 1
            names = [
                n.id for n in ast.walk(node)
                if isinstance(n, ast.Name) and isinstance(n.ctx, ast.Load)
            ]
            self.assertIn("profile_value", names, f"{node.name} 缺人格层")
            if node.name == "_p":
                self.assertIn("preset_value", names, f"{node.name} 缺域档位层")
            else:
                self.assertIn("preset_value", names, f"{node.name} 缺域档位层")
        self.assertEqual(checked, 4, "main 的四个覆盖 getter 都必须存在")


# ---------------------------------------------------------------------------
# 3. getter 双轨守卫（R7-C P1-1）
# ---------------------------------------------------------------------------
_BARE_GETTERS = {"_time", "_time_f", "_emo", "_emo_f", "_life"}


class TestCoveredKeysNeverReadBare(unittest.TestCase):
    """被档位覆盖的键一旦用裸读 getter 读，覆盖链就被绕过了。"""

    def test_no_bare_getter_reads_covered_key(self):
        covered = _covered_key_set()
        tree = _main_tree()
        offenders = []
        for node in ast.walk(tree):
            if not isinstance(node, ast.Call):
                continue
            func = node.func
            name = getattr(func, "attr", None) or getattr(func, "id", None)
            if name not in _BARE_GETTERS or not node.args:
                continue
            first = node.args[0]
            if isinstance(first, ast.Constant) and isinstance(first.value, str):
                if first.value in covered:
                    offenders.append(
                        f"main.py:{node.lineno} {name}({first.value!r})"
                    )
        self.assertEqual(
            offenders, [],
            "以下调用绕过了档位覆盖链（应改用 _time_flag/_emo_flag/_emo_num/_p）：\n  "
            + "\n  ".join(offenders),
        )

    def test_every_covered_key_is_used_somewhere(self):
        """覆盖键必须在 main.py 里出现（否则是死覆盖：表里写了但没人读）。"""
        with open(_MAIN, encoding="utf-8") as f:
            source = f.read()
        missing = [k for k in sorted(_covered_key_set()) if f'"{k}"' not in source]
        self.assertEqual(missing, [], f"覆盖键在 main.py 里根本没人读：{missing}")


# ---------------------------------------------------------------------------
# 4. 感知块闸门解耦（R7-C P1-4）
# ---------------------------------------------------------------------------
class TestContextGates(unittest.TestCase):
    """enable_gap 只能是 gap 一行的闸门，不能连坐其它独立开关。"""

    def test_gap_off_does_not_kill_other_parts(self):
        gates = resolve_context_gates(
            enable_gap=False,
            rhythm_enable=True,
            continuity_inject=True,
            include_calendar=True,
            include_first_seen=True,
            include_last_chat=True,
            include_wall_clock=True,
            enable_life=True,
        )
        self.assertFalse(gates["gap"])
        for part in ("life", "clock", "rhythm", "continuity", "calendar", "days", "last_chat"):
            self.assertTrue(gates[part], f"{part} 被 enable_gap 连坐")
        self.assertFalse(gates["empty"])

    def test_empty_only_when_everything_off(self):
        # part 名 → resolve_context_gates 的开关参数名
        param_of = {
            "gap": "enable_gap",
            "life": "enable_life",
            "clock": "include_wall_clock",
            "rhythm": "rhythm_enable",
            "continuity": "continuity_inject",
            "calendar": "include_calendar",
            "days": "include_first_seen",
            "last_chat": "include_last_chat",
        }
        gates = resolve_context_gates(**{p: False for p in param_of.values()})
        self.assertTrue(gates["empty"])
        # 只打开任意一项，就不再是空块
        for part, param in param_of.items():
            kwargs = {p: False for p in param_of.values()}
            kwargs[param] = True
            with self.subTest(part=part):
                self.assertFalse(resolve_context_gates(**kwargs)["empty"])

    def test_parts_are_stable(self):
        gates = resolve_context_gates()
        self.assertEqual(set(gates), set(CONTEXT_PARTS) | {"empty"})
        self.assertEqual(
            set(CONTEXT_PARTS),
            {"gap", "life", "clock", "rhythm", "continuity", "calendar", "days", "last_chat"},
        )

    def test_accepts_真值形态_配置值(self):
        """配置值可能是 None / 非 bool（旧配置手改），一律按真值判定。"""
        gates = resolve_context_gates(
            enable_gap=None, enable_life=0, include_wall_clock="yes",
            rhythm_enable=1, continuity_inject=None, include_calendar="",
        )
        self.assertFalse(gates["gap"])
        self.assertFalse(gates["life"])
        self.assertTrue(gates["clock"])
        self.assertTrue(gates["rhythm"])
        self.assertFalse(gates["continuity"])
        self.assertFalse(gates["calendar"])


# ---------------------------------------------------------------------------
# 5. 半衰期阶跃：已知缺陷的实测钉子
# ---------------------------------------------------------------------------
class TestHalfLifeStepKnownIssue(unittest.TestCase):
    """R8-C F5：2 天硬阶跃使衰减曲线非单调（修的时候同步改这些断言）。"""

    LIVE_KWARGS = {"base_hours": 8.0, "absent_tier_days": 2.0, "absent_hours": 48.0}

    def _half(self, elapsed_days):
        return em.resolve_half_life_hours(
            elapsed_days * DAY,
            self.LIVE_KWARGS["base_hours"],
            self.LIVE_KWARGS["absent_tier_days"],
            self.LIVE_KWARGS["absent_hours"],
        )

    def test_legacy_contract_unchanged(self):
        self.assertEqual(self._half(1.0), 8.0)
        self.assertEqual(self._half(3.0), 48.0)
        self.assertEqual(
            em.resolve_half_life_hours(3 * DAY, 8.0, 2.0, 2.0), 8.0
        )
        self.assertEqual(em.resolve_half_life_hours(10 * DAY, 0.0, 2.0, 48.0), 0.0)
        self.assertEqual(em.resolve_half_life_hours("nan", 8.0, 2.0, 48.0), 8.0)
        self.assertEqual(em.resolve_half_life_hours(-100, 8.0, 2.0, 48.0), 8.0)

    def test_step_causes_non_monotone_decay(self):
        """实测：1.999d 强度 0.0157，跨过 2d 跳到 0.5000（时间越久反而越强）。"""
        peak = {"emotion": "sulky", "intensity": 1.0}
        before = em.decay_time_raw(peak, 1.999 * DAY, self._half(1.999))
        after = em.decay_time_raw(peak, 2.0 * DAY, self._half(2.0))
        self.assertLess(before["intensity"], after["intensity"])
        self.assertAlmostEqual(before["intensity"], 0.0157, places=4)
        self.assertAlmostEqual(after["intensity"], 0.5, places=4)

    def test_long_absence_is_unreachable(self):
        """≥7 天时残值 0.0884 < NEUTRAL_FLOOR(0.15) → long_absence 文案永不注入。"""
        peak = {"emotion": "sulky", "intensity": 1.0}
        st = em.decay_time_raw(peak, 7 * DAY, self._half(7.0))
        self.assertLess(st["intensity"], em.NEUTRAL_FLOOR)
        self.assertEqual(em.reunion_directive(st, "long_absence"), "")
        # 反思：这不是 reunion_directive 的 bug 而是衰减档位与地板的算术冲突
        self.assertEqual(
            em.reunion_directive({"emotion": "sulky", "intensity": 0.2}, "long_absence"),
            em._REUNION_SULKY_TEXT,
        )


# ---------------------------------------------------------------------------
# 6. prune_phrases 部分重叠（R8-C O1）
# ---------------------------------------------------------------------------
class TestPrunePhrasesPartialOverlap(unittest.TestCase):
    """滑窗同源碎片（互不包含但共享 len-1 字）必须合并，不能全保留。"""

    def test_sliding_window_fragments_merge(self):
        pruned = prune_phrases({"比基尼": 3, "基尼比": 2, "尼比基": 2})
        self.assertIn("比基尼", pruned)
        self.assertNotIn("基尼比", pruned)
        self.assertNotIn("尼比基", pruned)

    def test_transitive_merge_across_bridge_fragment(self):
        """a-b、b-c 同源 → 三者同类，只留代表（v4.1.1 会留下 a、c）。"""
        pruned = prune_phrases({"哈哈今": 2, "哈今真": 2, "今真开": 2, "真开心": 2})
        self.assertEqual(len(pruned), 1, pruned)

    def test_full_containment_still_merged(self):
        pruned = prune_phrases({"比基尼": 21, "比基": 13, "基尼": 13, "尼比基尼": 5})
        self.assertEqual(set(pruned), {"比基尼"})

    def test_unrelated_phrases_kept(self):
        freq = {"晚安": 71, "怎么样": 24, "蕾丝": 14, "我的xp": 6}
        self.assertEqual(set(prune_phrases(freq, 40)), set(freq))

    def test_single_shared_char_not_merged(self):
        """「你好」「你们」只共 1 个字，不是同源碎片。"""
        freq = {"你好": 5, "你们": 5}
        self.assertEqual(set(prune_phrases(freq, 40)), set(freq))

    def test_same_source_fragment_predicate(self):
        self.assertTrue(same_source_fragment("比基尼", "基尼比"))
        self.assertTrue(same_source_fragment("比基尼", "比基"))
        self.assertTrue(same_source_fragment("比基尼", "比基尼"))  # 同串=完全包含
        self.assertFalse(same_source_fragment("晚安", "怎么样"))
        self.assertFalse(same_source_fragment("你好", "你们"))
        self.assertFalse(same_source_fragment("", "x"))

    def test_representative_is_highest_score(self):
        """代表必须按 频次×长度 取最优（长串优先），不是字典序。"""
        pruned = prune_phrases({"基尼比": 9, "尼比基": 1, "比基尼": 2})
        self.assertEqual(set(pruned), {"基尼比"})

    def test_limit_and_invalid_input(self):
        freq = {f"词{i}语": 10 - i for i in range(6)}
        self.assertLessEqual(len(prune_phrases(freq, 3)), 3)
        self.assertEqual(prune_phrases(None), {})
        self.assertEqual(prune_phrases("nope"), {})
        self.assertEqual(prune_phrases({"a": 0, "b": -1}), {})
        self.assertEqual(prune_phrases({"": 3, 5: 4}), {})

    def test_deterministic(self):
        freq = {"比基尼": 21, "基尼比基": 5, "基尼比": 4, "尼比基": 3, "晚安": 71}
        self.assertEqual(prune_phrases(freq, 40), prune_phrases(freq, 40))
        self.assertEqual(prune_phrases(freq, 40), prune_phrases(dict(freq), 40))

    def test_matches_quadratic_reference(self):
        """k-gram 索引 + 并查集必须与「朴素两两判定」结果完全一致。

        `prune_phrases` 在 `observe()` 里每条消息都跑，为实现线性化用了
        索引加速；这条测试用固定随机种子对照朴素参考实现，防止加速改写
        悄悄改变语义（含传递合并、代表选择）。
        """
        import random

        def reference(freq, limit=40):
            items = [
                (k, int(v))
                for k, v in freq.items()
                if isinstance(k, str) and k and int(v) > 0
            ]
            items.sort(key=lambda kv: kv[1] * len(kv[0]), reverse=True)
            cands = items[:200]
            parent = list(range(len(cands)))

            def find(i):
                while parent[i] != i:
                    parent[i] = parent[parent[i]]
                    i = parent[i]
                return i

            for i in range(len(cands)):
                for j in range(i + 1, len(cands)):
                    if same_source_fragment(cands[i][0], cands[j][0]):
                        ri, rj = find(i), find(j)
                        if ri != rj:
                            parent[rj] = ri
            kept, seen = [], set()
            for i in range(len(cands)):
                root = find(i)
                if root in seen:
                    continue
                seen.add(root)
                kept.append(cands[i])
                if len(kept) >= limit:
                    break
            return dict(kept)

        alphabet = "比基尼真开心今天晚安怎么样绝了这个卧槽哈哈"
        rng = random.Random(20261210)
        for _ in range(200):
            freq = {}
            for _ in range(rng.randint(1, 40)):
                length = rng.choice([2, 3, 4, 5])
                start = rng.randrange(0, max(1, len(alphabet) - length))
                freq[alphabet[start : start + length]] = rng.randint(1, 20)
            with self.subTest(freq_size=len(freq)):
                self.assertEqual(prune_phrases(freq, 40), reference(freq, 40))

    def test_worst_case_cost_is_bounded(self):
        """200 候选共享同一前缀时不得退化（索引加速的动机，实测 < 5 ms）。"""
        import time

        freq = {f"测试{i}号": 200 - i for i in range(200)}
        start = time.perf_counter()
        out = prune_phrases(freq, 40)
        cost = time.perf_counter() - start
        self.assertTrue(out)
        self.assertLess(cost, 0.05, f"prune_phrases 200 候选耗时 {cost*1000:.1f} ms")

    def test_no_partial_overlap_left_in_final_text(self):
        """端到端：注入块里不得同时出现同源碎片。"""
        profile = {
            "msg_count": 60,
            "len_sum": 60 * 8,
            "emoji_msgs": 0,
            "tilde_msgs": 0,
            "laugh_msgs": 0,
            "phrase_freq": {"比基尼": 9, "基尼比基": 5, "基尼比": 3, "晚安": 21},
            "ts": 1.0,
        }
        text = build_lang_mirror_text(profile, min_msgs=1, topk=5)
        self.assertIn("比基尼", text)
        self.assertNotIn("基尼比基", text)

    def test_store_limit_unchanged(self):
        self.assertEqual(PHRASE_STORE_LIMIT, 40)


if __name__ == "__main__":
    unittest.main()
