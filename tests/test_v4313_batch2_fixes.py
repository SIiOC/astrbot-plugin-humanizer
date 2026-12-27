# -*- coding: utf-8 -*-
"""v4.3.13 第二批审查修复回归测试（覆盖 15 项 P1：A-1~A-6、B-1~B-6、C-4、D-1、D-3）。

全部使用合成 ID / 合成文本，不包含任何个人隐私数据。
"""

import asyncio
import json
import os
import sys
import tempfile
import time
import types
import unittest
from datetime import datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace
from unittest import mock

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

import main as plugin_main
from humanizer_core.llm_target import parse_configured_target
from humanizer_core.typing_presence import TypingPresence
from services.kb_service import KBPorts, KBService
from services.lang_service import LangMirrorState
from services.proactive_state import ProactiveState


def _cn_dt(hour: int, minute: int = 0) -> datetime:
    return datetime(2026, 6, 15, hour, minute, tzinfo=timezone(timedelta(hours=8)))


# ---------------------------------------------------------------------------
# A-1 ~ A-6: 注入、规则与时间感知
# ---------------------------------------------------------------------------


class TestDomainAFixes(unittest.TestCase):
    def test_a1_track_activity_decouples_emotion_and_lang_from_allowlist_and_group(self):
        async def scenario():
            proactive_noted = []
            emotion_saved = {}
            lm = LangMirrorState()

            stub = SimpleNamespace(
                _p=lambda key, default=None: {
                    "proactive_track_groups": False,
                    "proactive_session_allowlist": "qq_main:FriendMessage:99999",
                }.get(key, default),
                _p_int=lambda key, default=0: default,
                _time=lambda key, default=None: default,
                _emo=lambda key, default=None: default,
                _emo_f=lambda key, default=0.0: float(default),
                _emo_num=lambda key, default=0.0: float(default),
                _emo_flag=lambda key, default=False: bool(default),
                _effective_emotion_mode=lambda: "balanced",
                _is_group_event=lambda ev, umo: "GroupMessage" in umo,
                _has_user_message_content=plugin_main.HumanizerPlugin._has_user_message_content,
                _remember_event_self_id=lambda umo, ev: None,
                _proactive_state=SimpleNamespace(
                    note_user_message=lambda umo, ts: proactive_noted.append(umo)
                ),
                _state_dirty=False,
                _prev_seen={},
                _last_seen={},
                _user_last_ts={},
                _ai_last_ts={},
                _emotion_state=lambda umo: {
                    "mood": -0.6,
                    "ts": time.time(),
                },
                _set_emotion_state=lambda umo, st: emotion_saved.__setitem__(umo, st),
                _lang_mirror=lm,
                _lang_dirty=False,
            )
            stub._time_snapshot = types.MethodType(
                plugin_main.HumanizerPlugin._time_snapshot, stub
            )

            # 1) 不在白名单的私聊：不进 ProactiveState，但更新情绪和语言趋同
            ev_private = SimpleNamespace(
                unified_msg_origin="qq_main:FriendMessage:10001",
                message_str="哈哈哈哈好耶别生气啦",
                message_obj=SimpleNamespace(message=[object()], raw_message={}),
                get_platform_name=lambda: "aiocqhttp",
            )
            await plugin_main.HumanizerPlugin._track_activity(stub, ev_private)
            self.assertEqual(proactive_noted, [])
            self.assertIn("qq_main:FriendMessage:10001", emotion_saved)
            self.assertIn("qq_main:FriendMessage:10001", lm.profiles)

            # 2) 未开启群追踪的群聊：不进 ProactiveState，但仍更新情绪和语言趋同
            ev_group = SimpleNamespace(
                unified_msg_origin="qq_main:GroupMessage:20001",
                message_str="哈哈哈哈这个太好笑了",
                message_obj=SimpleNamespace(message=[object()], raw_message={}),
                get_platform_name=lambda: "aiocqhttp",
            )
            await plugin_main.HumanizerPlugin._track_activity(stub, ev_group)
            self.assertEqual(proactive_noted, [])
            self.assertIn("qq_main:GroupMessage:20001", emotion_saved)
            self.assertIn("qq_main:GroupMessage:20001", lm.profiles)

        asyncio.run(scenario())

    def _build_time_stub(self, cfg_overrides=None):
        cfg = {
            ("time", "enable_gap"): True,
            ("time", "include_wall_clock"): True,
            ("time", "rhythm_enable"): True,
            ("time", "continuity_inject"): True,
            ("time", "include_calendar"): True,
            ("time", "include_first_seen"): False,
            ("time", "include_last_chat"): False,
            ("time", "gap_threshold_minutes"): 30,
            ("time", "gap_granularity"): "mixed",
            ("time", "rhythm_hot_ratio"): 0.2,
            ("time", "rhythm_cold_ratio"): 0.667,
            ("life", "enable_life"): True,
            ("life", "enable_llm_timeline"): False,
            ("life", "schedule"): "08:00 上午写代码\n12:00 午饭时间\n18:00 晚上放松",
            ("life", "fallback_doing"): "发呆",
            ("life", "mood_enabled"): False,
            ("proactive", "proactive_track_groups"): False,
            ("proactive", "silence_after_minutes"): 45,
        }
        if cfg_overrides:
            cfg.update(cfg_overrides)

        stub = SimpleNamespace(
            _prev_seen={},
            _last_seen={},
            _first_seen={},
            _user_last_ts={},
            _prev_user_last_ts={},
            _ai_last_ts={},
            _calendar_cache={},
            _time_dirty=False,
            _time=lambda k, d=None: cfg.get(("time", k), d),
            _time_flag=lambda k, d=False: bool(cfg.get(("time", k), d)),
            _life=lambda k, d=None: cfg.get(("life", k), d),
            _p=lambda k, d=None: cfg.get(("proactive", k), d),
            _p_int=lambda k, d=0: int(cfg.get(("proactive", k), d)),
            _framework_injects_datetime=lambda umo="": False,
            _is_group_event=lambda ev, umo: "GroupMessage" in umo,
        )
        for name in (
            "_time_snapshot",
            "_time_context_block",
            "_gap_for_req",
            "_calendar_line_cached",
            "_life_state_text",
            "_life_block",
            "_life_activity_text",
            "_track_time_activity",
        ):
            setattr(
                stub,
                name,
                types.MethodType(getattr(plugin_main.HumanizerPlugin, name), stub),
            )
        stub._has_user_message_content = (
            plugin_main.HumanizerPlugin._has_user_message_content
        )
        return stub

    def test_a2_group_chat_does_not_receive_cold_rhythm(self):
        stub = self._build_time_stub()
        ev_group = SimpleNamespace(
            unified_msg_origin="qq_main:GroupMessage:20001",
            get_platform_name=lambda: "aiocqhttp",
        )
        block = stub._time_context_block(ev_group)
        self.assertIn("<time_context>", block)
        self.assertNotIn("轻描淡写", block)
        self.assertNotIn("别热情过头", block)

    def test_a3_independent_gates_and_no_double_heading(self):
        # 1) enable_life=False 且热聊无 gap：仍保留节奏/历法等独立块
        stub1 = self._build_time_stub({("life", "enable_life"): False})
        umo = "qq_main:FriendMessage:10001"
        stub1._prev_seen[umo] = time.time() - 60  # 热聊，gap_text 为空
        ev = SimpleNamespace(
            unified_msg_origin=umo,
            get_platform_name=lambda: "aiocqhttp",
        )
        block1 = stub1._time_context_block(ev)
        self.assertIn("<time_context>", block1)
        self.assertNotIn("当前时间：", block1)

        # 2) enable_gap=False 且 enable_life=True：不拼出双标题，且无冗余墙钟行
        stub2 = self._build_time_stub({("time", "enable_gap"): False})
        block2 = stub2._time_context_block(ev)
        self.assertIn("<time_context>", block2)
        self.assertNotIn("当前时间：", block2)
        self.assertIn("你自己当前状态：", block2)
        self.assertNotIn("【你的当前状态】", block2)

    def test_a4_life_block_uses_now_cn_timezone(self):
        stub = self._build_time_stub({("time", "enable_gap"): False})
        with mock.patch.object(plugin_main, "now_cn", return_value=_cn_dt(20, 30)):
            compact_text = stub._life_block(compact=True)
            full_text = stub._life_block(compact=False)
        self.assertIn("晚上放松", compact_text)
        self.assertIn("晚上放松", full_text)
        self.assertIn("20:30", full_text)

    def test_a5_include_last_chat_uses_prev_user_ts_in_normal_turn(self):
        async def scenario():
            stub = self._build_time_stub({("time", "include_last_chat"): True})
            umo = "qq_main:FriendMessage:10001"
            now = time.time()
            # 3 小时前用户和 bot 各说过一次话
            stub._last_seen[umo] = now - 3 * 3600
            stub._user_last_ts[umo] = now - 3 * 3600
            stub._ai_last_ts[umo] = now - 3 * 3600 + 60

            ev = SimpleNamespace(
                unified_msg_origin=umo,
                message_str="我回来啦",
                message_obj=SimpleNamespace(message=[object()], raw_message={}),
                get_platform_name=lambda: "aiocqhttp",
            )
            await stub._track_time_activity(ev)
            block = stub._time_context_block(ev)
            self.assertIn("对方最后发言", block)
            self.assertIn("小时", block, "普通对话应展示用户此前的真实沉默时长而非恒显示刚刚")
            self.assertNotIn("对方最后发言刚刚", block)

            # cron 主动轮则读最新 _user_last_ts
            stub._user_last_ts[umo] = now - 5 * 3600 - 120
            cron_ev = SimpleNamespace(
                unified_msg_origin=umo,
                get_platform_name=lambda: "cron",
            )
            cron_block = stub._time_context_block(cron_ev)
            self.assertIn("5 小时", cron_block)

        asyncio.run(scenario())

    def test_a6_rules_apply_preserves_severity(self):
        stub = SimpleNamespace(
            _humaneness_rules=[],
            _rules_path=None,
        )
        ok1, err1 = plugin_main.HumanizerPlugin._rules_apply(
            stub,
            "add",
            {
                "name": "测试高危规则",
                "type": "inject",
                "content": "不要说官腔",
                "severity": "S1",
            },
        )
        self.assertTrue(ok1, err1)
        self.assertEqual(stub._humaneness_rules[0]["severity"], "S1")

        ok2, err2 = plugin_main.HumanizerPlugin._rules_apply(
            stub,
            "add",
            {
                "name": "测试风味规则",
                "type": "inject",
                "content": "少用省略号",
                "severity": "S3",
            },
        )
        self.assertTrue(ok2, err2)
        self.assertEqual(stub._humaneness_rules[1]["severity"], "S3")


