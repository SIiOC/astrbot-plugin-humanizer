# -*- coding: utf-8 -*-
"""v4.4.1 逐功能深度审查修复回归测试（覆盖全部 P0 / P1 与核心 P2）。"""

from __future__ import annotations

import asyncio
import unittest
from pathlib import Path
from types import SimpleNamespace

from humanizer_core.emotion import parse_thresholds_days
from humanizer_core.humaneness_rules import BUILTIN_RULES, qc_violations
from humanizer_core.inject_pipeline import InjectorSpec, validate_injectors
from humanizer_core.lang_mirror import build_lang_mirror_text
from humanizer_core.proactive import next_active_start, next_quiet_end
from humanizer_core.retrieval_plan import is_trivial_filler_query
from humanizer_core.rules_en import clean_en
from humanizer_core.rules_zh import clean_zh
from humanizer_core.time_flow import now_cn
from services.kb_service import KBPorts, KBService
from services.life_timeline import life_block
from services.proactive_state import ProactiveState
from style_core.inject import build_style_section, demote_head_ellipsis
from style_core.retrieve import extract_section_examples
from web_api import _parse_conversation_history

_ROOT = Path(__file__).resolve().parent.parent


class TestCleanupRulesFixes(unittest.TestCase):
    def test_rules_zh_preserves_normal_ni_hao_and_peng_you_phrases(self):
        for s in (
            "你好可爱呀",
            "你好棒啊",
            "你好久没来了",
            "朋友今天请我吃饭",
            "用户体验不错",
        ):
            with self.subTest(s=s):
                self.assertEqual(clean_zh(s), s)
        # 真正的客服式问候仍应剥离
        self.assertEqual(clean_zh("你好！今天想聊点什么？"), "今天想聊点什么？")
        self.assertEqual(clean_zh("尊敬的用户，很高兴为您服务，这里有答案"), "这里有答案")

    def test_rules_zh_empty_fallback_returns_original(self):
        self.assertEqual(clean_zh("好问题！"), "好问题！")

    def test_rules_en_preserves_look_at_and_unimportantly(self):
        self.assertEqual(clean_en("Look at this photo."), "Look at this photo.")
        self.assertEqual(clean_en("Look how nice this is."), "Look how nice this is.")
        self.assertEqual(clean_en("Look, we should leave now."), "we should leave now.")
        self.assertEqual(clean_en("It is unimportantly small."), "It is unimportantly small.")
        self.assertEqual(clean_en("Look, "), "Look, ")

    def test_qc_support_tone_matches_dui_nin_and_gei_ni(self):
        rule = next(r for r in BUILTIN_RULES if r["id"] == "builtin-qc-support-tone")
        self.assertTrue(qc_violations("希望这对您有帮助", [rule]))
        self.assertTrue(qc_violations("希望这给你有帮助", [rule]))


class TestLangMirrorAndInjectFixes(unittest.TestCase):
    def test_lang_mirror_filters_min_freq_before_topk(self):
        profile = {
            "msg_count": 40,
            "avg_len": 12.0,
            "punct_counts": {"none": 30},
            "particle_freq": {},
            # 四个低频 4 字短语得分 2*4=8 高于高频 2 字短语 3*2=6；
            # 必须先过滤 v>=3 再切 topk，否则有效高频短语会被挤掉。
            "phrase_freq": {
                "低频四字甲": 2,
                "低频四字乙": 2,
                "低频四字丙": 2,
                "确实": 3,
                "笑死": 3,
            },
        }
        out = build_lang_mirror_text(profile, min_msgs=30, topk=2)
        self.assertIn("确实", out)
        self.assertIn("笑死", out)

    def test_style_inject_mixed_ellipsis_and_empty_items(self):
        self.assertEqual(demote_head_ellipsis("...……你好"), "你好")
        section = build_style_section(
            {
                "name": "测试风格",
                "persona": "随和",
                "emotion_expressions": ["「……？」", "开心时会说太好了"],
                "sentence_patterns": ["「……！」", "偏短句"],
            }
        )
        self.assertNotIn("情绪表达：；", section)
        self.assertNotIn("句式：；", section)
        self.assertIn("开心时会说太好了", section)

    def test_validate_injectors_rejects_self_dependency(self):
        bad = (
            InjectorSpec(
                name="self_dep",
                label="自依赖",
                priority=10,
                placement="system",
                handler="_produce_self_dep",
                record_key="time",
                depends_on=("self_dep",),
            ),
        )
        problems = validate_injectors(bad)
        self.assertTrue(any("depends_on_forward:self_dep:self_dep" in p for p in problems))


