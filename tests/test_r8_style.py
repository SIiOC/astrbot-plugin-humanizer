# -*- coding: utf-8 -*-
"""R8-D 风格语料域修复批的契约测试（v4.3.9）。

覆盖四类改动，每条都对应一个实测缺陷：

1. ``style_core.inject.demote_head_ellipsis``：档案示范里的行首省略号
   在渲染层下移（档案是用户数据，不在盘上改；但提示词不能同时示范
   「……开头」又要求「省略号放句中」）。
2. ``style_core.fingerprint``：``select_exemplars`` 去 set 化（旧实现
   跨进程哈希种子不同 → 每次重启换一组语气锚点）；``emoji_ratio``
   接进渲染（此前算而不用）。
3. ``style_core.corpus.sample_merged``：提炼采样只取用户侧行（旧实现
   抽到近一半助手台词，等于让模型学另一个人怎么说话）。
4. ``style_core.retrieve``：精确去重 + MMR 多样性重排（旧链路把
   top_m_final 直接截到 k，没有任何重排空间）。
5. ``humanizer_core.humaneness_rules``：新增「省略号开头」QC 观测规则
   （旧规则库只盯作文腔，live qc_hits 恒为 0）。

真实档案形态用 ``_REAL_PROFILE_SHAPE`` 复刻（去掉 name/description 之外
的一切都属于「行首示范」的 5 个字段条目）。若本机存在 live 档案，可用
环境变量 ``R8D_LIVE_STYLE`` 指过去跑端到端渲染断言。
"""

import os
import sys
import unittest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)

from style_core import inject
from style_core.corpus import sample_merged
from style_core.fingerprint import (
    _ellipsis_position,
    compute_fingerprint,
    fingerprint_prompt,
    select_exemplars,
)
from style_core.retrieve import (
    FETCH_MULTIPLIER,
    _resolve_fetch_count,
    content_similarity,
    dedupe_rows,
    diversify_rows,
    retrieve_section,
)

# 典型风格档案形态：包含 5 个「行首省略号示范」条目用于回归验证。
_REAL_PROFILE_SHAPE = {
    "name": "示例风格",
    "description": "口语化、带犹豫感的碎语，语气词多于正常人一点。",
    "persona": "像熟悉的朋友，软糯迟疑、容易紧张但会认真回应。",
    "catchphrases": ["嘿嘿嘿，是呢", "不好意思", "是吧", "我明白了"],
    "sentence_patterns": [
        "用「……」表现停顿或迟疑，一条消息最多一次，多数消息不带；也用破折号和重复标点。",
        "句尾常带语气词：呢、啊、吧、嘛、哦、啦、诶、唔、嗯。",
        "短句、碎片句多，常自我打断、补充或改口，如「不对，是……」",
        "频繁使用确认/疑问句：「……吗？」「……吧？」「……对吧？」",
        "紧张时重复字词或结巴：「不、不是」「请、请」「不行不行不行」。",
    ],
    "emotion_expressions": [
        "开心/认同时用「嘿嘿嘿，是呢」「好的！」「嗯，非常好吃哦」。",
        "惊讶/疑问时用「诶，真的吗！？」「诶?」「……？」。",
        "紧张/害羞/害怕时用「不行不行不行，不行的！」「太丢人了……！」「好可怕……！」或结巴重复。",
        "低落/疲惫时用「哈啊……」「……呜……啊……呜呜……」和「郁闷了一整天呢……」。",
    ],
    "interaction_scripts": [
        "对在意的人：紧张结巴、反复确认，如「不、不是、那、那个样子的……」「……你并不是那样看我的，对吧」",
        "被拜托/施压时：先退缩道歉，再勉强接受或要求准备时间，如「我明白了，我干！」",
    ],
    "examples": [
        "[嘿嘿嘿，是呢]",
        "「我自认为也明白问题所在……但就是做不好呢」",
        "[唔......是这样啊，总之我明白了。是这样对吧。我记住了]",
        "[请、请给我一点，做好心理准备的时间……]",
    ],
}