# ---------------------------------------------------------------------------
# B-1 ~ B-6: 风格与知识库
# ---------------------------------------------------------------------------


class TestDomainBFixes(unittest.TestCase):
    def test_b1_auto_extract_on_upload_triggers_only_for_real_new_files(self):
        async def scenario():
            built = []
            with tempfile.TemporaryDirectory() as tmpdir:
                upload_dir = Path(tmpdir) / "files"
                upload_dir.mkdir(parents=True)
                good_file = upload_dir / "sample.txt"
                good_file.write_text("你好呀\n今天天气不错\n吃午饭了吗\n晚上去散步\n", encoding="utf-8")
                user_pool = Path(tmpdir) / "user_corpus.jsonl"
                state_path = Path(tmpdir) / "style_state.json"

                cfg = {
                    "custom_corpus_files": ["files/sample.txt", "files/missing.txt"],
                    "auto_extract_on_upload": True,
                    "rebuild_style": False,
                    "create_kb": False,
                    "enable_retrieval": False,
                }

                async def fake_build_profile(name, n=50, reply_to=None):
                    built.append(name)

                stub = SimpleNamespace(
                    _cfg=lambda k, d=None: cfg.get(k, d),
                    _set_cfg=lambda k, v: cfg.__setitem__(k, v),
                    _user_corpus_path=str(user_pool),
                    _state_style_path=str(state_path),
                    _imported_files=set(),
                    _style_upload_dirs=[tmpdir],
                    _build_profile=fake_build_profile,
                    _maybe_auto_build_default=lambda: asyncio.sleep(0),
                    _kb_ready={},
                )
                stub._save_style_state = types.MethodType(
                    plugin_main.HumanizerPlugin._save_style_state, stub
                )
                stub._is_within_dir = plugin_main.HumanizerPlugin._is_within_dir
                stub._load_custom_corpus_files = types.MethodType(
                    plugin_main.HumanizerPlugin._load_custom_corpus_files, stub
                )
                stub._maybe_extract_from_config = types.MethodType(
                    plugin_main.HumanizerPlugin._maybe_extract_from_config, stub
                )

                with mock.patch(
                    "astrbot.core.utils.astrbot_path.get_astrbot_plugin_data_path",
                    side_effect=RuntimeError("use preset dirs"),
                ):
                    # 模拟 _style_upload_dirs 已就位（绕过真实 plugin_data 路径）
                    orig_load = stub._load_custom_corpus_files

                    async def load_with_tmp():
                        stub._style_upload_dirs = [tmpdir]
                        # 直接让 get_astrbot_plugin_data_path 返回 tmpdir 的父目录
                        return await orig_load()

                # 用真实 _startup_tasks + patch get_astrbot_plugin_data_path 到 tmpdir
                plugin_data_root = Path(tmpdir) / "plugin_data"
                mine_dir = plugin_data_root / "astrbot_plugin_wanna_be_human"
                (mine_dir / "files").mkdir(parents=True)
                (mine_dir / "files" / "sample.txt").write_text(
                    "你好呀\n今天天气不错\n吃午饭了吗\n晚上去散步\n", encoding="utf-8"
                )
                with mock.patch(
                    "astrbot.core.utils.astrbot_path.get_astrbot_plugin_data_path",
                    return_value=str(plugin_data_root),
                ):
                    # 第一次启动：sample.txt 实际新导入 → 触发自动提炼「我的风格」
                    await plugin_main.HumanizerPlugin._startup_tasks(stub)
                    self.assertEqual(built, ["我的风格"])
                    # 第二次启动：sample.txt 已导入，missing.txt 不存在 → 不得反复提炼
                    await plugin_main.HumanizerPlugin._startup_tasks(stub)
                    self.assertEqual(built, ["我的风格"])

        asyncio.run(scenario())

    def test_b2_parse_configured_target_supports_provider_id_without_slash(self):
        provider = SimpleNamespace(get_model=lambda: "gpt-4o-mini")
        ctx = SimpleNamespace(
            get_provider_by_id=lambda pid: provider if pid == "my_custom_openai" else None
        )
        self.assertEqual(
            parse_configured_target(ctx, "my_custom_openai"),
            ("my_custom_openai", "gpt-4o-mini"),
        )
        # 找不到时仍按裸模型名回退
        self.assertEqual(
            parse_configured_target(ctx, "deepseek-chat"),
            (None, "deepseek-chat"),
        )

    def test_b3_maybe_auto_build_default_respects_autofallback_false(self):
        async def scenario():
            with tempfile.TemporaryDirectory() as tmpdir:
                styles_dir = Path(tmpdir) / "styles"
                styles_dir.mkdir()
                (styles_dir / "demo.json").write_text(
                    json.dumps({"name": "默认风格", "persona": "test"}), encoding="utf-8"
                )
                cfg = {
                    "auto_build_default": True,
                    "active_style": "",
                    "active_style_autofallback": False,
                }
                saved = []

                async def save_async():
                    saved.append(dict(cfg))

                stub = SimpleNamespace(
                    _auto_built=False,
                    _styles_dir=str(styles_dir),
                    _corpora_dir=tmpdir,
                    _user_corpus_path=str(Path(tmpdir) / "user.jsonl"),
                    _cfg=lambda k, d=None: cfg.get(k, d),
                    _set_cfg=lambda k, v: cfg.__setitem__(k, v),
                    config=SimpleNamespace(save_config_async=save_async),
                    _inject_schema_options=lambda: None,
                )
                await plugin_main.HumanizerPlugin._maybe_auto_build_default(stub)
                self.assertEqual(cfg["active_style"], "")
                self.assertEqual(saved, [])

        asyncio.run(scenario())

    def test_b4_style_import_preserves_single_line_json_with_spaces(self):
        async def scenario():
            with tempfile.TemporaryDirectory() as tmpdir:
                user_pool = Path(tmpdir) / "user_corpus.jsonl"
                sent = []

                class _Ev:
                    async def send(self, chain):
                        sent.append("".join(getattr(c, "text", "") for c in chain.chain))

                stub = SimpleNamespace(
                    _user_corpus_path=str(user_pool),
                    _resolve_allowed_corpus_path=lambda body: "",
                    _invalidate_kb_index=lambda: None,
                )

                # 单行含空格 JSON 数组
                arg1 = '[{"user": "你好 呀", "assistant": "嗯 嗯 今天 不错"}]'
                await plugin_main.HumanizerPlugin.style_import(stub, _Ev(), arg1)
                self.assertTrue(any("已导入 1 对" in s for s in sent), sent)

                # 旧式 `<风格名> <单行含空格 JSON 数组>`
                sent.clear()
                arg2 = '我的风格 [{"user": "晚饭 吃 什么", "assistant": "去 吃 面 吧"}]'
                await plugin_main.HumanizerPlugin.style_import(stub, _Ev(), arg2)
                self.assertTrue(any("已导入 1 对" in s for s in sent), sent)

        asyncio.run(scenario())

    def test_b5_resolve_allowed_corpus_path_and_colleague_path_guard(self):
        async def scenario():
            with tempfile.TemporaryDirectory() as tmpdir:
                allow_dir = Path(tmpdir) / "allowed"
                outside_dir = Path(tmpdir) / "outside"
                (allow_dir / "files").mkdir(parents=True)
                outside_dir.mkdir(parents=True)
                inside_file = allow_dir / "files" / "persona.md"
                inside_file.write_text("# 人物设定\n说话简短自然，喜欢猫。", encoding="utf-8")
                outside_file = outside_dir / "secret.md"
                outside_file.write_text("SECRET_SHOULD_NOT_BE_READ", encoding="utf-8")

                stub = SimpleNamespace(
                    _style_upload_dirs=[str(allow_dir)],
                    _user_corpus_path=str(allow_dir / "user_corpus.jsonl"),
                    _colleague_allow_dirs=lambda: [str(allow_dir)],
                )
                stub._is_within_dir = plugin_main.HumanizerPlugin._is_within_dir
                stub._looks_like_file_path = plugin_main.HumanizerPlugin._looks_like_file_path
                stub._read_capped = plugin_main.HumanizerPlugin._read_capped
                stub._resolve_allowed_corpus_path = types.MethodType(
                    plugin_main.HumanizerPlugin._resolve_allowed_corpus_path, stub
                )

                # 1) 允许目录内的绝对路径 → 放行
                abs_res = stub._resolve_allowed_corpus_path(str(inside_file))
                self.assertEqual(os.path.realpath(abs_res), os.path.realpath(str(inside_file)))

                # 2) 允许目录内的相对路径（files/persona.md）→ 放行
                rel_res = stub._resolve_allowed_corpus_path("files/persona.md")
                self.assertEqual(os.path.realpath(rel_res), os.path.realpath(str(inside_file)))

                # 3) 越界绝对路径 → 拒绝，且 colleague 导入不把路径字面量当正文
                self.assertEqual(stub._resolve_allowed_corpus_path(str(outside_file)), "")
                p_text, m_text = await plugin_main.HumanizerPlugin._load_colleague_input(
                    stub, str(outside_file)
                )
                self.assertEqual((p_text, m_text), ("", ""))

                # 4) 合法绝对路径通过 colleague 导入成功读取内容
                p_ok, m_ok = await plugin_main.HumanizerPlugin._load_colleague_input(
                    stub, str(inside_file)
                )
                self.assertIn("说话简短自然", p_ok)
                self.assertEqual(m_ok, "")

        asyncio.run(scenario())

    def test_b6_kb_service_cleans_emptied_user_group_and_guards_rerank_rollback(self):
        class _FakeDoc:
            def __init__(self, doc_name, doc_id):
                self.doc_name = doc_name
                self.doc_id = doc_id

        class _FakeKb:
            def __init__(self, kb_name, rerank_id="rr-old"):
                self.kb = SimpleNamespace(
                    kb_id="kb-1",
                    kb_name=kb_name,
                    description="desc",
                    rerank_provider_id=rerank_id,
                )
                self.docs = []
                self.deletes = []
                self.uploads = []

            async def list_documents(self, offset=0, limit=100):
                return list(self.docs[offset : offset + limit])

            async def delete_document(self, doc_id):
                self.deletes.append(doc_id)
                self.docs = [d for d in self.docs if d.doc_id != doc_id]

            async def upload_document(self, **kwargs):
                self.uploads.append(kwargs)

        class _FakeManager:
            def __init__(self, kb):
                self.kb = kb

            async def get_kb_by_name(self, name):
                return self.kb

            async def create_kb(self, *args, **kwargs):
                return self.kb

            async def update_kb(self, *args, **kwargs):
                # 模拟框架回滚（返回 None）
                return None

        kb_name = "human_style_demo"
        kb = _FakeKb(kb_name, rerank_id="rr-old")
        kb.docs = [
            _FakeDoc(f"{kb_name}__内置_0.txt", "d-b0"),
            _FakeDoc(f"{kb_name}__用户_0.txt", "d-u0"),
        ]
        # 用户语料池已被清空（只剩 builtin）
        rows = [{"source": "builtin", "content": "内置语料一"}]
        cfg = {
            "create_kb": True,
            "enable_retrieval": True,
            "rerank_provider_id": "rr-new",
        }
        ports = KBPorts(
            config_getter=lambda k, d=None: cfg.get(k, d),
            kb_manager=_FakeManager(kb),
            embedding_provider_resolver=lambda: "emb-1",
            effective_corpus_rows=lambda: rows,
            kb_description=lambda style, r: "desc",
            fingerprint_calculator=lambda *a, **kw: "fp-after-clear",
            upload_group_size=200,
        )
        svc = KBService(ports)
        svc.index_state[kb_name] = {"fingerprint": "fp-before-clear"}
        svc.generations[kb_name] = 1
        asyncio.run(svc.sync_job(kb_name, "demo", generation=1))

        # 1) 旧 __用户_0.txt 必须被删除
        self.assertIn("d-u0", kb.deletes)
        # 2) update_kb 回滚时不得伪写 rerank_applied="rr-new"
        self.assertNotEqual(svc.rerank_applied.get(kb_name), "rr-new")


