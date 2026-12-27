# -*- coding: utf-8 -*-
"""v4.3.13 第一批审查修复回归测试（覆盖 9 项 P0 + 高危 P1）。

全部使用合成 ID / 合成文本，不包含任何个人隐私数据。
"""

import ast
import asyncio
import json
import os
import sys
import tempfile
import types
import unittest
from pathlib import Path
from types import SimpleNamespace

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from humanizer_core import dedupe, rules_en, rules_zh
from humanizer_core.debounce import DebounceEngine
from humanizer_core.debounce_glue import (
    extract_extra_components,
    extract_extra_raw_segments,
    is_recall_event,
    reconstruct_event,
)
from humanizer_core.dedupe import (
    REASON_CONTAINED,
    REASON_KEY_DIFF,
    explain_match,
)
from services.lang_service import LangMirrorState

_MAIN_PATH = _ROOT / "main.py"


def _parse_main_ast():
    return ast.parse(_MAIN_PATH.read_text(encoding="utf-8"))


def _find_func(tree, name):
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == name:
            return node
    return None


# ---------------------------------------------------------------------------
# P0-1: rules_en.py 正则反向引用必须使用原始字符串 r"...\1"
# ---------------------------------------------------------------------------


class TestP01RulesEnBackref(unittest.TestCase):
    def test_navigate_challenges_no_control_char(self):
        out = rules_en.clean_en("We need to navigate the challenges ahead.")
        self.assertNotIn("\x01", out)
        self.assertIn("handle challenges", out)

    def test_navigate_complexity_no_control_char(self):
        out = rules_en.clean_en("Teams navigate complexity every day.")
        self.assertNotIn("\x01", out)
        self.assertIn("handle complexity", out)

    def test_unpack_analysis_no_control_char(self):
        out = rules_en.clean_en("Let us unpack analysis of this result.")
        self.assertNotIn("\x01", out)
        self.assertIn("explain analysis", out)


# ---------------------------------------------------------------------------
# P0-2: 私聊防抖保留 Reply 与非 Plain/Image 扩展组件
# ---------------------------------------------------------------------------


class _FakeReply:
    def __init__(self, msg_id):
        self.id = msg_id


_FakeReply.__name__ = "Reply"


class _FakePlain:
    def __init__(self, text):
        self.text = text


_FakePlain.__name__ = "Plain"


class _FakeRecord:
    def __init__(self, file):
        self.file = file


_FakeRecord.__name__ = "Record"


class _FakeFace:
    def __init__(self, face_id):
        self.id = face_id


_FakeFace.__name__ = "Face"


class _FakeEvent:
    def __init__(
        self,
        *,
        umo="qq_main:FriendMessage:10001",
        private=True,
        message_str="",
        components=None,
        raw_message=None,
        message_id="m1",
    ):
        self.unified_msg_origin = umo
        self._private = private
        self.message_str = message_str
        self.stopped = False
        self.cleared = False
        self.call_llm_calls = []
        self.message_obj = SimpleNamespace(
            message=list(components or []),
            message_str=message_str,
            raw_message=raw_message if raw_message is not None else {},
            message_id=message_id,
        )

    def is_private_chat(self):
        return self._private

    def should_call_llm(self, val):
        self.call_llm_calls.append(val)

    def clear_result(self):
        self.cleared = True

    def stop_event(self):
        self.stopped = True

    def is_stopped(self):
        return self.stopped


class _FakeAiocqhttpEvent(_FakeEvent):
    pass


_FakeAiocqhttpEvent.__name__ = "AiocqhttpMessageEvent"


