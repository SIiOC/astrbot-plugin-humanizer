# -*- coding: utf-8 -*-
"""v4.3.12 回归测试：AstrBot v4.30+ 兼容性与主动消息发送修复。

覆盖三类问题：
1. 主动聊天 pipeline 导入与执行：
   - 优先使用 AstrBot v4.30+ 的 `astrbot.core.astr_agent_runtime.main_agent`
     与 `AgentWakeupEvent`，不再 monkey-patch 并加载已废弃的旧 `astr_main_agent.py`；
   - v4.30+ 通过 `call_request_hook=True` 在 `runner.reset` 前派发 `OnLLMRequestEvent`，
     不二次派发，且脱离原生 `ConversationEventWriter` 避免草稿提前落库；
   - ≤4.29 向下兼容 `apply_reset=False` + 手动派发钩子 + `reset_coro`；
   - `build_main_agent` 阶段结构性报错（尚未调用模型）时熔断但**不误跳过首轮**，
     顺延走轻量路径发出；模型已调用后的运行时错误仍受 `proactive_regen_guard` 保护。
2. `services/growth_adapter.py` 双宿主 `resolve_selected_persona` 签名兼容：
   - v4.30+ 2 参数 3 元组 `(*, umo, platform_name) -> (id, persona, special)`；
   - ≤4.29 4 参数 4 元组 `(*, umo, conversation_persona_id, platform_name, provider_settings)`；
   - 同一人格在两代宿主下算出完全一致的 `scope`，升级不断档。
3. 主动发送在 `aiocqhttp` 平台上显式携带 `self_id`：
   - `_remember_event_self_id` + `_resolve_platform_self_id` 支持多连接精确选路；
   - 轻量路径、兜底路径、管线 `cron_event.send` 均显式传 `self_id` 给 `send_private_msg` / `send_group_msg`；
   - 非 `aiocqhttp` 平台回退标准 `context.send_message`；
   - `ApiNotAvailable` 日志附带 `wsr_clients` 连接数诊断。
"""

from __future__ import annotations

import sys
import tempfile
import unittest
from dataclasses import dataclass
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

from services.growth_adapter import GrowthAdapter  # noqa: E402

_DUMMY_PLATFORM = "qq_main"
_DUMMY_USER_ID = "10001"
_DUMMY_GROUP_ID = "30001"
_DUMMY_SELF_ID = "20001"
_DUMMY_OTHER_SELF_ID = "20002"
_DUMMY_PRIVATE_UMO = f"{_DUMMY_PLATFORM}:FriendMessage:{_DUMMY_USER_ID}"
_DUMMY_GROUP_UMO = f"{_DUMMY_PLATFORM}:GroupMessage:{_DUMMY_GROUP_ID}"


class _FakeEvent:
    def __init__(
        self,
        umo: str = _DUMMY_PRIVATE_UMO,
        platform: str = "aiocqhttp",
        span: str = "span-1",
        text: str = "hello",
    ):
        self.unified_msg_origin = umo
        self.message_str = text
        self.trace = SimpleNamespace(span_id=span)
        self.extra: dict = {}
        self.platform = platform

    def get_platform_name(self):
        return self.platform

    def get_extra(self, key):
        return self.extra.get(key)

    def set_extra(self, key, value):
        self.extra[key] = value


# ---------------------------------------------------------------------------
# 2. services/growth_adapter.py: v4.30+ / ≤4.29 resolve_selected_persona 兼容
# ---------------------------------------------------------------------------


