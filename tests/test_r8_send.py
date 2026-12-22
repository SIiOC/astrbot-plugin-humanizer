# -*- coding: utf-8 -*-
"""R8-E 发送链：打字停顿计划 / 延迟生效性观测 / 复读拦截解释 / 防抖恢复。

钉住本轮（v4.3.9）在发送链域新增或修复的契约：

1. ``typing.typing_pause_plan``：把一条回复的总延迟切成「打字段 + 中途停顿」，
   **不增加总延迟**（首尾与总窗口严格对齐），窗口过短/文本为空返回空计划。
2. ``typing.explain_delay`` / ``summarize_delay_samples``：把「补足延迟 N 次 /
   补零 M 次」固化成原因码与聚合诊断，供控制台展示——live 日志实测 47 轮
   补零 0 轮生效，这段事实必须有可调用的观测口径。
3. ``dedupe.explain_match`` + ``MIN_SUBSET_COVERAGE``：子集方向（待发文本只是
   已发长文本的一小段）不再无条件判复读，避免「说了长话却没回应」。
4. ``DebounceEngine.pause_for_typing`` / ``resume_after_typing``：真正恢复
   被打断前的剩余等待（修复前恒回落 RESUME_MIN_WAIT=0.5s）。
"""

import asyncio
import os
import random
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from humanizer_core import send_pipeline as sp
from humanizer_core import typing as tm
from humanizer_core.debounce import DebounceEngine
from humanizer_core.dedupe import (
    MIN_NORM_LEN,
    MIN_SUBSET_COVERAGE,
    REASON_BELOW,
    REASON_CONTAINED,
    REASON_EMPTY,
    REASON_JOINED,
    REASON_NO_SENT,
    REASON_SCORE,
    REASON_TOO_SHORT,
    explain_match,
    match_sent_text,
    normalize,
)


# ---------------------------------------------------------------------------
# O1：打字中途停顿计划
# ---------------------------------------------------------------------------


class TestTypingPausePlan(unittest.TestCase):
    def test_empty_plan_when_window_too_short(self):
        # 窗口短于 PAUSE_MIN_TOTAL_DELAY：不排停顿，切碎后没有可读节奏
        self.assertEqual(tm.typing_pause_plan("这是一条回复", 3.0), [])
        self.assertEqual(tm.typing_pause_plan("这是一条回复", tm.PAUSE_MIN_TOTAL_DELAY - 0.01), [])

    def test_empty_plan_for_empty_text_or_bad_delay(self):
        self.assertEqual(tm.typing_pause_plan("", 30.0), [])
        self.assertEqual(tm.typing_pause_plan("   \n  ", 30.0), [])
        self.assertEqual(tm.typing_pause_plan("有字", None), [])
        self.assertEqual(tm.typing_pause_plan("有字", "abc"), [])
        self.assertEqual(tm.typing_pause_plan("有字", float("nan")), [])

    def test_total_delay_is_not_increased(self):
        """核心契约：停顿从原窗口里切出来，窗口收尾必须严格等于总延迟。"""
        for total in (6.0, 9.4, 12.0, 30.0, 64.7):
            plan = tm.typing_pause_plan("我们今天下午去看了场电影还挺好看的", total,
                                        rng=random.Random(11))
            if not plan:
                continue
            typing_total = total - sum(p["duration"] for p in plan)
            seg = typing_total / (len(plan) + 1)
            end = plan[-1]["at"] + plan[-1]["duration"] + seg
            self.assertAlmostEqual(end, total, places=9,
                                   msg=f"total={total} 计划收尾 {end} 不等于总延迟")
            # 所有打字段等长且为正
            self.assertGreater(seg, 0.0)

    def test_pauses_are_ordered_and_disjoint_with_margin(self):
        plan = tm.typing_pause_plan("很长的一段话" * 12, 30.0, rng=random.Random(7))
        self.assertTrue(plan)
        self.assertLessEqual(len(plan), tm.PAUSE_MAX_COUNT)
        prev_end = 0.0
        for item in plan:
            self.assertGreater(item["at"], prev_end)
            self.assertGreaterEqual(item["duration"], 0.0)
            # 两次停顿之间至少间隔 PAUSE_MIN_INTERVAL
            gap = item["at"] - prev_end
            self.assertGreaterEqual(gap, tm.PAUSE_MIN_INTERVAL - 1e-9)
            prev_end = item["at"] + item["duration"]
        # 每个停顿两侧都要有打字时间
        self.assertGreaterEqual(plan[0]["at"], tm.PAUSE_MIN_SEGMENT - 1e-9)

    def test_pause_duration_within_configured_range(self):
        plan = tm.typing_pause_plan("很长的一段话" * 12, 40.0, rng=random.Random(3))
        self.assertTrue(plan)
        lo, hi = tm.PAUSE_RANGE
        for item in plan:
            self.assertGreaterEqual(item["duration"], lo - 1e-9)
            self.assertLessEqual(item["duration"], hi + 1e-9)

    def test_longer_text_and_window_yield_more_pauses(self):
        short_plan = tm.typing_pause_plan("短", 7.0, rng=random.Random(5))
        long_plan = tm.typing_pause_plan("很长的一段话" * 12, 40.0, rng=random.Random(5))
        self.assertLessEqual(len(short_plan), len(long_plan))

    def test_deterministic_with_injected_rng(self):
        a = tm.typing_pause_plan("固定的文本内容在这里", 20.0, rng=random.Random(42))
        b = tm.typing_pause_plan("固定的文本内容在这里", 20.0, rng=random.Random(42))
        self.assertEqual(a, b)