class TestP02DebouncePreserveComponents(unittest.TestCase):
    def test_extract_and_reconstruct_preserves_reply_and_media(self):
        reply = _FakeReply("9001")
        record = _FakeRecord("voice_sample.amr")
        face = _FakeFace(14)
        msg_obj = SimpleNamespace(
            message=[reply, _FakePlain("听一下"), record, face],
            raw_message={
                "message": [
                    {"type": "reply", "data": {"id": "9001"}},
                    {"type": "text", "data": {"text": "听一下"}},
                    {"type": "record", "data": {"file": "voice_sample.amr"}},
                ]
            },
        )
        extras = extract_extra_components(msg_obj)
        raw_extras = extract_extra_raw_segments(msg_obj)
        self.assertEqual(extras, [reply, record, face])
        self.assertEqual(
            [s["type"] for s in raw_extras],
            ["reply", "record"],
        )

        ev = _FakeEvent(
            message_str="旧文本",
            components=[_FakePlain("旧文本")],
            raw_message={"message": [], "raw_message": ""},
        )
        reconstruct_event(
            ev,
            "第一句\n第二句",
            [],
            extra_components=extras,
            extra_raw_segments=raw_extras,
        )
        chain = ev.message_obj.message
        self.assertIs(chain[0], reply)
        self.assertEqual(chain[1].text, "第一句\n第二句")
        self.assertIn(record, chain)
        self.assertIn(face, chain)
        raw_types = [s["type"] for s in ev.message_obj.raw_message["message"]]
        self.assertEqual(raw_types, ["reply", "text", "record"])

    def test_single_unmerged_message_skips_destructive_reconstruct(self):
        import main as plugin_main

        async def scenario():
            reply = _FakeReply("9002")
            face = _FakeFace(21)
            orig_chain = [reply, _FakePlain("单条引用消息"), face]
            orig_raw = {
                "message": [
                    {"type": "reply", "data": {"id": "9002"}},
                    {"type": "text", "data": {"text": "单条引用消息"}},
                    {"type": "face", "data": {"id": 21}},
                ],
                "raw_message": "[CQ:reply,id=9002]单条引用消息[CQ:face,id=21]",
            }
            ev = _FakeEvent(
                message_str="单条引用消息",
                components=orig_chain,
                raw_message=orig_raw,
                message_id="m_single",
            )
            stub = SimpleNamespace(
                _debounce_engine=DebounceEngine(
                    debounce_time=0.05, enable_adaptive_debounce=False
                ),
                _debounce_separator="\n",
                _bump_stats=lambda *a, **kw: None,
            )
            stub._debounce_engine.submit(
                ev.unified_msg_origin,
                text="单条引用消息",
                image_urls=[],
                message_id="m_single",
                extras=[reply, face],
                raw_extras=[orig_raw["message"][0], orig_raw["message"][2]],
            )
            await plugin_main.HumanizerPlugin._finalize_debounce(stub, ev.unified_msg_origin, ev)
            self.assertEqual(ev.message_obj.message, orig_chain)
            self.assertEqual(
                ev.message_obj.raw_message["raw_message"],
                "[CQ:reply,id=9002]单条引用消息[CQ:face,id=21]",
            )
            stub._debounce_engine.shutdown()

        asyncio.run(scenario())

    def test_merged_messages_and_absorbed_media_preserved_and_recall_removes(self):
        import main as plugin_main

        async def scenario():
            reply = _FakeReply("9003")
            record = _FakeRecord("clip.amr")
            face = _FakeFace(33)
            ev1 = _FakeEvent(
                message_str="第一条",
                components=[reply, _FakePlain("第一条")],
                raw_message={"message": [], "raw_message": ""},
                message_id="m1",
            )
            stub = SimpleNamespace(
                _debounce_engine=DebounceEngine(
                    debounce_time=0.05, enable_adaptive_debounce=False
                ),
                _debounce_separator="\n",
                _bump_stats=lambda *a, **kw: None,
            )
            uid = ev1.unified_msg_origin
            stub._debounce_engine.submit(
                uid, text="第一条", message_id="m1", extras=[reply]
            )
            stub._debounce_engine.submit(
                uid, text="第二条", message_id="m2", extras=[face]
            )
            self.assertTrue(
                stub._debounce_engine.absorb_activity(
                    uid, message_id="m3", extras=[record]
                )
            )
            # 撤回第二条，应移除 face 但保留 reply 与 record
            removed, emptied = stub._debounce_engine.remove_message(uid, "m2")
            self.assertEqual((removed, emptied), (1, False))

            await plugin_main.HumanizerPlugin._finalize_debounce(stub, uid, ev1)
            chain = ev1.message_obj.message
            self.assertIs(chain[0], reply)
            self.assertEqual(ev1.message_str, "第一条")
            self.assertIn(record, chain)
            self.assertNotIn(face, chain)
            stub._debounce_engine.shutdown()

        asyncio.run(scenario())