class TestGrowthAdapterPersonaCompat(unittest.IsolatedAsyncioTestCase):
    async def asyncSetUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.root = Path(self.temp.name) / "plugin"
        self.cfg = {"enabled": True}
        self.req = SimpleNamespace(conversation=SimpleNamespace(persona_id="role-a"))

    async def asyncTearDown(self):
        self.temp.cleanup()

    async def test_v430_two_arg_three_tuple_signature_works(self):
        """v4.30+ 仅接受 (*, umo, platform_name) 并返回 3 元组。"""
        calls = []

        async def resolve_v430(*, umo, platform_name):
            calls.append((umo, platform_name))
            return ("role-a", {"prompt": "configured persona A"}, False)

        ctx = SimpleNamespace(
            persona_manager=SimpleNamespace(resolve_selected_persona=resolve_v430),
            get_config=lambda **_kw: {},
        )
        adapter = GrowthAdapter(self.root, lambda: self.cfg, ctx)
        self.addCleanup(adapter.close)

        event = _FakeEvent()
        await adapter.prepare(event, self.req)

        self.assertEqual(calls, [(_DUMMY_PRIVATE_UMO, "aiocqhttp")])
        scope = event.extra.get("_humanizer_growth_scope")
        self.assertTrue(scope)
        self.assertEqual(adapter.failures(), {})
        self.assertEqual(adapter.snapshot(scope)["user_turns"], 1)

    async def test_legacy_429_four_arg_four_tuple_signature_fallback(self):
        """≤4.29 必选 4 关键字参数并返回 4 元组，捕获 TypeError 后正确回退。"""
        calls = []

        async def resolve_legacy(
            *, umo, conversation_persona_id, platform_name, provider_settings
        ):
            calls.append((umo, conversation_persona_id, platform_name, provider_settings))
            return ("role-a", {"prompt": "configured persona A"}, None, True)

        ctx = SimpleNamespace(
            persona_manager=SimpleNamespace(resolve_selected_persona=resolve_legacy),
            get_config=lambda **_kw: {"provider_settings": {"k": "v"}},
        )
        adapter = GrowthAdapter(self.root, lambda: self.cfg, ctx)
        self.addCleanup(adapter.close)

        event = _FakeEvent()
        await adapter.prepare(event, self.req)

        self.assertEqual(
            calls,
            [(_DUMMY_PRIVATE_UMO, "role-a", "aiocqhttp", {"k": "v"})],
        )
        scope = event.extra.get("_humanizer_growth_scope")
        self.assertTrue(scope)
        self.assertEqual(adapter.failures(), {})
        self.assertEqual(adapter.snapshot(scope)["user_turns"], 1)

    async def test_v430_and_legacy_produce_identical_scope_for_same_persona(self):
        """升级宿主从 ≤4.29 到 v4.30+ 时，同会话同人设生成的 scope 必须一致。"""

        async def resolve_v430(*, umo, platform_name):
            return ("role-a", {"prompt": "same prompt"}, True)

        async def resolve_legacy(
            *, umo, conversation_persona_id, platform_name, provider_settings
        ):
            return ("role-a", {"prompt": "same prompt"}, "ignored", True)

        ctx_new = SimpleNamespace(
            persona_manager=SimpleNamespace(resolve_selected_persona=resolve_v430),
            get_config=lambda **_kw: {},
        )
        ctx_old = SimpleNamespace(
            persona_manager=SimpleNamespace(resolve_selected_persona=resolve_legacy),
            get_config=lambda **_kw: {},
        )
        ad_new = GrowthAdapter(self.root / "new", lambda: self.cfg, ctx_new)
        ad_old = GrowthAdapter(self.root / "old", lambda: self.cfg, ctx_old)
        self.addCleanup(ad_new.close)
        self.addCleanup(ad_old.close)

        ev_new = _FakeEvent(span="s1")
        ev_old = _FakeEvent(span="s2")
        await ad_new.prepare(ev_new, self.req)
        await ad_old.prepare(ev_old, self.req)

        self.assertEqual(
            ev_new.extra["_humanizer_growth_scope"],
            ev_old.extra["_humanizer_growth_scope"],
        )


# ---------------------------------------------------------------------------
# 1. Pipeline v4.30+ 适配、不加载废弃 astr_main_agent.py、首轮不误跳过
# ---------------------------------------------------------------------------