# ---------------------------------------------------------------------------
# O2：延迟生效性观测（对应 live 日志「47 轮补零 / 0 轮生效」）
# ---------------------------------------------------------------------------


class TestExplainDelay(unittest.TestCase):
    def test_applied_when_elapsed_below_target(self):
        info = tm.explain_delay(4.5, 1.0)
        self.assertTrue(info["applied"])
        self.assertEqual(info["reason"], tm.DELAY_REASON_APPLIED)
        self.assertAlmostEqual(info["wait"], 3.5)

    def test_natural_covered_when_elapsed_exceeds_target(self):
        # live 实测中位：target 4.5s / elapsed 62.7s
        info = tm.explain_delay(4.5, 62.7)
        self.assertFalse(info["applied"])
        self.assertEqual(info["reason"], tm.DELAY_REASON_NATURAL_COVERED)
        self.assertEqual(info["wait"], 0.0)
        self.assertAlmostEqual(info["margin"], 58.2)
        self.assertGreater(info["ratio"], 1.0)

    def test_boundary_equal_is_zero_fill(self):
        # elapsed == target：settle_delay 返回 0，故归为补零
        info = tm.explain_delay(5.0, 5.0)
        self.assertFalse(info["applied"])
        self.assertEqual(info["reason"], tm.DELAY_REASON_NATURAL_COVERED)

    def test_no_target_and_invalid(self):
        self.assertEqual(tm.explain_delay(0.0, 3.0)["reason"], tm.DELAY_REASON_NO_TARGET)
        self.assertIsNone(tm.explain_delay(0.0, 3.0)["ratio"])
        # 只有 NaN / 负数算非法；None 按 0 处理（与 settle_delay 的取零防御一致）
        for bad in ((float("nan"), 1.0), (1.0, float("nan")), (-1.0, 1.0), (1.0, -2.0)):
            self.assertEqual(tm.explain_delay(*bad)["reason"], tm.DELAY_REASON_INVALID)
        # target 缺失 = 没有目标，不该等
        self.assertEqual(tm.explain_delay(None, 5.0)["reason"], tm.DELAY_REASON_NO_TARGET)
        # elapsed 缺失按 0 自然耗时处理 → 需要完整补足（NaN 防御同款语义）
        info = tm.explain_delay(5.0, None)
        self.assertEqual(info["reason"], tm.DELAY_REASON_APPLIED)
        self.assertAlmostEqual(info["wait"], 5.0)

    def test_explain_delay_agrees_with_settle_delay(self):
        """观测函数与实际结算函数必须同源，否则控制台会撒谎。"""
        for target, elapsed in ((4.5, 0.0), (4.5, 62.7), (15.0, 12.2), (0.0, 9.0)):
            self.assertAlmostEqual(
                tm.explain_delay(target, elapsed)["wait"],
                tm.settle_delay(target, elapsed),
                places=9,
            )