# ---------------------------------------------------------------------------
# P0-3: _purge_own_submodules 覆盖 services 命名空间包与 Windows 路径规范化
# ---------------------------------------------------------------------------


class TestP03PurgeOwnSubmodules(unittest.TestCase):
    def test_purges_namespace_services_and_protects_sibling_dir(self):
        import main as plugin_main

        plugin_dir = plugin_main._PLUGIN_DIR
        alt_case_dir = (
            plugin_dir.swapcase() if os.name == "nt" else plugin_dir
        )

        # 构造模拟模块：
        # 1) services 命名空间包（__file__ 为 None，仅 __path__ 指向本插件）
        ns_mod = types.ModuleType("services")
        ns_mod.__file__ = None
        ns_mod.__path__ = [os.path.join(alt_case_dir, "services")]
        # 2) services 子模块（大小写不同的盘符/路径）
        sub_mod = types.ModuleType("services._fake_sub_for_test")
        sub_mod.__file__ = os.path.join(alt_case_dir, "services", "_fake_sub_for_test.py")
        # 3) 同前缀但属于其他插件目录的 web_api（必须不被误删）
        sibling_mod = types.ModuleType("web_api._other_plugin_test")
        sibling_mod.__file__ = plugin_dir + "_other" + os.sep + "web_api" + os.sep + "x.py"

        snapshot = dict(sys.modules)
        keys = ("services", "services._fake_sub_for_test", "web_api._other_plugin_test")
        try:
            sys.modules["services"] = ns_mod
            sys.modules["services._fake_sub_for_test"] = sub_mod
            sys.modules["web_api._other_plugin_test"] = sibling_mod

            plugin_main._purge_own_submodules()

            self.assertNotIn("services", sys.modules)
            self.assertNotIn("services._fake_sub_for_test", sys.modules)
            self.assertIn("web_api._other_plugin_test", sys.modules)
        finally:
            for k in keys:
                sys.modules.pop(k, None)
            for k, v in snapshot.items():
                sys.modules.setdefault(k, v)


# ---------------------------------------------------------------------------
# D-2: dedupe 不因先遇到 key_diff 漏判后续真复读；joined 规则同样受 key_diff 保护
# ---------------------------------------------------------------------------


class TestD2DedupeFixes(unittest.TestCase):
    def test_key_diff_on_earlier_item_does_not_skip_later_duplicate(self):
        sent = [
            "我们明天几点在学校门口集合",
            "今天中午去食堂吃牛肉面然后再去自习室",
            "我们后天几点在学校门口集合",
        ]
        cur = "我们后天几点在学校门口集合"
        score, reason = explain_match(cur, sent, 0.82)
        self.assertGreaterEqual(score, 0.82)
        self.assertEqual(reason, REASON_CONTAINED)

    def test_joined_rule_respects_key_diff_negation_prefix(self):
        # 单条否定词前缀增删，不应被 Rule 3 (joined) 误杀
        score1, reason1 = explain_match(
            "不去图书馆写完作业再回去", ["去图书馆写完作业再回去"], 0.82
        )
        self.assertEqual(score1, 0.0)
        self.assertEqual(reason1, REASON_KEY_DIFF)

        score2, reason2 = explain_match(
            "去图书馆写完作业再回去", ["不去图书馆写完作业再回去"], 0.82
        )
        self.assertEqual(score2, 0.0)
        self.assertEqual(reason2, REASON_KEY_DIFF)


# ---------------------------------------------------------------------------
# D-4: 防抖不拦截群撤回，且未命中/无会话通知不调用 stop_event 饿死低优先级插件
# ---------------------------------------------------------------------------