class TestPipelineV430ImportAndExecution(unittest.IsolatedAsyncioTestCase):
    def test_v430_import_avoids_legacy_monkey_patch_and_uses_new_runtime(self):
        """源码不再对 astr_agent_context 打补丁，在 v4.30+ 宿主下加载新运行时模块。"""
        source = (_ROOT / "main.py").read_text(encoding="utf-8")
        self.assertNotIn("_ctx_compat", source)
        self.assertIn("astrbot.core.astr_agent_runtime.main_agent", source)
        self.assertIn("astrbot.core.platform.agent_wakeup_event", source)

        import main as plugin_main

        self.assertTrue(plugin_main.HAS_AGENT_PIPELINE)
        self.assertEqual(plugin_main._AGENT_PIPELINE_API, "v430")
        self.assertIn(
            "astr_agent_runtime.main_agent",
            plugin_main.build_main_agent.__module__,
        )
        self.assertIsNotNone(plugin_main.AgentWakeupEvent)

    async def test_generate_proactive_reply_v430_detaches_writer_and_uses_call_request_hook(
        self,
    ):
        """v4.30+ 路径：不传 apply_reset、开启 call_request_hook、不二次派发、脱离 writer。"""
        import main as plugin_main

        plugin = object.__new__(plugin_main.HumanizerPlugin)
        plugin.context = SimpleNamespace(
            get_config=lambda umo=None: {
                "provider_settings": {"streaming_response": True},
                "agent": {"config": {"misc": {"tool_call_timeout": 90}}},
            },
            get_platform_inst=lambda pid: None,
        )
        plugin._umo_self_ids = {}
        plugin._platform_self_ids = {}
        plugin._bump_stats = lambda *_a, **_kw: None

        captured: dict = {}
        writer = SimpleNamespace(closed=False)

        class _FakeRunner:
            def __init__(self):
                self._conversation_event_sink = object()
                self.request_context_manager_config = SimpleNamespace(
                    request_event_emitter=object()
                )
                self.sink_during_step = "unset"
                self.emitter_during_step = "unset"
                self.writer_closed_during_step = False

            async def step_until_done(self, _steps):
                self.sink_during_step = self._conversation_event_sink
                self.emitter_during_step = (
                    self.request_context_manager_config.request_event_emitter
                )
                self.writer_closed_during_step = writer.closed
                if False:
                    yield None

            def get_final_llm_resp(self):
                return SimpleNamespace(role="assistant", completion_text="刚吃完饭，在干嘛呢")

        fake_runner = _FakeRunner()
        fake_conv = SimpleNamespace(cid="conv-1")

        # 严格 v4.30 签名：不接受 apply_reset（若传入会抛 TypeError）
        async def fake_build_v430(*, event, plugin_context, config, provider=None, req=None):
            captured["event"] = event
            captured["config"] = config
            return SimpleNamespace(
                agent_runner=fake_runner,
                provider_request=SimpleNamespace(conversation=fake_conv),
                conversation_events=writer,
            )

        hook_mock = AsyncMock(return_value=False)
        run_state = {"llm_invoked": False}

        with (
            patch.object(plugin_main, "build_main_agent", fake_build_v430),
            patch.object(plugin_main, "call_event_hook", hook_mock),
        ):
            text, ev, conv = await plugin._generate_proactive_reply(
                _DUMMY_PRIVATE_UMO,
                "打个招呼",
                run_state=run_state,
            )

        self.assertEqual(text, "刚吃完饭，在干嘛呢")
        self.assertIs(conv, fake_conv)
        self.assertTrue(run_state["llm_invoked"])
        # v4.30+ 由 build_main_agent 内部派发 OnLLMRequestEvent，外部不得二次调用
        hook_mock.assert_not_awaited()
        cfg = captured["config"]
        self.assertFalse(cfg.streaming_response)
        self.assertFalse(cfg.llm_safety_mode)
        self.assertFalse(cfg.add_cron_tools)
        self.assertFalse(cfg.enable_message_delivery)
        self.assertTrue(cfg.call_request_hook)
        self.assertEqual(cfg.tool_call_timeout, 90)
        # step_until_done 执行前已脱离 ConversationEventWriter
        self.assertIsNone(fake_runner.sink_during_step)
        self.assertIsNone(fake_runner.emitter_during_step)
        self.assertTrue(fake_runner.writer_closed_during_step)
        self.assertEqual(ev.get_platform_name(), "cron")

    async def test_generate_proactive_reply_v430_hook_termination_marks_terminated(self):
        """v4.30+ 下插件在 OnLLMRequestEvent 里 stop_event 时，应打 _humanizer_terminated。"""
        import main as plugin_main

        plugin = object.__new__(plugin_main.HumanizerPlugin)
        plugin.context = SimpleNamespace(
            get_config=lambda umo=None: {},
            get_platform_inst=lambda pid: None,
        )
        plugin._umo_self_ids = {}
        plugin._platform_self_ids = {}

        async def fake_build_terminated(
            *, event, plugin_context, config, provider=None, req=None
        ):
            event.stop_event()
            return None

        with patch.object(plugin_main, "build_main_agent", fake_build_terminated):
            text, ev, conv = await plugin._generate_proactive_reply(
                _DUMMY_PRIVATE_UMO, "打个招呼"
            )

        self.assertIsNone(text)
        self.assertIsNone(conv)
        self.assertTrue(getattr(ev, "_humanizer_terminated", False))

    async def test_generate_proactive_reply_legacy_429_passes_apply_reset_and_awaits_reset(
        self,
    ):
        """≤4.29 路径：传 apply_reset=False、手动派发 OnLLMRequestEvent 并 await reset_coro。"""
        import main as plugin_main

        @dataclass
        class _LegacyBuildConfig:
            tool_call_timeout: int = 120
            streaming_response: bool = True
            llm_safety_mode: bool = True
            provider_settings: dict | None = None
            add_cron_tools: bool = True

        plugin = object.__new__(plugin_main.HumanizerPlugin)
        plugin.context = SimpleNamespace(
            get_config=lambda umo=None: {"provider_settings": {}},
            get_platform_inst=lambda pid: None,
        )
        plugin._umo_self_ids = {}
        plugin._platform_self_ids = {}
        plugin._bump_stats = lambda *_a, **_kw: None

        order: list[str] = []

        async def _reset_coro():
            order.append("reset")

        class _FakeRunner:
            async def step_until_done(self, _steps):
                order.append("step")
                if False:
                    yield None

            def get_final_llm_resp(self):
                return SimpleNamespace(role="assistant", completion_text="晚上好呀")

        async def fake_build_legacy(
            *, event, plugin_context, config, provider=None, req=None, apply_reset=True
        ):
            self.assertFalse(apply_reset)
            order.append("build")
            return SimpleNamespace(
                agent_runner=_FakeRunner(),
                provider_request=SimpleNamespace(conversation=None),
                reset_coro=_reset_coro(),
            )

        async def fake_hook(ev, hook_type, req):
            order.append("hook")
            return False

        with (
            patch.object(plugin_main, "MainAgentBuildConfig", _LegacyBuildConfig),
            patch.object(plugin_main, "build_main_agent", fake_build_legacy),
            patch.object(plugin_main, "call_event_hook", fake_hook),
        ):
            text, _ev, _conv = await plugin._generate_proactive_reply(
                _DUMMY_PRIVATE_UMO, "打个招呼"
            )

        self.assertEqual(text, "晚上好呀")
        self.assertEqual(order, ["build", "hook", "reset", "step"])

    def _make_proactive_chat_plugin(self):
        """构造仅覆盖 _proactive_chat 关键协作点的最小插件替身。"""
        import main as plugin_main
        from humanizer_core.proactive import ProactiveInFlightGuard

        plugin = object.__new__(plugin_main.HumanizerPlugin)
        plugin._proactive_inflight = ProactiveInFlightGuard()
        plugin._pipeline_broken = ""
        plugin._umo_self_ids = {}
        plugin._platform_self_ids = {}
        plugin._model_cache = {}
        plugin._proactive_unanswered = {}
        plugin._last_user_ts = {}
        plugin._stats_calls = []
        plugin._sent_chains = []
        plugin._llm_generate_calls = 0

        cfg = {
            "proactive_regen_guard": True,
            "proactive_prompt": "",
            "proactive_timeout": 30,
        }
        plugin._p = lambda k, d=None: cfg.get(k, d)
        plugin._p_int = lambda k, d=0: int(cfg.get(k, d) or d)
        plugin._h = lambda k, d=None: {"enabled": False, "debug": False}.get(k, d)
        plugin._emo = lambda k, d=None: d
        plugin._emo_flag = lambda k, d=False: False
        plugin._emotion_state = lambda umo: None
        plugin._life_block = lambda: ""
        plugin._get_last_messages = AsyncMock(return_value=("你好", "你好呀"))
        plugin._get_curr_persona_prompt = AsyncMock(return_value="你是一个朋友。")
        plugin._build_topic_block = AsyncMock(return_value=("", "free"))
        plugin._proactive_user_interrupted = lambda umo, ts: False
        plugin._proactive_send_aborted = lambda umo, ts: False
        plugin._save_proactive_history = AsyncMock()
        plugin._bump_unanswered = lambda *a, **kw: None
        plugin._bump_stats = lambda k: plugin._stats_calls.append(k)

        async def fake_llm_generate(**_kwargs):
            plugin._llm_generate_calls += 1
            return SimpleNamespace(completion_text="刚忙完，吃饭了吗？")

        async def fake_send_chain(umo, chain):
            plugin._sent_chains.append((umo, chain))
            return True

        plugin.context = SimpleNamespace(
            llm_generate=fake_llm_generate,
            get_platform_inst=lambda pid: None,
        )
        plugin._send_proactive_chain = fake_send_chain
        return plugin

    async def test_pre_llm_structural_error_circuit_breaks_without_skipping_first_round(
        self,
    ):
        """build 阶段抛 TypeError（模型未调用）→ 熔断管线，但首轮仍走轻量路径发出。"""
        import main as plugin_main

        plugin = self._make_proactive_chat_plugin()
        pipeline_calls = 0

        async def broken_before_llm(umo, prompt, *, run_state=None):
            nonlocal pipeline_calls
            pipeline_calls += 1
            # run_state["llm_invoked"] 保持 False
            raise TypeError("unexpected keyword argument 'conversation_persona_id'")

        plugin._generate_proactive_reply = broken_before_llm

        with (
            patch.object(plugin_main, "HAS_AGENT_PIPELINE", True),
            patch.object(
                plugin_main,
                "resolve_rewrite_target",
                AsyncMock(return_value=("prov-1", "m1")),
            ),
        ):
            ok = await plugin._proactive_chat(_DUMMY_PRIVATE_UMO)

        self.assertEqual(pipeline_calls, 1)
        self.assertTrue(ok, "未调用模型就失败时，首轮不应被 proactive_regen_guard 误跳过")
        self.assertIn("TypeError", plugin._pipeline_broken)
        self.assertEqual(plugin._llm_generate_calls, 1)
        self.assertEqual(len(plugin._sent_chains), 1)
        self.assertIn("proactive_sent", plugin._stats_calls)

    async def test_post_llm_transient_error_still_triggers_regen_guard(self):
        """模型已开始执行后抛瞬时异常 → 不熔断，且护栏生效防止双倍计费重生成。"""
        import main as plugin_main

        plugin = self._make_proactive_chat_plugin()
        pipeline_calls = 0

        async def failed_after_llm(umo, prompt, *, run_state=None):
            nonlocal pipeline_calls
            pipeline_calls += 1
            if run_state is not None:
                run_state["llm_invoked"] = True
            raise RuntimeError("network reset mid-stream")

        plugin._generate_proactive_reply = failed_after_llm

        with (
            patch.object(plugin_main, "HAS_AGENT_PIPELINE", True),
            patch.object(
                plugin_main,
                "resolve_rewrite_target",
                AsyncMock(return_value=("prov-1", "m1")),
            ),
        ):
            ok = await plugin._proactive_chat(_DUMMY_PRIVATE_UMO)

        self.assertEqual(pipeline_calls, 1)
        self.assertFalse(ok, "模型已调用后异常，护栏应跳过轻量重生成")
        self.assertEqual(plugin._pipeline_broken, "", "瞬时错误不得熔断管线")
        self.assertEqual(plugin._llm_generate_calls, 0)
        self.assertEqual(plugin._sent_chains, [])