class TestDemoteHeadEllipsis(unittest.TestCase):
    """渲染层清洗：行首省略号下移，纯符号引用保留。"""

    def test_head_ellipsis_dropped_from_demo(self):
        self.assertEqual(inject.demote_head_ellipsis("「……吗？」"), "「吗？」")
        self.assertEqual(inject.demote_head_ellipsis("「……你并不是那样看我的，对吧」"),
                         "「你并不是那样看我的，对吧」")

    def test_head_ellipsis_keeps_following_ellipsis(self):
        # 只剥开头的，中间/结尾的照留
        self.assertEqual(inject.demote_head_ellipsis("「……呜……啊……呜呜……」"),
                         "「呜……啊……呜呜……」")

    def test_pure_ellipsis_reference_kept(self):
        """「……」描述的是停顿符号本身，不是位置示范——必须原样保留。"""
        text = "用「……」表现停顿或迟疑，一条消息最多一次。"
        self.assertEqual(inject.demote_head_ellipsis(text), text)

    def test_punctuation_only_demo_dropped(self):
        """只剩标点的示范没有信息量，整条丢弃而不是留成「？」。"""
        out = inject.demote_head_ellipsis("惊讶/疑问时用「诶，真的吗！？」「诶?」「……？」。")
        self.assertNotIn("「……？」", out)
        self.assertIn("「诶?」", out)

    def test_ascii_ellipsis_token_supported(self):
        self.assertEqual(inject.demote_head_ellipsis("[...好吧]"), "[好吧]")

    def test_bare_leading_ellipsis_demoted(self):
        self.assertEqual(inject.demote_head_ellipsis("……无奈地笑了一下"), "无奈地笑了一下")

    def test_clean_text_untouched(self):
        for text in ("多用短句", "「不、不是、那、那个样子的……」", "「是吧是吧」"):
            self.assertEqual(inject.demote_head_ellipsis(text), text)

    def test_non_str_and_empty_safe(self):
        self.assertEqual(inject.demote_head_ellipsis(""), "")
        self.assertIsNone(inject.demote_head_ellipsis(None))


class TestStyleSectionEllipsisPolicy(unittest.TestCase):
    """build_style_section：档案示范不再教「……开头」，自检行给出位置约束。"""

    def setUp(self):
        self.section = inject.build_style_section(_REAL_PROFILE_SHAPE)

    def test_no_head_ellipsis_demo_rendered(self):
        """渲染结果里不得再出现「……」紧跟在引号后的行首示范。"""
        for bad in ("「……吗？」", "「……吧？」", "「……对吧？」", "「……？」",
                    "「……呜……", "「……你并不是"):
            self.assertNotIn(bad, self.section, f"行首省略号示范未清洗: {bad}")

    def test_demoted_content_still_present(self):
        """下移不是删除：示范的实义内容必须仍在。"""
        for good in ("「吗？」", "「吧？」", "「对吧？」", "「呜……啊……呜呜……」",
                     "「你并不是那样看我的，对吧」"):
            self.assertIn(good, self.section, f"清洗把内容弄丢了: {good}")

    def test_pure_symbol_reference_kept(self):
        self.assertIn("用「……」表现停顿或迟疑", self.section)

    def test_self_check_has_position_constraint(self):
        self.assertIn("省略号只在句中", self.section)
        self.assertIn("别用它开头", self.section)

    def test_head_ellipsis_count_dropped(self):
        """整段里「行首省略号」出现次数应从 7 降到 0（纯符号引用除外）。"""
        raw = [
            "频繁使用确认/疑问句：「……吗？」「……吧？」「……对吧？」",
            "惊讶/疑问时用「诶?」「……？」。",
            "低落/疲惫时用「哈啊……」「……呜……啊……呜呜……」",
            "对在意的人：如「……你并不是那样看我的，对吧」",
        ]
        before = sum(_head_demo_count(t) for t in raw)
        cleaned = [inject.demote_head_ellipsis(t) for t in raw]
        after = sum(_head_demo_count(t) for t in cleaned)
        self.assertEqual(before, 6)
        self.assertEqual(after, 0)


def _head_demo_count(text: str) -> int:
    """统计文本里「引号内以省略号开头」的示范数量（测试辅助）。"""
    import re

    cnt = 0
    for m in re.finditer(r"[「『]([^「」『』]{0,300})[」』]|\[([^\[\]]{0,300})\]", text):
        inner = m.group(1) if m.group(1) is not None else (m.group(2) or "")
        if inner.startswith("……") or inner.startswith("..."):
            cnt += 1
    return cnt