class TestD4DebounceNoticeScoping(unittest.TestCase):
    def test_group_recall_ignored_friend_recall_detected(self):
        group_ev = _FakeAiocqhttpEvent(
            umo="qq_main:GroupMessage:20001",
            private=False,
            raw_message={
                "post_type": "notice",
                "notice_type": "group_recall",
                "group_id": 20001,
                "message_id": 555,
            },
        )
        friend_ev = _FakeAiocqhttpEvent(
            umo="qq_main:FriendMessage:10001",
            private=True,
            raw_message={
                "post_type": "notice",
                "notice_type": "friend_recall",
                "user_id": 10001,
                "message_id": 556,
            },
        )
        self.assertFalse(is_recall_event(group_ev))
        self.assertTrue(is_recall_event(friend_ev))

    def test_debounce_handler_does_not_silence_group_or_unmatched_notices(self):
        import main as plugin_main

        async def scenario():
            engine = DebounceEngine(debounce_time=0.2, enable_adaptive_debounce=False)
            noted = []
            stub = SimpleNamespace(
                _debounce_refresh=lambda: None,
                _debounce_enabled=True,
                _debounce_engine=engine,
                _debounce_typing_detection=True,
                _debounce_recall_filter=True,
                _debounce_max_typing_wait=10.0,
                _debounce_prefixes=["/"],
                _note_typing=lambda uid: noted.append(uid),
            )
            stub._handle_typing_event = types.MethodType(
                plugin_main.HumanizerPlugin._handle_typing_event, stub
            )
            stub._handle_recall_event = types.MethodType(
                plugin_main.HumanizerPlugin._handle_recall_event, stub
            )

            # 1) 群撤回：直接放行，不 stop_event
            group_recall = _FakeAiocqhttpEvent(
                umo="qq_main:GroupMessage:20001",
                private=False,
                raw_message={
                    "post_type": "notice",
                    "notice_type": "group_recall",
                    "group_id": 20001,
                    "message_id": 101,
                },
            )
            await plugin_main.HumanizerPlugin._debounce_handler(stub, group_recall)
            self.assertFalse(group_recall.stopped)

            # 2) 私聊无活跃会话的输入通知：记录 _note_typing，但不 stop_event
            typing_ev = _FakeAiocqhttpEvent(
                umo="qq_main:FriendMessage:10001",
                private=True,
                raw_message={
                    "post_type": "notice",
                    "sub_type": "input_status",
                    "status_text": "对方正在输入...",
                },
            )
            await plugin_main.HumanizerPlugin._debounce_handler(stub, typing_ev)
            self.assertEqual(noted, ["qq_main:FriendMessage:10001"])
            self.assertFalse(typing_ev.stopped)

            # 3) 私聊未命中防抖队列的撤回通知：不 stop_event
            unmatched_recall = _FakeAiocqhttpEvent(
                umo="qq_main:FriendMessage:10001",
                private=True,
                raw_message={
                    "post_type": "notice",
                    "notice_type": "friend_recall",
                    "message_id": 999,
                },
            )
            await plugin_main.HumanizerPlugin._debounce_handler(stub, unmatched_recall)
            self.assertFalse(unmatched_recall.stopped)

            # 4) 命中防抖队列的私聊撤回通知：移除并 stop_event
            engine.submit("qq_main:FriendMessage:10001", text="发错了", message_id=777)
            matched_recall = _FakeAiocqhttpEvent(
                umo="qq_main:FriendMessage:10001",
                private=True,
                raw_message={
                    "post_type": "notice",
                    "notice_type": "friend_recall",
                    "message_id": 777,
                },
            )
            await plugin_main.HumanizerPlugin._debounce_handler(stub, matched_recall)
            self.assertTrue(matched_recall.stopped)
            engine.shutdown()

        asyncio.run(scenario())


# ---------------------------------------------------------------------------
# D-5: rules_zh 代码块标点保护 + 客套规则不反转施事主体
# ---------------------------------------------------------------------------


class TestD5RulesZhFixes(unittest.TestCase):
    def test_code_punctuation_protected(self):
        inline = "检查一下 `const ok = !!value;` 和 `x。。。y` 就行！！"
        out = rules_zh.normalize_punctuation(inline)
        self.assertIn("`const ok = !!value;`", out)
        self.assertIn("`x。。。y`", out)
        self.assertTrue(out.endswith("就行！"))

        fenced = "看代码：\n```js\nconst ok = !!value;\n```\n太好了！！！"
        out2 = rules_zh.normalize_punctuation(fenced)
        self.assertIn("const ok = !!value;", out2)
        self.assertTrue(out2.endswith("太好了！"))

    def test_courtesy_strip_does_not_flip_subject(self):
        out = rules_zh.clean_zh("当然可以，我帮你改一下这个文件")
        self.assertEqual(out, "我帮你改一下这个文件")

        out2 = rules_zh.clean_zh("好的，让我看看这段代码")
        self.assertEqual(out2, "让我看看这段代码")

        out3 = rules_zh.clean_zh("没问题，我这就去查")
        self.assertEqual(out3, "我这就去查")