# ---------------------------------------------------------------------------
# 3. aiocqhttp 显式 self_id 路由（轻量路径 + 管线事件 + 多连接消歧）
# ---------------------------------------------------------------------------


class TestAiocqhttpSelfIdRouting(unittest.IsolatedAsyncioTestCase):
    def _make_plugin_with_platform(self, platform):
        import main as plugin_main

        plugin = object.__new__(plugin_main.HumanizerPlugin)
        plugin._umo_self_ids = {}
        plugin._platform_self_ids = {}
        plugin.context = SimpleNamespace(
            get_platform_inst=lambda pid: platform if pid == _DUMMY_PLATFORM else None,
            send_message=AsyncMock(return_value=True),
        )
        return plugin

    def test_resolve_self_id_disambiguates_multi_client_using_remembered_id(self):
        """多 WS 连接且 platform.meta().id 不是账号 ID 时，用入站观测缓存精确选路。"""
        bot = SimpleNamespace(
            _wsr_api_clients={_DUMMY_SELF_ID: object(), _DUMMY_OTHER_SELF_ID: object()}
        )
        platform = SimpleNamespace(
            bot=bot,
            meta=lambda: SimpleNamespace(id=_DUMMY_PLATFORM, name="aiocqhttp"),
        )
        plugin = self._make_plugin_with_platform(platform)

        # 未观测到该会话入站事件时，多连接无法臆测
        self.assertEqual(plugin._resolve_platform_self_id(_DUMMY_PRIVATE_UMO), "")

        # 观测到入站真实事件后，可精确解析出对应 self_id
        inbound = SimpleNamespace(message_obj=SimpleNamespace(self_id=_DUMMY_SELF_ID))
        plugin._remember_event_self_id(_DUMMY_PRIVATE_UMO, inbound)
        self.assertEqual(
            plugin._resolve_platform_self_id(_DUMMY_PRIVATE_UMO), _DUMMY_SELF_ID
        )

    async def test_send_proactive_chain_passes_explicit_self_id_private_and_group(self):
        """aiocqhttp 私聊与群聊主动发送都应携带 self_id 参数，不经 event=None 路径。"""
        from astrbot.api.all import MessageChain

        bot = SimpleNamespace(
            _wsr_api_clients={_DUMMY_SELF_ID: object(), _DUMMY_OTHER_SELF_ID: object()},
            send_private_msg=AsyncMock(),
            send_group_msg=AsyncMock(),
        )
        platform = SimpleNamespace(
            bot=bot,
            meta=lambda: SimpleNamespace(id=_DUMMY_PLATFORM, name="aiocqhttp"),
        )
        plugin = self._make_plugin_with_platform(platform)
        plugin._remember_event_self_id(
            _DUMMY_PRIVATE_UMO,
            SimpleNamespace(message_obj=SimpleNamespace(self_id=_DUMMY_SELF_ID)),
        )

        ok_priv = await plugin._send_proactive_chain(
            _DUMMY_PRIVATE_UMO, MessageChain().message("吃饭了吗")
        )
        self.assertTrue(ok_priv)
        bot.send_private_msg.assert_awaited_once()
        priv_kwargs = bot.send_private_msg.await_args.kwargs
        self.assertEqual(priv_kwargs["user_id"], int(_DUMMY_USER_ID))
        self.assertEqual(priv_kwargs["self_id"], int(_DUMMY_SELF_ID))

        ok_grp = await plugin._send_proactive_chain(
            _DUMMY_GROUP_UMO, MessageChain().message("大家晚上好")
        )
        self.assertTrue(ok_grp)
        bot.send_group_msg.assert_awaited_once()
        grp_kwargs = bot.send_group_msg.await_args.kwargs
        self.assertEqual(grp_kwargs["group_id"], int(_DUMMY_GROUP_ID))
        self.assertEqual(grp_kwargs["self_id"], int(_DUMMY_SELF_ID))
        # 走了显式 self_id 通道，未退回会丢弃 self_id 的 context.send_message
        plugin.context.send_message.assert_not_awaited()

    async def test_send_proactive_chain_falls_back_to_context_for_non_aiocqhttp(self):
        """非 aiocqhttp 平台应原样走 context.send_message。"""
        from astrbot.api.all import MessageChain

        plugin = self._make_plugin_with_platform(platform=None)
        ok = await plugin._send_proactive_chain(
            "telegram:FriendMessage:abc", MessageChain().message("hi")
        )
        self.assertTrue(ok)
        plugin.context.send_message.assert_awaited_once()

    def test_aiocqhttp_diag_suffix_reports_client_count_on_api_not_available(self):
        """ApiNotAvailable 时附带 self_id 与 wsr_clients 诊断，区分断连与多连接。"""
        from aiocqhttp.exceptions import ApiNotAvailable

        bot = SimpleNamespace(_wsr_api_clients={})
        platform = SimpleNamespace(
            bot=bot,
            meta=lambda: SimpleNamespace(id=_DUMMY_PLATFORM, name="aiocqhttp"),
        )
        plugin = self._make_plugin_with_platform(platform)
        plugin._umo_self_ids[_DUMMY_PRIVATE_UMO] = _DUMMY_SELF_ID

        suffix = plugin._aiocqhttp_diag_suffix(_DUMMY_PRIVATE_UMO, ApiNotAvailable())
        self.assertIn(f"self_id={_DUMMY_SELF_ID}", suffix)
        self.assertIn("wsr_clients=0", suffix)
        self.assertEqual(
            plugin._aiocqhttp_diag_suffix(_DUMMY_PRIVATE_UMO, RuntimeError("other")), ""
        )

    async def test_pipeline_event_send_routes_with_self_id_and_confirms_send_oper(self):
        """管线路径合成事件的 send 同样携带 self_id 且置位 _has_send_oper。"""
        import main as plugin_main
        from astrbot.api.all import MessageChain

        bot = SimpleNamespace(
            _wsr_api_clients={_DUMMY_SELF_ID: object()},
            send_private_msg=AsyncMock(),
        )
        platform = SimpleNamespace(
            bot=bot,
            meta=lambda: SimpleNamespace(id=_DUMMY_PLATFORM, name="aiocqhttp"),
        )
        plugin = object.__new__(plugin_main.HumanizerPlugin)
        plugin._umo_self_ids = {}
        plugin._platform_self_ids = {}
        plugin._bump_stats = lambda *_a, **_kw: None
        plugin.context = SimpleNamespace(
            get_config=lambda umo=None: {},
            get_platform_inst=lambda pid: platform if pid == _DUMMY_PLATFORM else None,
            send_message=AsyncMock(return_value=True),
        )

        class _FakeRunner:
            async def step_until_done(self, _steps):
                if False:
                    yield None

            def get_final_llm_resp(self):
                return SimpleNamespace(role="assistant", completion_text="在忙吗")

        async def fake_build(*, event, plugin_context, config, provider=None, req=None):
            return SimpleNamespace(
                agent_runner=_FakeRunner(),
                provider_request=SimpleNamespace(conversation=None),
                conversation_events=None,
            )

        with patch.object(plugin_main, "build_main_agent", fake_build):
            text, cron_event, _ = await plugin._generate_proactive_reply(
                _DUMMY_PRIVATE_UMO, "打个招呼"
            )

        self.assertEqual(text, "在忙吗")
        await cron_event.send(MessageChain().message("在忙吗"))
        bot.send_private_msg.assert_awaited_once()
        self.assertEqual(
            bot.send_private_msg.await_args.kwargs["self_id"], int(_DUMMY_SELF_ID)
        )
        self.assertTrue(getattr(cron_event, "_has_send_oper", False))
        plugin.context.send_message.assert_not_awaited()


if __name__ == "__main__":
    unittest.main()