class TestDescriptionRendering(unittest.TestCase):
    """v4.3.9：description 不再对提示词零贡献（人设为空时兜底）。"""

    def test_description_fallback_when_persona_missing(self):
        sec = inject.build_style_section(
            {"name": "风", "description": "像朋友间随意吐槽", "catchphrases": ["嗯"]}
        )
        self.assertIn("像朋友间随意吐槽", sec)

    def test_description_not_duplicated_when_persona_present(self):
        sec = inject.build_style_section(
            {"name": "风", "persona": "软糯迟疑", "description": "像朋友间随意吐槽"}
        )
        self.assertIn("软糯迟疑", sec)
        self.assertNotIn("像朋友间随意吐槽", sec, "persona 已覆盖整体感觉，不重复注入")

    def test_description_alone_does_not_inject(self):
        """只有 description（无 persona/口癖/...）时仍算空档案，不注入。"""
        self.assertEqual(inject.build_style_section({"name": "空风"}), "")


class TestExemplarDeterminism(unittest.TestCase):
    """select_exemplars 必须与 set/哈希种子无关（旧实现每次重启换一组锚点）。"""

    def _corpus(self):
        # 构造大量「同长度」样本：这正是旧实现靠 set 迭代序决胜的场景
        texts = [
            "今天好累啊……",
            "今天好烦啊……",
            "今天好饿啊……",
            "今天好困啊……",
            "其实我昨天也没怎么睡好，下午还要开会。",
            "其实我前天也没怎么睡好，早上还要早起。",
            "嗯",
            "嗯嗯",
        ]
        return texts + ["普通第%d句" % i for i in range(10)]

    def test_same_input_same_output(self):
        texts = self._corpus()
        fp = compute_fingerprint(texts)
        self.assertEqual(select_exemplars(texts, fp), select_exemplars(texts, fp))

    def test_input_order_does_not_matter(self):
        """排序键含样本本身 → 输入顺序/哈希顺序变化都不影响结果。"""
        texts = self._corpus()
        fp = compute_fingerprint(texts)
        base = select_exemplars(texts, fp)
        shuffled = list(reversed(texts))
        self.assertEqual(select_exemplars(shuffled, fp), base)

    def test_no_head_ellipsis_exemplar(self):
        texts = ["……好累啊", "……嗯嗯", "今天好累啊……"] * 3 + ["普通一句话"] * 5
        fp = compute_fingerprint(texts)
        for item in select_exemplars(texts, fp):
            self.assertNotEqual(_ellipsis_position(item), "head", item)


class TestEmojiRatioRendered(unittest.TestCase):
    """emoji_ratio 此前只算不渲染（死字段），现接入提示词。"""

    def test_prompt_contains_emoji_stat(self):
        fp = compute_fingerprint(["嗯嗯"] * 20 + ["今天好累啊……😂"])
        self.assertIn("emoji_ratio", fp)
        self.assertIn("表情符号", fingerprint_prompt(fp))


class TestSampleMergedUserSide(unittest.TestCase):
    """提炼采样不得把助手台词当用户语料。"""

    def _pool(self, n_pairs):
        rows = []
        for i in range(n_pairs):
            rows.append({"role": "user", "content": f"u{i}"})
            rows.append({"role": "assistant", "content": f"a{i}"})
        return rows

    def test_assistant_rows_filtered_out(self):
        user = self._pool(120)  # 120 user + 120 assistant
        picked = sample_merged([], user, 100, seed=42)
        self.assertEqual(len(picked), 100, "过滤后仍应采满 100 行（用户侧样本足够）")
        self.assertTrue(
            all(r["role"] == "user" for r in picked),
            "提炼样本里仍有助手台词",
        )

    def test_filtered_pool_smaller_than_request(self):
        """用户侧不够 n_lines 时返回全部用户侧行，不拿助手行凑数。"""
        user = self._pool(30)  # 30 user + 30 assistant
        picked = sample_merged([], user, 100, seed=42)
        self.assertEqual(len(picked), 30)
        self.assertTrue(all(r["role"] == "user" for r in picked))

    def test_roless_rows_treated_as_user(self):
        user = [{"content": f"c{i}"} for i in range(40)]
        picked = sample_merged([], user, 20, seed=42)
        self.assertEqual(len(picked), 20)

    def test_base_fills_with_user_side_rows(self):
        base = self._pool(50)
        user = [{"role": "user", "content": f"u{i}"} for i in range(6)]
        picked = sample_merged(base, user, 20, seed=42)
        self.assertEqual(len(picked), 20)
        self.assertTrue(all(r["role"] == "user" for r in picked))

    def test_all_assistant_pool_kept_as_fallback(self):
        """极端情况（池子只有助手行）不得返回空——宁可保留也别空转。"""
        pool = [{"role": "assistant", "content": f"a{i}"} for i in range(20)]
        self.assertEqual(len(sample_merged([], pool, 10, seed=1)), 10)


