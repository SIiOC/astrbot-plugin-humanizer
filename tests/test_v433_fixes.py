# -*- coding: utf-8 -*-
"""v4.3.3 审查修复批回归（承接 R6 逐行检验）。

覆盖：
- R6-P1：presence 不得把「按目标不存在」误判为「动作不支持」而禁用整平台；
- R6-O1：以 retcode 结构化判据为主（NapCat 未知动作 = retcode 1404 +
  「不支持的Api <动作>」；OneBot 12 = 10002）；
- R6-O2：情绪 getter 按 default 类型分派（bool→_emo_flag、数值→_emo_num）。
"""

import asyncio
import os
import sys
import unittest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class _FakeActionFailed(Exception):
    """模拟 aiocqhttp.ActionFailed：带 result 与 retcode。"""

    def __init__(self, message, retcode):
        self.result = {"retcode": retcode, "message": message, "wording": message}
        super().__init__(self._render())

    def _render(self):
        # 模拟 ActionFailed.__str__：把 result 各字段一并渲染
        return "<ActionFailed " + ", ".join(
            f"{k}={v!r}" for k, v in self.result.items()
        ) + ">"

    @property
    def retcode(self):
        return self.result["retcode"]


class TestPresenceUnsupportedJudgment(unittest.TestCase):
    """R6-P1 / R6-O1：只有「动作未被实现」才允许禁用平台。"""

    def _judge(self, error):
        from humanizer_core.typing_presence import _is_unsupported_action_error

        return _is_unsupported_action_error(error)

    # ---- 必须禁用：动作真的不被支持 ----

    def test_napcat_real_unknown_action_shape(self):
        """NapCat 分发层真实形态：retcode 1404 +「不支持的Api <动作>」。"""
        err = _FakeActionFailed("不支持的Api set_input_status", 1404)
        self.assertTrue(self._judge(err))

    def test_onebot12_unsupported_action(self):
        err = _FakeActionFailed("unsupported action set_input_status", 10002)
        self.assertTrue(self._judge(err))

    def test_plain_text_unsupported_without_retcode(self):
        self.assertTrue(
            self._judge("unsupported action set_input_status (no retcode)")
        )

    # ---- 绝不能禁用：R6 实测的 6 例误禁 ----

    def test_target_not_found_variants_not_disabled(self):
        """R6-P1 核心回归：按目标不存在 ≠ 动作不支持。"""
        cases = [
            _FakeActionFailed("Action set_input_status failed: group not found", 1404),
            _FakeActionFailed("Action set_input_status failed: friend not found", 1404),
            _FakeActionFailed("Action set_input_status failed: member not found", 1404),
            _FakeActionFailed("Action set_input_status failed: target not found", 1404),
            _FakeActionFailed("Action set_input_status failed: account not found", 1404),
            "Action set_input_status failed: 用户不存在 not found",
        ]
        for err in cases:
            with self.subTest(err=str(err)[:52]):
                self.assertFalse(self._judge(err), f"不应禁用：{err}")

    def test_transient_errors_not_disabled(self):
        for err in [
            _FakeActionFailed("Action set_input_status failed: user not found", 1400),
            _FakeActionFailed("Action set_input_status failed: uid is empty", 1400),
            Exception("ApiNotAvailable"),
            Exception("WebSocket API call timeout"),
            Exception("network error"),
            "user not found",
            "",
        ]:
            with self.subTest(err=str(err)[:40]):
                self.assertFalse(self._judge(err))

    def test_other_action_unsupported_does_not_disable_this_platform(self):
        """别的动作不支持（如 send_group_msg），不该禁 input_status 所在平台。"""
        err = _FakeActionFailed("不支持的Api send_group_msg", 1404)
        self.assertFalse(self._judge(err))

    def test_retcode_1404_without_unsupported_wording_not_disabled(self):
        """1404 也代表「资源不存在」，没有「不支持」语义时不得禁用。"""
        err = _FakeActionFailed("group not found", 1404)
        self.assertFalse(self._judge(err))


class _Bot:
    def __init__(self, err):
        self.err = err

    def call_action(self, action, **params):
        async def _raise():
            raise self.err

        return _raise()


class _Event:
    def __init__(self, bot):
        self.bot = bot
        self.unified_msg_origin = "aiocqhttp:FriendMessage:10001"

    def get_platform_name(self):
        return "aiocqhttp"

    def is_private_chat(self):
        return True

    def get_sender_id(self):
        return "10001"

    def get_platform_id(self):
        return "qq_main"

    def get_self_id(self):
        return "20001"