class TestSummarizeDelaySamples(unittest.TestCase):
    def test_always_natural_covered_diagnosis(self):
        """复刻 live 日志窗口：47 轮全部补零 → diagnosis 必须指认。

        样本取自 2026-12-09 16:40 ~ 2026-12-10 22:04 的真实日志行，
        全部满足 elapsed > target（47/47 补零）。
        """
        samples = [
            (3.8, 12.2), (4.3, 28.0), (3.1, 20.6), (15.0, 21.7), (15.0, 62.7),
            (5.3, 17.4), (4.5, 59.6), (8.1, 490.5), (13.2, 75.0), (5.7, 91.5),
        ]
        info = tm.summarize_delay_samples(samples)
        self.assertEqual(info["n"], 10)
        self.assertEqual(info["applied"], 0)
        self.assertEqual(info["zero"], 10)
        self.assertEqual(info["applied_ratio"], 0.0)
        self.assertEqual(info["diagnosis"], "always_natural_covered")
        self.assertEqual(info["dominant_reason"], tm.DELAY_REASON_NATURAL_COVERED)

    def test_partially_and_mostly_applied(self):
        partial = tm.summarize_delay_samples([(10.0, 1.0), (3.0, 90.0), (8.0, 1.0), (2.0, 50.0)])
        self.assertEqual(partial["diagnosis"], "partially_applied")
        self.assertEqual(partial["applied"], 2)
        mostly = tm.summarize_delay_samples([(10.0, 1.0)] * 9 + [(3.0, 90.0)])
        self.assertEqual(mostly["diagnosis"], "mostly_applied")
        self.assertAlmostEqual(mostly["applied_ratio"], 0.9)

    def test_accepts_dict_samples_and_skips_garbage(self):
        info = tm.summarize_delay_samples(
            [{"target": 5.0, "elapsed": 1.0}, {"target": "x"}, ("bad",), (2.0, 9.0)]
        )
        self.assertEqual(info["n"], 2)      # 只收下两条合法样本
        self.assertEqual(info["applied"], 1)
        self.assertEqual(info["elapsed_min"], 1.0)

    def test_medians_and_extremes(self):
        info = tm.summarize_delay_samples([(2.0, 10.0), (4.0, 20.0), (6.0, 30.0)])
        self.assertAlmostEqual(info["target_median"], 4.0)
        self.assertAlmostEqual(info["elapsed_median"], 20.0)
        self.assertAlmostEqual(info["target_max"], 6.0)
        self.assertAlmostEqual(info["elapsed_min"], 10.0)

    def test_no_samples(self):
        info = tm.summarize_delay_samples([])
        self.assertEqual(info["n"], 0)
        self.assertEqual(info["diagnosis"], "no_samples")

    def test_send_pipeline_forwarder_matches(self):
        """send_pipeline.delay_observability 必须是同一真源的薄封装。"""
        samples = [(4.5, 62.7), (15.0, 12.2)]
        self.assertEqual(sp.delay_observability(samples), tm.summarize_delay_samples(samples))


# ---------------------------------------------------------------------------
# O3：复读拦截——可解释原因码 + 子集方向覆盖率下限
# ---------------------------------------------------------------------------