class TestRetrieveDiversity(unittest.TestCase):
    """检索结果：精确去重 + MMR 多样性重排。"""

    def test_dedupe_rows_exact(self):
        rows = [{"content": "甲"}, {"content": "乙"}, {"content": "甲"}]
        self.assertEqual(dedupe_rows(rows), [{"content": "甲"}, {"content": "乙"}])

    def test_similarity_same_template_high(self):
        a = "……那就这样吧，他说是明天下午三点。"
        b = "……那就这样吧，他说是后天下午四点。"
        self.assertGreater(content_similarity(a, b), 0.5)
        self.assertLess(content_similarity("在吃饭", "刚下班回家"), 0.3)

    def test_diversify_prefers_dissimilar(self):
        rows = [
            {"content": "那就这样吧，他说是明天下午三点。"},
            {"content": "那就这样吧，他说是后天下午四点。"},  # 与第 1 条同模板
            {"content": "刚下班，路上有点堵。"},
            {"content": "今天天气不错，适合出门。"},
        ]
        picked = diversify_rows(rows, 2, alpha=0.7)
        self.assertEqual(len(picked), 2)
        self.assertEqual(picked[0]["content"], rows[0]["content"], "第一条仍取最相关的")
        self.assertNotEqual(picked[1]["content"], rows[1]["content"],
                            "第二条第应该换掉高度雷同的候选")

    def test_alpha_one_keeps_rank_order(self):
        rows = [{"content": f"第{i}句"} for i in range(5)]
        self.assertEqual([r["content"] for r in diversify_rows(rows, 3, alpha=1.0)],
                         ["第0句", "第1句", "第2句"])

    def test_k_larger_than_pool_returns_all(self):
        rows = [{"content": "甲"}, {"content": "乙"}]
        self.assertEqual(len(diversify_rows(rows, 5)), 2)
        self.assertEqual(diversify_rows([], 3), [])

    def test_resolve_fetch_count(self):
        self.assertEqual(_resolve_fetch_count(24, 4, False), 4)
        self.assertEqual(_resolve_fetch_count(24, 4, True), 4 * FETCH_MULTIPLIER)
        self.assertEqual(_resolve_fetch_count(5, 4, True), 5)
        self.assertEqual(_resolve_fetch_count(0, 4, True), 4)
        self.assertEqual(_resolve_fetch_count("bad", 4, True), 4)


class _FakeKb:
    def __init__(self, result):
        self.result = result
        self.calls = []

    async def retrieve(self, query, *, kb_names, top_k_fusion, top_m_final):
        self.calls.append({"top_k_fusion": top_k_fusion, "top_m_final": top_m_final})
        return self.result


class TestRetrieveSectionDiversify(unittest.TestCase):
    """retrieve_section 的 diversify 开关：默认行为必须与旧契约一致。"""

    def _run(self, coro):
        import asyncio

        return asyncio.run(coro)

    def test_default_fetch_equals_top_k(self):
        kb = _FakeKb({"results": [{"content": "甲"}, {"content": "乙"}]})
        out = self._run(retrieve_section(
            kb, kb_name="k", query="q", candidates=24, top_k=3, timeout=5.0
        ))
        self.assertEqual(kb.calls[0]["top_m_final"], 3)
        self.assertEqual(out.count("- "), 2)

    def test_diversify_fetch_widened(self):
        kb = _FakeKb({"results": [{"content": f"第{i}句内容都不一样{i}"} for i in range(12)]})
        self._run(retrieve_section(
            kb, kb_name="k", query="q", candidates=24, top_k=4, timeout=5.0,
            diversify=True,
        ))
        self.assertEqual(kb.calls[0]["top_m_final"], 12)

    def test_diversify_renders_top_k(self):
        rows = [{"content": f"第{i}句内容都不一样{i}"} for i in range(12)]
        kb = _FakeKb({"results": rows})
        out = self._run(retrieve_section(
            kb, kb_name="k", query="q", candidates=24, top_k=4, timeout=5.0,
            diversify=True,
        ))
        self.assertEqual(out.count("\n- "), 4)

    def test_duplicate_rows_rendered_once(self):
        kb = _FakeKb({"results": [{"content": "同一句"}, {"content": "同一句"}]})
        out = self._run(retrieve_section(
            kb, kb_name="k", query="q", candidates=5, top_k=3, timeout=5.0
        ))
        self.assertEqual(out.count("同一句"), 1)