class TestPresenceEndToEnd(unittest.TestCase):
    """端到端：误禁场景不得真的把平台标记为禁用。"""

    def _disabled_for(self, err):
        from humanizer_core.typing_presence import TypingPresence

        presence = TypingPresence()

        async def run():
            await presence.start(_Event(_Bot(err)))
            disabled = presence.is_disabled("qq_main")
            await presence.stop()
            return disabled

        return asyncio.run(run())

    def test_target_not_found_does_not_disable(self):
        self.assertFalse(
            self._disabled_for(
                _FakeActionFailed("Action set_input_status failed: group not found", 1404)
            )
        )

    def test_real_unsupported_disables(self):
        self.assertTrue(
            self._disabled_for(_FakeActionFailed("不支持的Api set_input_status", 1404))
        )

    def test_disable_expires(self):
        from humanizer_core.typing_presence import (
            DISABLE_RETRY_SECONDS,
            TypingPresence,
        )

        now = [1000.0]
        presence = TypingPresence(clock=lambda: now[0])

        async def run():
            await presence.start(
                _Event(_Bot(_FakeActionFailed("不支持的Api set_input_status", 1404)))
            )
            self.assertTrue(presence.is_disabled("qq_main"))
            await presence.stop()
            now[0] += DISABLE_RETRY_SECONDS + 1
            started = await presence.start(
                _Event(_Bot(Exception("network timeout")))
            )
            await presence.stop()
            return started

        self.assertTrue(asyncio.run(run()))


class TestEmotionGetterDispatch(unittest.TestCase):
    """R6-O2：按 default 类型分派档位读取。"""

    class _Plugin:
        def __init__(self):
            self.calls = []

        def _emo_flag(self, key, default):
            self.calls.append(("flag", key, default))
            return True

        def _emo_num(self, key, default, cast=float):
            self.calls.append(("num", key, default))
            return cast(7.5)

        def _emo(self, key, default=None):
            self.calls.append(("raw", key, default))
            return "raw-value"

    def test_bool_default_goes_to_flag(self):
        import main

        plugin = self._Plugin()
        self.assertTrue(main._emotion_state_getter(plugin, "emotion_cold_war", False))
        self.assertEqual(plugin.calls, [("flag", "emotion_cold_war", False)])

    def test_numeric_default_goes_to_num(self):
        import main

        plugin = self._Plugin()
        self.assertEqual(
            main._emotion_state_getter(plugin, "some_threshold", 2.5), 7.5
        )
        self.assertEqual(plugin.calls[0][0], "num")

    def test_other_default_goes_to_raw(self):
        import main

        plugin = self._Plugin()
        self.assertEqual(
            main._emotion_state_getter(plugin, "cold_war_thresholds_days", "1,3"), "raw-value"
        )
        self.assertEqual(plugin.calls[0][0], "raw")

    def test_new_bool_key_needs_no_whitelist_update(self):
        """新增 bool 情绪键无需同步白名单（R6-O2 的核心收益）。"""
        import main

        plugin = self._Plugin()
        self.assertTrue(
            main._emotion_state_getter(plugin, "emotion_brand_new_flag", False)
        )
        self.assertEqual(plugin.calls[0][0], "flag")


class TestConftestSandbox(unittest.TestCase):
    """R5-O2：沙箱根使用固定路径，避免临时目录堆积。

    注意：外部已显式设置 ASTRBOT_ROOT 时 conftest 不得覆盖（逃生门），
    因此这里断言的是「要么已被外部指定且保持不动，要么是固定沙箱路径」。
    """

    def test_root_respects_escape_hatch_or_uses_stable_path(self):
        import conftest  # noqa: F401  (导入即执行 _configure_root)

        root = os.environ.get("ASTRBOT_ROOT", "")
        self.assertTrue(root, "ASTRBOT_ROOT 应已设置")
        self.assertTrue(os.path.isdir(root), "ASTRBOT_ROOT 目录应存在")
        # 未被子进程显式指定时，conftest 使用固定路径（非 mkdtemp 随机名）
        if "humanizer_pytest_root" in root:
            self.assertNotIn("humanizer_pytest_root_", os.path.basename(root),
                             "不应再使用 mkdtemp 的随机后缀")


if __name__ == "__main__":
    unittest.main()