class TestDedupeExplain(unittest.TestCase):
    LONG_SENT = ("今天下午我去了一趟超市买了点水果顺便把快递取了还顺路买了杯咖啡"
                 "然后回家做了饭看了会儿剧")  # 归一化 41 字

    def test_contained_true_positive(self):
        """改写+追加型：待发已含某条已发全文（判定顺序：拼接优先于包含）。"""
        b1 = "我今天下午去了一趟超市"
        b2 = "晚上准备早点睡"
        score, reason = explain_match(b1 + "买了点水果和酸奶", [b1, b2], 0.82)
        self.assertEqual(reason, REASON_CONTAINED)
        self.assertEqual(score, 1.0)

    def test_single_sent_text_containment_reports_joined(self):
        """单条已发文本时，拼接串 == 该文本，故由拼接规则先命中。"""
        sent = "我今天下午去了一趟超市"
        score, reason = explain_match(sent + "买了点水果和酸奶", [sent], 0.82)
        self.assertEqual(reason, REASON_JOINED)
        self.assertEqual(score, 1.0)

    def test_joined_true_positive_full_resend(self):
        parts = ["第一段内容一二三四五六七", "第二段内容八九十丁戊己庚"]
        score, reason = explain_match("".join(parts), parts, 0.82)
        self.assertEqual(reason, REASON_JOINED)
        self.assertEqual(score, 1.0)

    def test_subset_direction_requires_coverage(self):
        """待发文本只是已发长文本的一小段 → 放行（旧实现会判 1.0 拦掉）。"""
        short_reply = "我去了一趟超市买了点水果"          # 12 字
        self.assertIn(short_reply, self.LONG_SENT)        # 确实是子集
        ratio = len(normalize(short_reply)) / len(normalize(self.LONG_SENT))
        self.assertLess(ratio, MIN_SUBSET_COVERAGE)       # 覆盖率不足
        score, reason = explain_match(short_reply, [self.LONG_SENT], 0.82)
        self.assertEqual(score, 0.0, "子集方向覆盖率不足时不应判复读")
        self.assertEqual(reason, REASON_BELOW)

    def test_subset_direction_still_blocks_when_coverage_high(self):
        """覆盖率达到下限的子集仍拦（保护原有的「只复读其中一段」场景）。"""
        parts = ["第一段内容一二三四五六七", "第二段内容八九十丁戊己庚"]
        score, reason = explain_match(parts[0], parts, 0.82)
        self.assertEqual(reason, REASON_JOINED)
        self.assertEqual(score, 1.0)
        self.assertGreaterEqual(
            len(normalize(parts[0])) / len(normalize("".join(parts))),
            MIN_SUBSET_COVERAGE,
        )

    def test_reason_codes_for_rejections(self):
        self.assertEqual(explain_match("x" * 20, [], 0.82), (0.0, REASON_NO_SENT))
        self.assertEqual(explain_match("x" * 20, None, 0.82), (0.0, REASON_NO_SENT))
        self.assertEqual(explain_match("", ["有内容的已发文本"], 0.82), (0.0, REASON_EMPTY))
        self.assertEqual(explain_match("   ", ["有内容的已发文本"], 0.82), (0.0, REASON_EMPTY))
        short = "嗯嗯好"  # 归一化 3 字 < MIN_NORM_LEN
        self.assertEqual(explain_match(short, ["有内容的已发文本"], 0.82), (0.0, REASON_TOO_SHORT))

    def test_reason_similarity_and_below(self):
        # 相似但互不包含（中间一字之差）→ 走相似度规则
        a = "我今天下午去了一趟超市买了水果"
        b = "我今天下午去了一次超市买了水果"
        score, reason = explain_match(a, [b], 0.82)
        self.assertEqual(reason, REASON_SCORE)
        self.assertGreaterEqual(score, 0.82)
        score2, reason2 = explain_match("完全不同的另一段回复内容", [b], 0.82)
        self.assertEqual(score2, 0.0)
        self.assertEqual(reason2, REASON_BELOW)

    def test_match_sent_text_unchanged_by_explanation_api(self):
        """拆出 explain_match 后 match_sent_text 的返回值必须逐位一致。"""
        samples = [
            ("我今天下午去了一趟超市", ["我今天下午去了一趟超市"]),
            ("完全不同的一段话在这里", ["我今天下午去了一趟超市"]),
            ("嗯", ["我今天下午去了一趟超市"]),
        ]
        for text, sent in samples:
            self.assertEqual(
                match_sent_text(text, sent, 0.82),
                explain_match(text, sent, 0.82)[0],
            )

    def test_send_pipeline_match_observability(self):
        info = sp.match_observability("我今天下午去了一趟超市", ["我今天下午去了一趟超市"], 0.82)
        self.assertTrue(info["hit"])
        self.assertEqual(info["score"], 1.0)
        self.assertIn("reason", info)
        miss = sp.match_observability("完全不同的另一段回复内容", ["我今天下午去了一趟超市"], 0.82)
        self.assertFalse(miss["hit"])
        self.assertEqual(miss["score"], 0.0)

    def test_threshold_only_governs_similarity_rule(self):
        """事实记录：``dedupe_rewrite_threshold`` 只收紧相似度规则。

        包含 / 拼接两类判定命中即返回 1.0，与阈值无关——所以把阈值调到
        1.0 以上**并不能**关掉复读拦截。这条契约在本轮之前就存在，这里
        用测试把事实钉住，避免后续误以为「调高阈值 = 关闭」。
        """
        self.assertEqual(
            match_sent_text("我今天下午去了一趟超市", ["我今天下午去了一趟超市"], 1.01),
            1.0,
        )
        # 纯相似（互不包含）时才受阈值约束
        a = "我今天下午去了一趟超市买了水果"
        b = "我今天下午去了一次超市买了水果"
        self.assertEqual(match_sent_text(a, [b], 1.01), 0.0)
        self.assertGreater(match_sent_text(a, [b], 0.82), 0.0)