class TestRetrievalAndKbFixes(unittest.TestCase):
    def test_trivial_filler_preserves_questions_and_catches_hehehe(self):
        self.assertFalse(is_trivial_filler_query("可以？"))
        self.assertFalse(is_trivial_filler_query("对?"))
        self.assertFalse(is_trivial_filler_query("1.1.1"))
        self.assertTrue(is_trivial_filler_query("呵呵呵"))
        self.assertTrue(is_trivial_filler_query("66"))

    def test_extract_section_examples_parses_bullet_lines(self):
        sec = "【相似语境示例】\n- 第一句示例\n- 第二句示例\n【/示例】"
        self.assertEqual(extract_section_examples(sec), ["第一句示例", "第二句示例"])

    def test_kb_forget_forces_rebuild_even_when_batch_count_matches(self):
        deleted = []
        uploaded = []

        class _FakeKb:
            kb = SimpleNamespace(kb_id="id1", description="desc", rerank_provider_id=None)

            async def list_documents(self, offset=0, limit=100):
                return [SimpleNamespace(doc_id="d1", doc_name="kb_s__内置_0")] if offset == 0 else []

            async def delete_document(self, doc_id):
                deleted.append(doc_id)

            async def upload_document(self, **kw):
                uploaded.append(kw.get("file_name", ""))

        fake_kb = _FakeKb()

        class _FakeMgr:
            async def get_kb_by_name(self, name):
                return fake_kb

            async def create_kb(self, *a, **kw):
                return fake_kb

            async def get_kb(self, kb_id):
                return fake_kb

        svc = KBService(
            ports=KBPorts(
                kb_manager=_FakeMgr(),
                config_getter=lambda k, d=None: True if k == "create_kb" else d,
                embedding_provider_resolver=lambda: "emb1",
                configured_rerank=lambda: "",
                effective_corpus_rows=lambda: [{"source": "builtin", "content": "新语料一句"}],
                kb_description=lambda s, r: "desc",
                persist_index_state=lambda st: None,
                initial_ready={"kb_s": True},
                initial_index_state={"kb_s": {"fingerprint": "old_fp"}},
            )
        )
        svc.forget("kb_s")
        asyncio.run(svc.sync_job("kb_s", "s", generation=0))
        self.assertEqual(deleted, ["d1"], "forget() 后强制重建必须删旧文档而不是认领")
        self.assertTrue(uploaded, "forget() 后强制重建必须重新上传语料")


class TestProactiveTimeEmotionFixes(unittest.TestCase):
    def test_next_quiet_end_and_active_start_accept_tz_aware_now_cn(self):
        now = now_cn()
        q = next_quiet_end(now, "00:00-23:59")
        a = next_active_start(now, "09:00-23:00")
        self.assertIsNotNone(q)
        self.assertEqual(q.tzinfo, now.tzinfo)
        self.assertIsNotNone(a)
        self.assertEqual(a.tzinfo, now.tzinfo)

    def test_life_block_respects_enable_life_false(self):
        fake = SimpleNamespace(
            _time_flag=lambda k, d=True: False if k == "enable_life" else d,
            _life=lambda k, d=None: "08:00 吃饭" if k == "schedule" else d,
            _time=lambda k, d=None: d,
        )
        self.assertEqual(life_block(fake), "")

    def test_parse_thresholds_days_accepts_sequence(self):
        self.assertEqual(parse_thresholds_days((2, 5, 10)), (2.0, 5.0, 10.0))
        self.assertEqual(parse_thresholds_days([1, 4, 8]), (1.0, 4.0, 8.0))

    def test_proactive_state_prunes_umo_self_ids_and_caps_followup_with_global_max(self):
        cfg = {
            "proactive_followup_enable": True,
            "proactive_followup_max_unanswered": 5,
            "proactive_max_unanswered": 2,
            "proactive_followup_prob": 1.0,
        }
        st = ProactiveState(
            config_getter=lambda k, d=None: cfg.get(k, d),
            emotion_config_getter=lambda k, d=None: d,
            clock=lambda: 100000.0,
        )
        st.unanswered["u1"] = 2
        self.assertFalse(st.arm_followup("u1", 0, False))
        self.assertNotIn("u1", st.followups)

        st.last_user_ts["old"] = 1.0
        st.triggers["old"] = 2.0
        st.umo_self_ids["old"] = "bot1"
        st.prune_stale(100000.0, max_age_seconds=100.0)
        self.assertNotIn("old", st.umo_self_ids)