# ---------------------------------------------------------------------------
# C-1 & C-2: 主动聊天管线防双发 / 尊重 is_stopped / 轻量路径 role=="err" 守卫
# ---------------------------------------------------------------------------


class TestC1C2ProactiveGuards(unittest.TestCase):
    def _build_proactive_stub(
        self,
        *,
        agent_sent=False,
        stage_sent=False,
        event_stopped=False,
        light_resp=None,
    ):
        import main as plugin_main

        sent_via_stages_calls = []
        direct_send_calls = []
        history_calls = []
        bumped_stats = []
        bumped_unanswered = []

        class _FakeCronEvent:
            def __init__(self):
                self._stopped = event_stopped
                self._has_send_oper = agent_sent
                self.extras = {}

            def get_extra(self, key, default=None):
                return self.extras.get(key, default)

            def is_stopped(self):
                return self._stopped

        cron_event = _FakeCronEvent()

        async def _gen_reply(umo, prompt, *, run_state=None):
            if light_resp is not None:
                return None, None, None
            return "今天天气不错，出去走走吗", cron_event, None

        async def _send_via_stages(ev, text):
            sent_via_stages_calls.append(text)
            return stage_sent

        async def _send_proactive_chain(umo, chain):
            direct_send_calls.append(chain)
            return True

        async def _save_history(umo, text, conv=None):
            history_calls.append(text)

        async def _get_last_messages(umo):
            return "", ""

        async def _get_curr_persona_prompt(umo):
            return ""

        async def _build_topic_block(umo):
            return "", "free"

        async def _llm_generate(**kwargs):
            return light_resp

        async def _get_provider_id(umo=None):
            return "prov_test"

        fake_ctx = SimpleNamespace(
            get_current_chat_provider_id=_get_provider_id,
            llm_generate=_llm_generate,
            get_using_provider=lambda umo=None: SimpleNamespace(
                meta=lambda: SimpleNamespace(id="prov_test"),
                model_name="test-model",
            ),
        )

        stub = SimpleNamespace(
            context=fake_ctx,
            _proactive_inflight=SimpleNamespace(
                try_acquire=lambda umo: True,
                release=lambda umo: None,
            ),
            _model_cache={},
            _proactive_unanswered={},
            _last_user_ts={},
            _pipeline_broken="" if light_resp is None else "test_force_light",
            _p=lambda key, default=None: default,
            _p_int=lambda key, default=0: default,
            _h=lambda key, default=None: default,
            _t=lambda key, default=None: default,
            _emo=lambda key, default=None: default,
            _emo_flag=lambda key, default=False: default,
            _emotion_state=lambda umo: None,
            _life_block=lambda: "",
            _get_last_messages=_get_last_messages,
            _get_curr_persona_prompt=_get_curr_persona_prompt,
            _build_topic_block=_build_topic_block,
            _bounded_timeout=lambda val, fallback=120.0: float(val or fallback),
            _proactive_user_interrupted=lambda umo, ts: False,
            _proactive_send_aborted=lambda umo, ts: False,
            _generate_proactive_reply=_gen_reply,
            _humanize_proactive_text=lambda s: s,
            _send_via_stages=_send_via_stages,
            _send_proactive_chain=_send_proactive_chain,
            _save_proactive_history=_save_history,
            _bump_unanswered=lambda umo, ts, stage: bumped_unanswered.append(umo),
            _bump_stats=lambda key: bumped_stats.append(key),
            _aiocqhttp_diag_suffix=lambda umo, exc: "",
        )
        return (
            plugin_main,
            stub,
            sent_via_stages_calls,
            direct_send_calls,
            history_calls,
            bumped_stats,
            bumped_unanswered,
        )

    def test_c1_agent_already_sent_skips_send_via_stages(self):
        async def scenario():
            (
                plugin_main,
                stub,
                stages_calls,
                direct_calls,
                history_calls,
                stats,
                unanswered,
            ) = self._build_proactive_stub(agent_sent=True, stage_sent=True)
            ok = await plugin_main.HumanizerPlugin._proactive_chat(
                stub, "qq_main:FriendMessage:10001"
            )
            self.assertTrue(ok)
            self.assertEqual(stages_calls, [], "agent 已直发时不得再调 _send_via_stages")
            self.assertEqual(direct_calls, [])
            self.assertEqual(len(history_calls), 1)
            self.assertEqual(len(unanswered), 1)
            self.assertIn("proactive_sent", stats)

        asyncio.run(scenario())

    def test_c1_stopped_event_skips_direct_fallback(self):
        async def scenario():
            (
                plugin_main,
                stub,
                stages_calls,
                direct_calls,
                history_calls,
                stats,
                unanswered,
            ) = self._build_proactive_stub(
                agent_sent=False, stage_sent=False, event_stopped=True
            )
            ok = await plugin_main.HumanizerPlugin._proactive_chat(
                stub, "qq_main:FriendMessage:10001"
            )
            self.assertFalse(ok)
            self.assertEqual(len(stages_calls), 1)
            self.assertEqual(direct_calls, [], "插件 stop_event 后不得走直发兜底绕过")
            self.assertEqual(history_calls, [])

        asyncio.run(scenario())

    def test_c2_lightweight_path_blocks_role_err_short_text(self):
        async def scenario():
            err_resp = SimpleNamespace(
                role="err",
                completion_text="模型暂时不可用",
            )
            (
                plugin_main,
                stub,
                stages_calls,
                direct_calls,
                history_calls,
                stats,
                unanswered,
            ) = self._build_proactive_stub(light_resp=err_resp)
            ok = await plugin_main.HumanizerPlugin._proactive_chat(
                stub, "qq_main:FriendMessage:10001"
            )
            self.assertFalse(ok)
            self.assertEqual(direct_calls, [], "role=err 响应不得发给用户")
            self.assertIn("proactive_model_error", stats)
            self.assertIn("proactive_failed", stats)

        asyncio.run(scenario())