# ---------------------------------------------------------------------------
# F4：防抖「正在输入」暂停/恢复——真的恢复剩余等待
# ---------------------------------------------------------------------------


def _make_engine(now_fn, **overrides):
    defaults = dict(
        debounce_time=2.0,
        enable_adaptive_debounce=True,
        adaptive_min_wait=3.0,
        adaptive_max_wait=7.0,
        adaptive_max_total_wait=25.0,
        adaptive_short_message_threshold=10,
        max_session_wait=60.0,
        now_fn=now_fn,
    )
    defaults.update(overrides)
    return DebounceEngine(**defaults)


class TestDebounceTypingResume(unittest.TestCase):
    def _run(self, coro):
        return asyncio.run(coro)

    def test_resume_after_real_pause_returns_snapshot(self):
        """真 bug 修复：暂停前剩余 ≈3.8s，打字 2s 后恢复仍应是 3.8s。

        旧实现 resume 用陈旧字段现算，剩余恒为负 → 恒返回 0.5s。
        """
        async def scenario():
            clock = [1000.0]
            engine = _make_engine(lambda: clock[0])
            engine.submit("u1", "在吗")
            session = engine.get_session("u1")
            armed = session["pending_wait"]
            self.assertGreater(armed, 3.0)

            clock[0] += 1.0
            engine.pause_for_typing("u1", 60.0)
            expected = armed - 1.0
            self.assertAlmostEqual(session["paused_remaining"], expected, places=9)

            clock[0] += 2.0          # 用户打了 2 秒字
            resumed = engine.resume_after_typing("u1")
            self.assertAlmostEqual(resumed, expected, places=9)
            self.assertGreater(resumed, 0.5 + 1e-6, "不应回落 RESUME_MIN_WAIT")
            self.assertFalse(session["is_typing"])
            # 恢复后从当前时刻重新计时
            self.assertAlmostEqual(session["timer_started_at"], clock[0], places=9)
            self.assertAlmostEqual(session["pending_wait"], expected, places=9)
            engine.shutdown()

        self._run(scenario())

    def test_resume_clears_snapshot_after_arm(self):
        async def scenario():
            clock = [500.0]
            engine = _make_engine(lambda: clock[0])
            engine.submit("u1", "你好呀今天怎么样")
            engine.pause_for_typing("u1", 60.0)
            engine.resume_after_typing("u1")
            self.assertNotIn("paused_remaining", engine.get_session("u1"))
            # 第二次暂停重新快照，不会沿用上一轮的陈旧值
            clock[0] += 0.5
            engine.pause_for_typing("u1", 60.0)
            self.assertIn("paused_remaining", engine.get_session("u1"))
            engine.shutdown()

        self._run(scenario())

    def test_repeated_pause_keeps_first_snapshot(self):
        """持续"正在输入"续期时，剩余等待取首次快照，不被重复扣减。"""
        async def scenario():
            clock = [0.0]
            engine = _make_engine(lambda: clock[0])
            engine.submit("u1", "在吗")
            session = engine.get_session("u1")
            clock[0] += 1.0
            engine.pause_for_typing("u1", 60.0)
            first = session["paused_remaining"]
            clock[0] += 3.0
            engine.pause_for_typing("u1", 60.0)   # 续期
            self.assertAlmostEqual(session["paused_remaining"], first, places=9)
            engine.shutdown()

        self._run(scenario())

    def test_resume_is_noop_when_not_typing(self):
        async def scenario():
            clock = [0.0]
            engine = _make_engine(lambda: clock[0])
            engine.submit("u1", "在吗")
            self.assertIsNone(engine.resume_after_typing("u1"))
            self.assertIsNone(engine.resume_after_typing("不存在"))
            engine.shutdown()

        self._run(scenario())

    def test_resume_floor_still_applies(self):
        """剩余不足 RESUME_MIN_WAIT 时仍钳到下限（保留原设计）。"""
        async def scenario():
            clock = [0.0]
            engine = _make_engine(lambda: clock[0], enable_adaptive_debounce=False,
                                  debounce_time=0.2)
            engine.submit("u1", "你好")
            clock[0] += 0.15
            engine.pause_for_typing("u1", 60.0)
            resumed = engine.resume_after_typing("u1")
            self.assertAlmostEqual(resumed, 0.5, places=9)
            engine.shutdown()

        self._run(scenario())

    def test_wait_ceiling_reports_config_inconsistency(self):
        """live 配置：adaptive_max_total_wait=25 < max_session_wait=60。"""
        async def scenario():
            engine = _make_engine(lambda: 0.0)
            info = engine.wait_ceiling()
            self.assertEqual(info["adaptive_max_total_wait"], 25.0)
            self.assertEqual(info["max_session_wait"], 60.0)
            self.assertTrue(info["typing_protection_can_exceed_adaptive"])
            self.assertEqual(info["typing_protection_capped_by"], "max_session_wait")
            engine.shutdown()

        self._run(scenario())

    def test_typing_protection_can_exceed_adaptive_ceiling(self):
        """事实记录：保护计时器长度可超过 adaptive_max_total_wait。

        这是 F4 报告的配置语义不一致，此处用测试把事实钉住——若将来统一
        了上限，本测试会失败并提示同步更新报告。
        """
        async def scenario():
            clock = [0.0]
            engine = _make_engine(lambda: clock[0])
            engine.submit("u1", "在吗")
            clock[0] += 1.0
            protection = engine.pause_for_typing("u1", 60.0)
            self.assertGreater(protection, engine.adaptive_max_total_wait)
            self.assertAlmostEqual(protection, engine.max_session_wait - 1.0, places=9)
            engine.shutdown()

        self._run(scenario())