class TestProactiveToolDeliveryAndShortQc(unittest.TestCase):
    def test_tool_delivered_empty_final_text_does_not_double_send(self):
        import main as main_mod

        plugin = main_mod.HumanizerPlugin.__new__(main_mod.HumanizerPlugin)
        lightweight_called = []
        stats = []
        bumped = []

        plugin._proactive_inflight = SimpleNamespace(
            try_acquire=lambda u: True, release=lambda u: None
        )
        plugin._p = lambda k, d=None: True if k == "proactive_regen_guard" else d
        plugin._p_int = lambda k, d=0: d
        plugin._emo_flag = lambda k, d=False: d
        plugin._emo = lambda k, d=None: d
        plugin._h = lambda k, d=False: d
        plugin._get_last_messages = lambda u: asyncio.sleep(0, result=("你好", "在呢"))
        plugin._resolve_persona = lambda u: asyncio.sleep(0, result="温柔")
        plugin._life_block = lambda: ""
        plugin._build_topic_block = lambda u: asyncio.sleep(0, result=("", "free"))
        plugin._emotion_state = lambda u: {"mood": 0.0}
        plugin._proactive_unanswered = {}
        plugin._last_user_ts = {}
        plugin._ai_last_ts = {}
        plugin._time_dirty = False
        plugin._model_cache = {}
        plugin._proactive_user_interrupted = lambda u, ts: False
        plugin._pipeline_broken = False
        plugin._proactive_state = SimpleNamespace(recent_sent_for=lambda u, limit=4: [])
        plugin._bump_stats = lambda k: stats.append(k)
        plugin._bump_unanswered = lambda *a, **kw: bumped.append((a, kw))
        plugin._save_proactive_history = lambda *a, **kw: asyncio.sleep(0)

        # Agent 工具已直发（_has_send_oper=True），末轮正文为空
        cron_ev = SimpleNamespace(_has_send_oper=True)

        async def _gen(umo, prompt, run_state=None):
            if run_state is not None:
                run_state["llm_invoked"] = True
            return None, cron_ev, None

        async def _send_chain(*a, **kw):
            lightweight_called.append(True)
            return True

        async def _get_pid(umo=None):
            return "p1"

        plugin._generate_proactive_reply = _gen
        plugin._send_proactive_chain = _send_chain
        plugin.context = SimpleNamespace(
            get_current_chat_provider_id=_get_pid,
            llm_generate=lambda **kw: lightweight_called.append("llm"),
        )

        orig_has = main_mod.HAS_AGENT_PIPELINE
        main_mod.HAS_AGENT_PIPELINE = True
        try:
            ok = asyncio.run(plugin._proactive_chat("qq:Friend:1"))
        finally:
            main_mod.HAS_AGENT_PIPELINE = orig_has

        self.assertTrue(ok)
        self.assertEqual(lightweight_called, [], "工具已直发时绝不能落回轻量路径双发")
        self.assertIn("proactive_sent", stats)
        self.assertTrue(bumped)
        self.assertIn("qq:Friend:1", plugin._ai_last_ts)

    def test_short_reply_under_min_length_still_runs_qc(self):
        import main as main_mod

        plugin = main_mod.HumanizerPlugin.__new__(main_mod.HumanizerPlugin)
        qc_seen = []

        async def _fake_qc(txt):
            qc_seen.append(txt)

        plugin._cfg = lambda k, d=None: False if k == "enabled" else d
        plugin._h = lambda k, d=None: True if k == "enabled" else (8 if k == "min_length" else d)
        plugin._streaming_output_enabled = lambda ev: False
        plugin._qc_rules_pass = _fake_qc
        ev = SimpleNamespace(
            get_platform_name=lambda: "aiocqhttp",
            set_extra=lambda k, v: None,
            unified_msg_origin="qq:Friend:1",
        )
        resp = SimpleNamespace(completion_text="好问题！")
        asyncio.run(plugin.humanize_response(ev, resp))
        self.assertEqual(qc_seen, ["好问题！"])