# ---------------------------------------------------------------------------
# F-1: _flush_time_state 落盘 lang_profile + terminate 先停全部任务再终局落盘
# ---------------------------------------------------------------------------


class TestF1FlushAndTerminateOrder(unittest.TestCase):
    def test_flush_time_state_writes_lang_profile(self):
        import main as plugin_main

        with tempfile.TemporaryDirectory() as tmpdir:
            lang_path = Path(tmpdir) / "lang_profile.json"
            lm = LangMirrorState(store_path=lang_path)
            lm.observe("qq_main:FriendMessage:10001", "哈哈哈哈真的假的呀")

            stub = SimpleNamespace(
                _time_store=None,
                _persona_store=None,
                _lang_store_path=lang_path,
                _lang_mirror=lm,
                _lang_dirty=True,
            )
            plugin_main.HumanizerPlugin._flush_time_state(stub)
            self.assertTrue(lang_path.exists())
            data = json.loads(lang_path.read_text(encoding="utf-8"))
            self.assertEqual(data["version"], 1)
            self.assertIn("qq_main:FriendMessage:10001", data["profiles"])
            self.assertFalse(stub._lang_dirty)

    def test_terminate_cancels_all_tasks_before_final_flush(self):
        tree = _parse_main_ast()
        fn = _find_func(tree, "terminate")
        self.assertIsNotNone(fn)

        def _line_of_call(attr_name):
            lines = [
                n.lineno
                for n in ast.walk(fn)
                if isinstance(n, ast.Call)
                and isinstance(n.func, ast.Attribute)
                and n.func.attr == attr_name
            ]
            self.assertTrue(lines, f"terminate() 缺少调用: {attr_name}")
            return min(lines)

        close_ln = _line_of_call("close")
        cancel_all_ln = _line_of_call("cancel_all")
        kb_shutdown_ln = _line_of_call("shutdown")
        save_proactive_ln = _line_of_call("_save_proactive_state")
        save_stats_ln = _line_of_call("_save_stats")
        flush_time_ln = _line_of_call("_flush_time_state")

        self.assertLess(close_ln, cancel_all_ln)
        self.assertLess(kb_shutdown_ln, save_proactive_ln)
        self.assertLess(cancel_all_ln, save_proactive_ln)
        self.assertLess(cancel_all_ln, save_stats_ln)
        self.assertLess(cancel_all_ln, flush_time_ln)


if __name__ == "__main__":
    unittest.main()