class TestDedupeKeyDiffGuard(unittest.TestCase):
    """v4.3.9（R8 审查新增）：关键差异词保护。

    字符级 SequenceMatcher 分不清「我们明天几点集合」与「我们后天几点集合」
    （实测相似度 0.875 > 默认阈值 0.82），而命中即 `chain=[]` + return——
    **用户收不到这条**。这类「仅差一个关键实词」的句子语义完全不同，必须放行。
    """

    def test_time_token_difference_released(self):
        from humanizer_core.dedupe import explain_match, REASON_KEY_DIFF

        score, reason = explain_match(
            "我们后天几点在学校门口集合", ["我们明天几点在学校门口集合"], 0.82
        )
        self.assertEqual(score, 0.0)
        self.assertEqual(reason, REASON_KEY_DIFF)

    def test_negation_insertion_released(self):
        """否定词是插入型（不太可行 / 太可行），首版掩码方案覆盖不到。"""
        from humanizer_core.dedupe import explain_match, REASON_KEY_DIFF

        score, reason = explain_match(
            "我觉得这个方案太可行的", ["我觉得这个方案不太可行的"], 0.82
        )
        self.assertEqual(score, 0.0)
        self.assertEqual(reason, REASON_KEY_DIFF)

    def test_number_token_difference_released(self):
        from humanizer_core.dedupe import explain_match, REASON_KEY_DIFF

        score, reason = explain_match(
            "我们买五个苹果回家吃吧", ["我们买三个苹果回家吃吧"], 0.82
        )
        self.assertEqual(score, 0.0)
        self.assertEqual(reason, REASON_KEY_DIFF)

    def test_real_duplicate_still_blocked(self):
        """保护只放宽不收紧：真复读必须仍然拦住。"""
        from humanizer_core.dedupe import explain_match

        cases = [
            ("我们明天下午三点在校门口集合", "我们明天下午三点在校门口集合吧"),
            ("我觉得这个事情可以就这样定了", "我觉得这个事情可以就这样定了"),
            ("今天天气不错适合出去走走", "今天天气不错适合出去走走。"),
        ]
        for sent, cur in cases:
            with self.subTest(cur=cur):
                score, _reason = explain_match(cur, [sent], 0.82)
                self.assertGreater(score, 0, f"真复读被放过: {cur!r}")

    def test_unrelated_text_released(self):
        from humanizer_core.dedupe import explain_match

        score, _reason = explain_match(
            "那我们还是去商场逛逛吧", ["随便你吧我都行看你想去哪里"], 0.82
        )
        self.assertEqual(score, 0.0)


if __name__ == "__main__":
    unittest.main()