class TestWebApiAndUiFixes(unittest.TestCase):
    def test_parse_history_marks_assistant_proactive_reply(self):
        history = [
            {"role": "user", "content": "[主动消息] 请自然地延续对话。"},
            {"role": "assistant", "content": "刚忙完，你在干嘛呢"},
            {"role": "user", "content": "刚吃完饭"},
            {"role": "assistant", "content": "吃了啥呀"},
        ]
        parsed = _parse_conversation_history(history)
        self.assertTrue(parsed[0].get("proactive"))
        self.assertTrue(parsed[1].get("proactive"), "紧跟合成主动触发条的 AI 回复也应标为 proactive")
        self.assertFalse(parsed[2].get("proactive"))
        self.assertFalse(parsed[3].get("proactive"))

    def test_webui_fixes_present(self):
        spark = (_ROOT / "webui/src/components/SparkBars.vue").read_text(encoding="utf-8")
        self.assertIn("<script lang=\"ts\">\nlet _uidSeed = 0", spark)
        records = (_ROOT / "webui/src/views/RecordsView.vue").read_text(encoding="utf-8")
        self.assertIn("sanitizeCorrectionField", records)
        cfg = (_ROOT / "webui/src/views/ConfigView.vue").read_text(encoding="utf-8")
        self.assertIn("meta?.clearable === false ? '该选项不能为空' : null", cfg)
        rules = (_ROOT / "webui/src/views/RulesView.vue").read_text(encoding="utf-8")
        self.assertIn("catch (e: any)", rules)


