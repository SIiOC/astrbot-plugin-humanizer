# -*- coding: utf-8 -*-
"""v4.3.2 审查修复批回归（承接 R2–R4 审查发现）。

覆盖：
- P1-1 GrowthAdapter 补 diary 委托（此前 web_growth_diary 恒 503）；
- P1-2 注入 ProactiveState 的情绪 getter 对 bool 档位键走 _emo_flag（预设路径）；
- P2-2 presence 禁用判定收紧（瞬时错误不禁用）+ 禁用后到期恢复探测；
- P3 parse_jsonl 混排不再产生伪对；
- P3 load_profile_file 对非法 UTF-8 容错；
- P3 配置迁移清理已下线死键。
"""

import asyncio
import json
import os
import tempfile
import unittest

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


class TestGrowthDiaryDelegate(unittest.TestCase):
    """P1-1：GrowthAdapter 必须有 diary 委托（此前 attr 缺失 → 路由恒 503）。"""

    def test_adapter_exposes_diary(self):
        from services.growth_adapter import GrowthAdapter

        self.assertTrue(
            hasattr(GrowthAdapter, "diary"),
            "GrowthAdapter 缺 diary 委托会让 web_growth_diary 抛 AttributeError",
        )

    def test_disabled_diary_returns_mapping(self):
        from services.growth_adapter import GrowthAdapter

        with tempfile.TemporaryDirectory() as tmp:
            adapter = GrowthAdapter(tmp, lambda: {"enabled": False}, context=None)
            try:
                diary = adapter.diary("", 7, 0)
                self.assertIsInstance(diary, dict)
            finally:
                adapter.close()


class TestEmotionStateGetter(unittest.TestCase):
    """P1-2：bool 档位键走 _emo_flag，其余键走裸 _emo。"""

    class _FakePlugin:
        def __init__(self):
            self.flag_calls = []
            self.raw_calls = []
            self.flag_value = True

        def _emo_flag(self, key, default):
            self.flag_calls.append((key, default))
            return self.flag_value

        def _emo(self, key, default=None):
            self.raw_calls.append((key, default))
            return False

    def test_bool_keys_follow_preset(self):
        import main

        plugin = self._FakePlugin()
        for key in ("emotion_enable", "emotion_cold_war", "emotion_reunion_inject"):
            self.assertTrue(main._emotion_state_getter(plugin, key, False))
        self.assertEqual(len(plugin.flag_calls), 3)
        self.assertEqual(plugin.raw_calls, [])

    def test_other_keys_read_raw(self):
        import main

        plugin = self._FakePlugin()
        main._emotion_state_getter(plugin, "cold_war_thresholds_days", "1,3,7,14")
        self.assertEqual(
            plugin.raw_calls, [("cold_war_thresholds_days", "1,3,7,14")]
        )
        self.assertEqual(plugin.flag_calls, [])


class _PresenceBot:
    def __init__(self, err):
        self.err = err

    def call_action(self, action, **params):
        async def _raise():
            raise self.err

        return _raise()


class _PresenceEvent:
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


class TestPresenceDisableJudgment(unittest.TestCase):
    """P2-2：仅「动作不被支持」才禁用；瞬时错误不禁用；禁用可到期恢复。"""

    def _disabled_after_error(self, err, clock=None):
        from humanizer_core.typing_presence import TypingPresence

        presence = TypingPresence(clock=clock) if clock else TypingPresence()

        async def run():
            await presence.start(_PresenceEvent(_PresenceBot(err)))
            disabled = presence.is_disabled("qq_main")
            await presence.stop()
            return disabled

        return asyncio.run(run())

    def test_user_not_found_not_disabled(self):
        self.assertFalse(self._disabled_after_error(Exception("user not found")))

    def test_network_timeout_not_disabled(self):
        self.assertFalse(self._disabled_after_error(Exception("network timeout")))

    def test_unsupported_action_disabled(self):
        self.assertTrue(
            self._disabled_after_error(
                Exception("不支持的Api set_input_status")
            )
        )

    def test_disable_expires_and_allows_reprobe(self):
        from humanizer_core.typing_presence import (
            DISABLE_RETRY_SECONDS,
            TypingPresence,
        )

        now = [1000.0]
        presence = TypingPresence(clock=lambda: now[0])

        async def run():
            await presence.start(
                _PresenceEvent(
                    _PresenceBot(Exception("不支持的Api set_input_status"))
                )
            )
            self.assertTrue(presence.is_disabled("qq_main"))
            await presence.stop()
            now[0] += DISABLE_RETRY_SECONDS + 1
            started = await presence.start(
                _PresenceEvent(_PresenceBot(Exception("network timeout")))
            )
            await presence.stop()
            return started

        self.assertTrue(asyncio.run(run()))


class TestCorpusMixedJsonl(unittest.TestCase):
    """P3：role 对与 content-only 混排不再产生伪对。"""

    def test_mixed_forms_only_real_pairs(self):
        from style_core.corpus import parse_jsonl

        text = "\n".join(
            [
                json.dumps({"role": "user", "content": "今天天气真不错啊"}),
                json.dumps({"role": "assistant", "content": "是呀，适合出去走走"}),
                json.dumps({"content": "第一条无角色内容"}),
                json.dumps({"content": "第二条无角色内容"}),
            ]
        )
        self.assertEqual(
            parse_jsonl(text),
            [
                ("今天天气真不错啊", "是呀，适合出去走走"),
                ("第一条无角色内容", "第二条无角色内容"),
            ],
        )


class TestProfileDecodeTolerance(unittest.TestCase):
    """P3：单个坏字节档案不再拖垮整目录。"""

    def test_bad_utf8_profile_returns_none(self):
        from style_core.profiles import load_profile_file, list_profiles

        with tempfile.TemporaryDirectory() as tmp:
            bad = os.path.join(tmp, "bad.json")
            with open(bad, "wb") as f:
                f.write(b'{"name": "\xff\xfe broken"}')
            self.assertIsNone(load_profile_file(bad))
            # 整目录列举不因坏文件抛异常
            self.assertEqual(list_profiles(tmp), [])


class TestMigrationDeadKeys(unittest.TestCase):
    """P3：迁移收尾清理已下线功能的死键，不写回配置。"""

    def test_dead_keys_stripped_but_user_values_kept(self):
        from humanizer_core.config_migrate import migrate_group_merges

        config = {
            "humanize": {
                "enabled": True,
                "enable_llm_rewrite": True,
                "rewrite_model": "x",
                "max_chars": 500,
            },
            "proactive": {"enable_proactive": True, "commitments_enable": True},
        }
        migrate_group_merges(config)
        self.assertNotIn("enable_llm_rewrite", config["humanize"])
        self.assertNotIn("rewrite_model", config["humanize"])
        self.assertNotIn("max_chars", config["humanize"])
        self.assertNotIn("commitments_enable", config["proactive"])
        self.assertTrue(config["humanize"]["enabled"])
        self.assertTrue(config["proactive"]["enable_proactive"])


if __name__ == "__main__":
    unittest.main()
