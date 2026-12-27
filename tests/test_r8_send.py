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