class TestWave2Enhancements(unittest.TestCase):
    def test_remove_correction_pure_and_bounds(self):
        from style_core.profiles import add_correction, remove_correction

        prof = {"name": "s1", "corrections": []}
        prof, err = add_correction(prof, "打招呼", "在吗", "直接说事")
        self.assertIsNone(err)
        prof, err = add_correction(prof, "告别", "祝您生活愉快", "那我先睡啦")
        self.assertIsNone(err)
        self.assertEqual(len(prof["corrections"]), 2)

        # bool & out-of-range rejected
        _, err_bool = remove_correction(prof, True)
        self.assertIsNotNone(err_bool)
        _, err_oob = remove_correction(prof, 5)
        self.assertIsNotNone(err_oob)

        # delete index 0 without mutating original
        updated, err_ok = remove_correction(prof, 0)
        self.assertIsNone(err_ok)
        self.assertEqual(len(prof["corrections"]), 2)
        self.assertEqual(len(updated["corrections"]), 1)
        self.assertEqual(updated["corrections"][0]["scene"], "告别")

    def test_update_rule_and_qc_match_detail(self):
        from humanizer_core.humaneness_rules import (
            BUILTIN_RULES,
            add_rule,
            qc_match_detail,
            update_rule,
        )

        rules = [{**BUILTIN_RULES[0], "builtin": True}]
        # builtin cannot be edited
        _, err_b = update_rule(rules, rules[0]["id"], name="改名")
        self.assertIn("内置", err_b)

        rules, err = add_rule(rules, "自定义质检", "qc", "避免说亲爱的用户", qc_pattern="亲爱的用户,尊敬的客户", severity="S1")
        self.assertEqual(err, "")
        cid = rules[-1]["id"]

        rules, err = update_rule(rules, cid, name="自定义质检2", content="不要官方称呼", qc_pattern="re:亲爱的(用户|朋友)", severity="S2")
        self.assertEqual(err, "")
        self.assertEqual(rules[-1]["name"], "自定义质检2")
        self.assertEqual(rules[-1]["severity"], "S2")
        self.assertEqual(qc_match_detail("你好呀，亲爱的朋友", rules[-1]), "亲爱的朋友")
        self.assertEqual(qc_match_detail("普通闲聊内容", rules[-1]), "")

    def test_web_rules_preview_zero_side_effects(self):
        import main as main_mod
        from humanizer_core.humaneness_rules import BUILTIN_RULES

        plugin = main_mod.HumanizerPlugin.__new__(main_mod.HumanizerPlugin)
        plugin._h = lambda k, d=None: True if k in ("enabled", "remove_emoji") else (8 if k == "min_length" else d)
        plugin._rh = lambda k, d=None: True if k == "qc_enable" else d
        plugin._humaneness_rules = [{**r, "builtin": True} for r in BUILTIN_RULES]
        bumped = []
        plugin._bump_stats = lambda *a, **kw: bumped.append((a, kw))

        res = plugin.web_rules_preview("您好！很高兴为您服务！作为一个AI助手，希望能对您有所帮助。")
        self.assertEqual(bumped, [], "试跑台必须零副作用，不得自增运行统计")
        self.assertTrue(res["clean_changed"])
        self.assertTrue(any(h["id"] == "builtin-qc-disclaimer" for h in res["qc_hits"]))

    def test_web_api_correct_delete_and_rules_preview_and_proactive_timeline(self):
        import sys
        import tempfile
        import types
        import web_api
        from style_core.profiles import save_profile_file

        fake_astrbot = types.ModuleType("astrbot")
        fake_api = types.ModuleType("astrbot.api")
        fake_web = types.ModuleType("astrbot.api.web")
        fake_web.json_response = lambda data, status_code=200: (status_code, dict(data))
        req_box = {"body": {}}

        class _FakeReq:
            async def json(self):
                return req_box["body"]

        fake_web.request = _FakeReq()
        fake_api.web = fake_web
        fake_astrbot.api = fake_api

        saved_mods = {k: sys.modules.get(k) for k in ("astrbot", "astrbot.api", "astrbot.api.web")}
        sys.modules["astrbot"] = fake_astrbot
        sys.modules["astrbot.api"] = fake_api
        sys.modules["astrbot.api.web"] = fake_web
        try:
            with tempfile.TemporaryDirectory() as tmp:
                save_profile_file(tmp, {
                    "name": "s1",
                    "corrections": [
                        {"scene": "开场", "wrong": "您好", "correct": "哈喽"},
                        {"scene": "收尾", "wrong": "祝好", "correct": "晚安"},
                    ],
                })
                plugin = SimpleNamespace(
                    web_styles_dir=lambda: tmp,
                    web_rules_preview=lambda txt: {
                        "original": txt,
                        "cleaned": txt,
                        "clean_changed": False,
                        "clean_hits": [],
                        "skipped_short": False,
                        "humanize_enabled": True,
                        "qc_enabled": False,
                        "qc_hits": [],
                    },
                    web_proactive_view=lambda: {
                        "enabled": True,
                        "quiet_hours": "00:00-06:00",
                        "active_hours": "08:00-22:00",
                        "triggers": {},
                        "unanswered": {},
                        "last_user_ts": {},
                        "recent_sent": {},
                    },
                )
                api = web_api.HumanizerWebAPI(plugin)

                # 1) delete correction
                req_box["body"] = {"action": "delete", "name": "s1", "index": 0}
                code, data = asyncio.run(api.correct_style())
                self.assertEqual(code, 200)
                self.assertTrue(data["ok"])
                self.assertEqual(len(data["corrections"]), 1)
                self.assertEqual(data["corrections"][0]["scene"], "收尾")

                # 2) preview rules
                req_box["body"] = {"action": "preview", "text": "测试一句话看看效果"}
                code, data = asyncio.run(api.post_rules())
                self.assertEqual(code, 200)
                self.assertTrue(data["ok"])
                self.assertEqual(data["original"], "测试一句话看看效果")

                # 3) proactive 48-slot timeline
                code, data = asyncio.run(api.get_proactive())
                self.assertEqual(code, 200)
                self.assertTrue(data["ok"])
                slots = data["timeline_slots"]
                self.assertEqual(len(slots), 48)
                self.assertEqual(slots[0], "quiet")       # 00:15
                self.assertEqual(slots[13], "inactive")   # 06:45 (after quiet, before active)
                self.assertEqual(slots[20], "open")       # 10:15
                self.assertEqual(slots[46], "inactive")   # 23:15
                self.assertRegex(data["server_now_hm"], r"^\d{2}:\d{2}$")
        finally:
            for k, v in saved_mods.items():
                if v is None:
                    sys.modules.pop(k, None)
                else:
                    sys.modules[k] = v


if __name__ == "__main__":
    unittest.main()