class TestHeadEllipsisQcRule(unittest.TestCase):
    """新增 QC 观测规则：命中句首省略号，不误伤句中/句尾。"""

    def setUp(self):
        from humanizer_core import humaneness_rules as HR

        self.HR = HR
        self.rule = next(
            r for r in HR.BUILTIN_RULES if r["id"] == "builtin-qc-head-ellipsis"
        )

    def test_rule_registered_enabled_and_observable(self):
        self.assertEqual(self.rule["type"], "qc")
        self.assertTrue(self.rule["enabled"])
        self.assertEqual(self.rule["severity"], "S1")
        self.assertTrue(self.rule["qc_pattern"].startswith("re:"))

    def test_hits_head_ellipsis(self):
        # 纯「……」也算命中：整条回复就是一个行首省略号
        for text in ("……谁怕了。", "「……好吧」", "...然后呢", "   ……嗯", "……"):
            self.assertTrue(
                self.HR.qc_violations(text, [self.rule]), f"应命中: {text!r}"
            )

    def test_does_not_hit_mid_or_tail(self):
        for text in ("其实……我也没睡好。", "今天好累啊……", "在的", "嗯，好吧……"):
            self.assertFalse(
                self.HR.qc_violations(text, [self.rule]), f"不该命中: {text!r}"
            )

    def test_new_rule_does_not_break_other_qc(self):
        """新增规则的 id 不与既有内置规则冲突（toggle/delete 按 id 匹配）。"""
        ids = [r["id"] for r in self.HR.BUILTIN_RULES]
        self.assertEqual(len(ids), len(set(ids)))
        self.assertEqual(self.HR.migrate_builtins([])[1], len(self.HR.BUILTIN_RULES))


class TestLiveProfileRender(unittest.TestCase):
    """端到端：真实 live 档案渲染（需 R8D_LIVE_STYLE 指定路径，否则跳过）。"""

    def test_live_profile_has_no_head_ellipsis_demo(self):
        path = os.environ.get("R8D_LIVE_STYLE", "")
        if not path or not os.path.isfile(path):
            self.skipTest("未提供 R8D_LIVE_STYLE")
        from style_core.profiles import load_profile_file

        profile = load_profile_file(path)
        self.assertIsNotNone(profile, "live 档案校验失败")
        section = inject.build_style_section(profile)
        for bad in ("「……吗？」", "「……吧？」", "「……对吧？」", "「……？」",
                    "「……呜……", "「……你并不是"):
            self.assertNotIn(bad, section)
        self.assertIn("省略号只在句中", section)


class TestDemoteWrapperCoverage(unittest.TestCase):
    """v4.3.9（R8 审查补齐）：包裹符覆盖。

    首版 `_DEMO_QUOTE_RE` 只匹配 `「』『』[]`，实测 `［……好累啊］`（全角方括号）
    原样漏网。真实语料里全角方括号是常见包裹符之一（统计省略号位置时用的就是
    `[]［］「」『』()（）` 六种），档案换源/导入别人档案时会踩到。
    """

    def test_all_wrapper_types_demoted(self):
        cases = [
            ("[……好累啊]", "[好累啊]"),
            ("「……好累啊」", "「好累啊」"),
            ("『……好累啊』", "『好累啊』"),
            ("［……好累啊］", "［好累啊］"),
            ("（……好累啊）", "（好累啊）"),
            ("[......好累啊]", "[好累啊]"),
        ]
        for src, expect in cases:
            with self.subTest(src=src):
                self.assertEqual(inject.demote_head_ellipsis(src), expect)

    def test_symbol_only_still_kept_in_all_wrappers(self):
        """纯「……」是在描述符号本身，任何包裹形式都不该被删成空。"""
        for src in ("「……」", "［……］", "[……]", "（……）"):
            with self.subTest(src=src):
                self.assertEqual(inject.demote_head_ellipsis(src), src)

    def test_mid_ellipsis_kept_in_fullwidth_wrapper(self):
        src = "［唔……是这样啊］"
        self.assertEqual(inject.demote_head_ellipsis(src), src)


if __name__ == "__main__":
    unittest.main()