# ---------------------------------------------------------------------------
# C-4, D-1, D-3: 主动状态自愈、TypingPresence 默认 aiocqhttp、流式补记
# ---------------------------------------------------------------------------


class TestDomainCDFixes(unittest.TestCase):
    def test_c4_proactive_state_persists_umo_self_ids_and_non_text_resets_unanswered(self):
        with tempfile.TemporaryDirectory() as tmpdir:
            state_path = Path(tmpdir) / "proactive_state.json"
            st = ProactiveState(state_file=state_path, clock=lambda: 1000.0)
            st.umo_self_ids["qq_main:FriendMessage:10001"] = "888001"
            self.assertTrue(st.save())

            st2 = ProactiveState(state_file=state_path, clock=lambda: 1010.0)
            st2.load()
            self.assertEqual(
                st2.umo_self_ids.get("qq_main:FriendMessage:10001"), "888001"
            )

        # 纯图片消息（message_str="" 但 message 非空）也应重置 unanswered
        async def scenario():
            noted = []
            stub = SimpleNamespace(
                _p=lambda k, d=None: False if k == "proactive_track_groups" else "",
                _emo=lambda k, d=None: False if k == "emotion_enable" else d,
                _is_group_event=lambda ev, umo: False,
                _has_user_message_content=plugin_main.HumanizerPlugin._has_user_message_content,
                _remember_event_self_id=lambda umo, ev: None,
                _proactive_state=SimpleNamespace(
                    note_user_message=lambda umo, ts: noted.append(umo)
                ),
                _state_dirty=False,
                _lang_mirror=LangMirrorState(),
                _lang_dirty=False,
            )
            img_ev = SimpleNamespace(
                unified_msg_origin="qq_main:FriendMessage:10001",
                message_str="",
                message_obj=SimpleNamespace(
                    message=[SimpleNamespace(url="https://example.invalid/pic.png")],
                    raw_message={"post_type": "message"},
                ),
                get_platform_name=lambda: "aiocqhttp",
            )
            await plugin_main.HumanizerPlugin._track_activity(stub, img_ev)
            self.assertEqual(noted, ["qq_main:FriendMessage:10001"])

            # 空 notice 事件仍被过滤
            notice_ev = SimpleNamespace(
                unified_msg_origin="qq_main:FriendMessage:10001",
                message_str="",
                message_obj=SimpleNamespace(
                    message=[],
                    raw_message={"post_type": "notice", "notice_type": "friend_recall"},
                ),
                get_platform_name=lambda: "aiocqhttp",
            )
            noted.clear()
            await plugin_main.HumanizerPlugin._track_activity(stub, notice_ev)
            self.assertEqual(noted, [])

        asyncio.run(scenario())

    def test_d1_typing_presence_allows_default_aiocqhttp_and_skips_known_bridges(self):
        bot = SimpleNamespace(call_action=lambda *a, **kw: None)

        def _ev(pid):
            return SimpleNamespace(
                get_platform_name=lambda: "aiocqhttp",
                is_private_chat=lambda: True,
                get_platform_id=lambda: pid,
                get_sender_id=lambda: "10001",
                get_self_id=lambda: "20001",
                bot=bot,
            )

        for allowed_pid in ("aiocqhttp", "aiocqhttp_default", "onebot", "main", "qq_main", "napcat_1"):
            self.assertIsNotNone(
                TypingPresence.resolve_target(_ev(allowed_pid)),
                f"{allowed_pid!r} 应允许探测 set_input_status",
            )
        for blocked_pid in ("douyin_onebot", "wechat_bridge", "telegram_relay"):
            self.assertIsNone(
                TypingPresence.resolve_target(_ev(blocked_pid)),
                f"{blocked_pid!r} 应被已知非 QQ 桥接黑名单跳过",
            )

    def test_d3_streaming_records_bot_time_and_stops_typing(self):
        async def scenario():
            stopped_umos = []

            async def stop_for(umo):
                stopped_umos.append(umo)

            stub = SimpleNamespace(
                _streaming_output_enabled=lambda ev: True,
                _p=lambda k, d=None: False,
                _is_group_event=lambda ev, umo: False,
                _last_seen={},
                _ai_last_ts={},
                _time_dirty=False,
                _typing_presence=SimpleNamespace(stop_for=stop_for),
                _cfg=lambda k, d=None: False,
                _h=lambda k, d=None: False,
                _qc_rules_pass=lambda text: asyncio.sleep(0),
            )
            ev = SimpleNamespace(
                unified_msg_origin="qq_main:FriendMessage:10001",
                get_platform_name=lambda: "aiocqhttp",
                set_extra=lambda k, v: None,
            )
            resp = SimpleNamespace(completion_text="流式回复内容测试")

            await plugin_main.HumanizerPlugin._on_bot_response(stub, ev, resp)
            self.assertIn("qq_main:FriendMessage:10001", stub._ai_last_ts)
            self.assertTrue(stub._time_dirty)

            await plugin_main.HumanizerPlugin.humanize_response(stub, ev, resp)
            self.assertEqual(stopped_umos, ["qq_main:FriendMessage:10001"])

        asyncio.run(scenario())


if __name__ == "__main__":
    unittest.main()
