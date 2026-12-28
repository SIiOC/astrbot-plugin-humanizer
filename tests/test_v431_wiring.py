# -*- coding: utf-8 -*-
"""v4.3.1 轨 A 核心接线回归（F1 / W1 / W2 / W3 / W4 / W6 / A3 / A4 / S3 / 日更守卫）。

证据基线（宿主 AstrBot 只读源码）：
- F1：star/star_manager.py:1135 先导入插件模块、:1167 后创建 AstrBotConfig；
  core/config/astrbot_config.py:113 check_config_integrity 剥离 schema 外旧键
  （:262-266 记日志、:277-278 clear+update），:128-129 立即落盘。
- W3：pipeline/respond/stage.py:238-252 STREAMING_RESULT 早退（send_streaming
  后 return，不触发 :349 的 OnAfterMessageSentEvent）；result_decorate/stage.py
  :134-135 同样早退。流式判定链：process_stage/method/agent_sub_stages/
  internal.py:175-177（enable_streaming 覆盖）/:302-305（turn_off 回落）/:393。
- W6：core/platform/astr_message_event.py:372-377 should_call_llm(call_llm)
  直接赋 call_llm，True=允许 LLM。

运行：cwd=插件根，ASTRBOT_ROOT/PYTHONPATH 指向宿主（见 conftest.py）。
"""

import ast
import asyncio
import json
import sys
from pathlib import Path
from types import SimpleNamespace

import pytest

_ROOT = Path(__file__).resolve().parent.parent
if str(_ROOT) not in sys.path:
    sys.path.insert(0, str(_ROOT))

import main as main_mod  # noqa: E402
from humanizer_core.config_migrate import merge_legacy_raw  # noqa: E402
from humanizer_core.debounce_glue import silence_event  # noqa: E402
from humanizer_core.typing_presence import (  # noqa: E402
    EVENT_TYPE_TYPING,
    TypingPresence,
)

_MAIN_SRC = (_ROOT / "main.py").read_text(encoding="utf-8")


def run(coro):
    return asyncio.run(coro)


# ----------------------------------------------------------------------
# 测试替身
# ----------------------------------------------------------------------
class FakeBot:
    def __init__(self):
        self.calls: list[tuple[str, dict]] = []

    async def call_action(self, action: str, **params):
        self.calls.append((action, params))
        return {"status": "ok"}


class YieldingBot:
    """call_action 带网络让出点——暴露无锁 start 的并发覆写窗口。"""

    def __init__(self):
        self.calls: list[tuple[str, dict]] = []

    async def call_action(self, action: str, **params):
        await asyncio.sleep(0)
        await asyncio.sleep(0)
        self.calls.append((action, params))
        return {"status": "ok"}


class FakeEvent:
    def __init__(
        self,
        *,
        uid: str = "10001",
        umo: str = "aiocqhttp:FriendMessage:10001",
        bot=None,
    ):
        self.uid = uid
        self.unified_msg_origin = umo
        self.bot = bot

    def get_platform_name(self):
        return "aiocqhttp"

    def is_private_chat(self):
        return True

    def get_sender_id(self):
        return self.uid


class FakeClock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


class NeverSleep:
    """永久阻塞直到被取消——让 presence 保持活跃且不产生补发。"""

    async def __call__(self, seconds):
        await asyncio.Event().wait()


def _fast_sleep(clock: FakeClock):
    async def fake_sleep(seconds):
        clock.now += seconds
        await asyncio.sleep(0)

    return fake_sleep


def _sends_to(bot, user_id: str) -> int:
    return sum(
        1
        for action, params in bot.calls
        if action == "set_input_status" and params.get("user_id") == user_id
    )


# ======================================================================
# F1：配置迁移被宿主剥离
# ======================================================================
class TestF1StashCapture:
    def test_capture_from_tmp_root(self, tmp_path, monkeypatch):
        """tmp 根下的原始配置 JSON 被 import 期捕获函数读入 stash。"""
        payload = {"life": {"enable_life": False}, "debounce": {"enable": False}}
        cfg_dir = tmp_path / "data" / "config"
        cfg_dir.mkdir(parents=True)
        (cfg_dir / "astrbot_plugin_wanna_be_human_config.json").write_text(
            json.dumps(payload, ensure_ascii=False), encoding="utf-8"
        )
        monkeypatch.setenv("ASTRBOT_ROOT", str(tmp_path))
        monkeypatch.setattr(main_mod, "_RAW_CONFIG_STASH", None)
        main_mod._capture_raw_config_stash()
        assert main_mod._RAW_CONFIG_STASH == payload

    def test_capture_missing_file_guarded(self, tmp_path, monkeypatch):
        monkeypatch.setenv("ASTRBOT_ROOT", str(tmp_path))
        monkeypatch.setattr(main_mod, "_RAW_CONFIG_STASH", None)
        main_mod._capture_raw_config_stash()  # 不抛异常
        assert main_mod._RAW_CONFIG_STASH is None

    def test_capture_invalid_json_guarded(self, tmp_path, monkeypatch):
        cfg_dir = tmp_path / "data" / "config"
        cfg_dir.mkdir(parents=True)
        (cfg_dir / "astrbot_plugin_wanna_be_human_config.json").write_text(
            "{invalid json", encoding="utf-8"
        )
        monkeypatch.setenv("ASTRBOT_ROOT", str(tmp_path))
        monkeypatch.setattr(main_mod, "_RAW_CONFIG_STASH", None)
        main_mod._capture_raw_config_stash()  # 不抛异常
        assert main_mod._RAW_CONFIG_STASH is None

    def test_capture_root_fallback_to_astrbot_package(self, monkeypatch):
        """无 ASTRBOT_ROOT 时回落 astrbot 包位置解析根（guarded，不抛）。"""
        monkeypatch.delenv("ASTRBOT_ROOT", raising=False)
        monkeypatch.setattr(main_mod, "_RAW_CONFIG_STASH", None)
        main_mod._capture_raw_config_stash()
        assert main_mod._RAW_CONFIG_STASH is None or isinstance(
            main_mod._RAW_CONFIG_STASH, dict
        )

    def test_consume_clears_stash_no_double_merge(self, monkeypatch):
        """stash 消费后清空：二次消费返回 None（防同进程二次实例化重复合并）。"""
        payload = {"life": {"enable_life": True}}
        monkeypatch.setattr(main_mod, "_RAW_CONFIG_STASH", payload)
        assert main_mod._consume_raw_config_stash() is payload
        assert main_mod._consume_raw_config_stash() is None
        assert main_mod._RAW_CONFIG_STASH is None


class TestF1MergeLegacyRaw:
    def test_restores_old_groups_into_stripped_defaults(self):
        """模拟宿主剥离后的配置：旧组用户值注回并迁入新组。"""
        config = {
            "time": {"enable_life": True, "enable_llm_timeline": False, "debug": False},
            "typing": {"debounce_enable": True, "debounce_time": 3.0,
                       "send_discipline_enabled": True},
            "style": {"rules_enable": True, "debug": False},
        }
        raw = {
            "life": {"enable_life": False, "enable_llm_timeline": True, "debug": True},
            "debounce": {"enable": False, "debounce_time": 8.0},
            "send_discipline": {"enabled": False},
            "humaneness": {"rules_enable": False},
        }
        assert merge_legacy_raw(config, raw) is True
        # 用户旧值恢复（覆盖宿主填的默认值）
        assert config["time"]["enable_life"] is False
        assert config["time"]["enable_llm_timeline"] is True
        assert config["time"]["debug"] is True  # OR 语义
        assert config["typing"]["debounce_enable"] is False
        assert config["typing"]["debounce_time"] == 8.0
        assert config["typing"]["send_discipline_enabled"] is False
        assert config["style"]["rules_enable"] is False
        # 旧组迁移后消失
        for g in ("life", "debounce", "send_discipline", "humaneness"):
            assert g not in config
        # 值稳定：同 raw 再次调用不改变任何已恢复的值
        # （生产防重复合并由 stash 消费后清空保证，见 TestF1StashCapture）
        snapshot = json.dumps(config, sort_keys=True)
        merge_legacy_raw(config, raw)
        assert json.dumps(config, sort_keys=True) == snapshot

    def test_restores_flat_keys_and_renames(self):
        config = {
            "humanize": {"enabled": True, "min_length": 8},
            "proactive": {"silence_after_minutes": 45},
        }
        raw = {"enabled": False, "min_length": 3, "idle_after_minutes": 30}
        assert merge_legacy_raw(config, raw) is True
        assert config["humanize"]["enabled"] is False
        assert config["humanize"]["min_length"] == 3
        assert config["proactive"]["silence_after_minutes"] == 30
        assert "idle_after_minutes" not in config["proactive"]
        assert "enabled" not in config  # 顶层旧扁平键已清

    def test_respects_user_new_settings(self):
        """raw 新组里显式存在的新键是用户新设置——旧值不得覆盖。"""
        config = {"time": {"enable_life": False}}
        raw = {
            "life": {"enable_life": True},
            "time": {"enable_life": False},  # 用户已显式改过新键
        }
        merge_legacy_raw(config, raw)
        assert config["time"]["enable_life"] is False

    def test_noop_on_already_migrated_raw(self):
        config = {"time": {"enable_life": True}, "typing": {"debounce_enable": True}}
        raw = {"time": {"enable_life": True}, "typing": {"debounce_enable": True}}
        before = json.dumps(config, sort_keys=True)
        assert merge_legacy_raw(config, raw) is False
        assert json.dumps(config, sort_keys=True) == before

    def test_invalid_inputs_guarded(self):
        assert merge_legacy_raw(None, {}) is False
        assert merge_legacy_raw({}, None) is False
        assert merge_legacy_raw({}, {}) is False


class TestF1HostIntegration:
    """真实宿主 AstrBotConfig 剥离 → merge_legacy_raw 恢复（tmp 路径，不碰 live）。"""

    def _host_config(self, tmp_path, raw):
        from astrbot.core.config.astrbot_config import AstrBotConfig as HostConfig

        schema = json.loads((_ROOT / "_conf_schema.json").read_text(encoding="utf-8"))
        path = tmp_path / "astrbot_plugin_wanna_be_human_config.json"
        path.write_text(json.dumps(raw, ensure_ascii=False), encoding="utf-8")
        return HostConfig(config_path=str(path), schema=schema), path

    def test_host_strips_then_merge_restores_and_persists(self, tmp_path):
        raw = {
            "life": {"enable_life": True, "enable_llm_timeline": True},
            "debounce": {"enable": False, "debounce_time": 8.0},
        }
        cfg, path = self._host_config(tmp_path, raw)
        # 宿主剥离：旧组消失，新组被填默认值（debounce_enable 默认 True）
        assert "life" not in cfg
        assert "debounce" not in cfg
        assert cfg["typing"]["debounce_enable"] is True
        assert cfg["time"]["enable_llm_timeline"] is False
        # 恢复
        assert merge_legacy_raw(cfg, raw) is True
        assert cfg["time"]["enable_life"] is True
        assert cfg["time"]["enable_llm_timeline"] is True
        assert cfg["typing"]["debounce_enable"] is False
        assert cfg["typing"]["debounce_time"] == 8.0
        # 沿用既有 save_config 落盘后再读回，值仍在（且不再被剥离）
        cfg.save_config()
        persisted = json.loads(path.read_text(encoding="utf-8-sig"))
        assert persisted["typing"]["debounce_enable"] is False
        assert persisted["time"]["enable_llm_timeline"] is True
        cfg2, _ = self._host_config(tmp_path, persisted)
        assert cfg2["typing"]["debounce_enable"] is False
        assert merge_legacy_raw(cfg2, persisted) is False

    def test_host_strips_false_value_restored_against_true_default(self, tmp_path):
        """life.enable_life 默认 True：用户旧值 False 必须被恢复（非默认巧合）。"""
        raw = {"life": {"enable_life": False}}
        cfg, _ = self._host_config(tmp_path, raw)
        assert cfg["time"]["enable_life"] is True  # 被宿主重置为默认
        assert merge_legacy_raw(cfg, raw) is True
        assert cfg["time"]["enable_life"] is False


# ======================================================================
# W1/W2/W4：TypingPresence 会话匹配停止 / 并发锁 / 空 umo 口径
# ======================================================================
class TestStopForSessionMatch:
    def test_stop_for_matching_session_stops(self):
        bot = FakeBot()
        presence = TypingPresence(sleep=NeverSleep(), clock=FakeClock())

        async def scenario():
            await presence.start(FakeEvent(bot=bot))
            assert presence.active
            await presence.stop_for("aiocqhttp:FriendMessage:10001")
            assert not presence.active
            assert presence.session_key == ""

        run(scenario())

    def test_stop_for_other_session_keeps_active(self):
        """W1 核心：A 活跃时 B 的结算路径不得误停 A。"""
        bot = FakeBot()
        presence = TypingPresence(sleep=NeverSleep(), clock=FakeClock())

        async def scenario():
            await presence.start(FakeEvent(bot=bot))
            await presence.stop_for("aiocqhttp:FriendMessage:999")
            assert presence.active
            assert presence.session_key == "aiocqhttp:FriendMessage:10001"
            await presence.stop()

        run(scenario())

    def test_stop_for_empty_key_never_stops(self):
        bot = FakeBot()
        presence = TypingPresence(sleep=NeverSleep(), clock=FakeClock())

        async def scenario():
            await presence.start(FakeEvent(bot=bot))
            await presence.stop_for("")
            await presence.stop_for(None)
            assert presence.active
            await presence.stop()

        run(scenario())

    def test_start_empty_umo_no_userid_fallback(self):
        """W4：空 umo 不再以 user_id 兜底；任何 stop_for 都不匹配（含 uid）。"""
        bot = FakeBot()
        presence = TypingPresence(sleep=NeverSleep(), clock=FakeClock())

        async def scenario():
            assert await presence.start(FakeEvent(bot=bot, umo="")) is True
            assert presence.session_key == ""
            await presence.stop_for("10001")  # uid 兜底口径已废除
            assert presence.active
            await presence.stop_for("")
            assert presence.active
            await presence.stop()  # 无条件 stop 仍可停
            assert not presence.active

        run(scenario())


class TestConcurrentStart:
    def test_concurrent_start_no_leak_single_target(self):
        """W2：并发 start 串行化——无泄漏任务、无错目标补发。

        旧实现（无锁）：A 的 _send_once 让出期间 B 覆写字段，A 随后创建的
        循环读 self._bot（已是 B）→ 向 B 重复补发且失去引用停不掉。
        """
        bot = YieldingBot()
        clock = FakeClock()
        presence = TypingPresence(sleep=_fast_sleep(clock), clock=clock)
        ev_a = FakeEvent(bot=bot, uid="111", umo="aiocqhttp:FriendMessage:111")
        ev_b = FakeEvent(bot=bot, uid="222", umo="aiocqhttp:FriendMessage:222")

        async def scenario():
            ra, rb = await asyncio.gather(
                presence.start(ev_a, interval=1.0, max_seconds=3.0),
                presence.start(ev_b, interval=1.0, max_seconds=3.0),
            )
            assert ra is True and rb is True
            assert presence.session_key == "aiocqhttp:FriendMessage:222"
            assert len(presence._tasks) <= 1  # 无失去引用的泄漏任务
            for _ in range(200):
                if not presence.active:
                    break
                await asyncio.sleep(0)
            await presence.stop()
            assert presence._tasks == set()
            leftover = [
                t for t in asyncio.all_tasks()
                if t is not asyncio.current_task() and not t.done()
            ]
            assert leftover == []

        run(scenario())
        # A 只有首帧；B 首帧 + 2 次补发（interval=1、max=3）。
        # 泄漏任务会向 B 额外补发（旧实现此处 >3）。
        assert _sends_to(bot, "111") == 1
        assert _sends_to(bot, "222") == 3
        assert len(bot.calls) == 4
        for action, params in bot.calls:
            assert action == "set_input_status"
            assert params["event_type"] == EVENT_TYPE_TYPING

    def test_stop_cancels_all_created_tasks(self):
        bot = FakeBot()
        presence = TypingPresence(sleep=NeverSleep(), clock=FakeClock())

        async def scenario():
            await presence.start(FakeEvent(bot=bot))
            assert len(presence._tasks) == 1
            task = next(iter(presence._tasks))
            await presence.stop()
            assert task.done()
            assert presence._tasks == set()
            assert presence._task is None

        run(scenario())

    def test_replaced_session_never_sends_to_old_target(self):
        """错目标回归：A 被 B 顶掉后，时钟推进到时限也不得再向 A 补发。"""
        bot = FakeBot()
        clock = FakeClock()
        presence = TypingPresence(sleep=_fast_sleep(clock), clock=clock)

        async def scenario():
            await presence.start(
                FakeEvent(bot=bot, uid="111", umo="aiocqhttp:FriendMessage:111"),
                interval=1.0, max_seconds=60.0,
            )
            await presence.start(
                FakeEvent(bot=bot, uid="222", umo="aiocqhttp:FriendMessage:222"),
                interval=1.0, max_seconds=3.0,
            )
            for _ in range(200):
                if not presence.active:
                    break
                await asyncio.sleep(0)
            await presence.stop()

        run(scenario())
        assert _sends_to(bot, "111") == 1  # 仅首帧
        assert _sends_to(bot, "222") == 3


# ======================================================================
# W3：流式路径补停
# ======================================================================
class StreamEvent:
    def __init__(self, *, extra=None, supports_streaming=False,
                 umo="aiocqhttp:FriendMessage:111"):
        self.unified_msg_origin = umo
        self._extra = dict(extra or {})
        self.platform_meta = SimpleNamespace(
            support_streaming_message=supports_streaming
        )

    def get_extra(self, key, default=None):
        return self._extra.get(key, default)

    def set_extra(self, key, value):
        self._extra[key] = value

    def get_platform_name(self):
        return "aiocqhttp"


def _stream_stub(provider_settings: dict):
    cfg = {"provider_settings": provider_settings}
    return SimpleNamespace(context=SimpleNamespace(get_config=lambda umo=None: cfg))


class TestStreamingDetection:
    @pytest.mark.parametrize(
        "ps,extra,supports,expected",
        [
            # 宿主开关开/关
            ({"streaming_response": True}, None, False, True),
            ({"streaming_response": False}, None, False, False),
            ({}, None, False, False),
            # 会话级覆盖优先（internal.py:176-177）
            ({"streaming_response": True}, {"enable_streaming": False}, False, False),
            ({"streaming_response": False}, {"enable_streaming": True}, False, True),
            # turn_off + 平台不支持流式 → 宿主回落普通发送（internal.py:302-305）
            ({"streaming_response": True,
              "unsupported_streaming_strategy": "turn_off"}, None, False, False),
            ({"streaming_response": True,
              "unsupported_streaming_strategy": "turn_off"}, None, True, True),
            # realtime_segmenting（默认策略）不受平台能力影响
            ({"streaming_response": True,
              "unsupported_streaming_strategy": "realtime_segmenting"},
             None, False, True),
        ],
    )
    def test_detection_matrix(self, ps, extra, supports, expected):
        stub = _stream_stub(ps)
        event = StreamEvent(extra=extra, supports_streaming=supports)
        assert (
            main_mod.HumanizerPlugin._streaming_output_enabled(stub, event)
            is expected
        )

    def test_config_read_failure_treated_as_non_streaming(self):
        def boom(umo=None):
            raise RuntimeError("config unavailable")

        stub = SimpleNamespace(context=SimpleNamespace(get_config=boom))
        event = StreamEvent()
        assert (
            main_mod.HumanizerPlugin._streaming_output_enabled(stub, event) is False
        )


class _StubPlugin:
    """只带 W3 所需端口的桩——直接复用真实钩子方法（装饰器返回原函数）。"""

    humanize_response = main_mod.HumanizerPlugin.humanize_response
    _streaming_output_enabled = main_mod.HumanizerPlugin._streaming_output_enabled


class TestStreamingStopWiring:
    def _setup(self, provider_settings):
        bot = FakeBot()
        presence = TypingPresence(sleep=NeverSleep(), clock=FakeClock())
        stub = _StubPlugin()
        stub.context = _stream_stub(provider_settings).context
        stub._typing_presence = presence
        return bot, presence, stub

    def test_streaming_response_stops_presence_for_session(self):
        bot, presence, stub = self._setup({"streaming_response": True})
        event = StreamEvent()

        async def scenario():
            await presence.start(FakeEvent(bot=bot, uid="111",
                                           umo="aiocqhttp:FriendMessage:111"))
            assert presence.active
            # 空文本走 is_blank 早退——W3 补停必须在其之前生效
            await stub.humanize_response(event, SimpleNamespace(completion_text=""))
            assert not presence.active

        run(scenario())

    def test_non_streaming_keeps_presence_until_send(self):
        bot, presence, stub = self._setup({"streaming_response": False})
        event = StreamEvent()

        async def scenario():
            await presence.start(FakeEvent(bot=bot, uid="111",
                                           umo="aiocqhttp:FriendMessage:111"))
            await stub.humanize_response(event, SimpleNamespace(completion_text=""))
            assert presence.active  # 非流式仍由发送侧钩子停
            await presence.stop()

        run(scenario())

    def test_streaming_stop_only_matches_own_session(self):
        """W3 补停同样按会话匹配：他会话 presence 不被误停。"""
        bot, presence, stub = self._setup({"streaming_response": True})
        event = StreamEvent(umo="aiocqhttp:FriendMessage:999")

        async def scenario():
            await presence.start(FakeEvent(bot=bot, uid="111",
                                           umo="aiocqhttp:FriendMessage:111"))
            await stub.humanize_response(event, SimpleNamespace(completion_text=""))
            assert presence.active
            await presence.stop()

        run(scenario())


# ======================================================================
# W6：silence_event 语义
# ======================================================================
class SilenceFakeEvent:
    def __init__(self, stop_raises=False):
        self.llm_calls: list[bool] = []
        self.stopped = False
        self.cleared = 0
        self._stop_raises = stop_raises
        self._force_stopped = False

    def should_call_llm(self, call_llm: bool):
        self.llm_calls.append(call_llm)

    def clear_result(self):
        self.cleared += 1

    def stop_event(self):
        if self._stop_raises:
            raise RuntimeError("stop_event unavailable")
        self.stopped = True


class TestSilenceEventSemantics:
    def test_silence_disables_llm(self):
        """宿主语义 True=允许 LLM；静音必须传 False（W6）。"""
        event = SilenceFakeEvent()
        silence_event(event)
        assert event.llm_calls == [False]
        assert event.stopped is True
        assert event.cleared >= 1

    def test_silence_fallback_keeps_stop_behavior(self):
        event = SilenceFakeEvent(stop_raises=True)
        silence_event(event)
        assert event.llm_calls == [False]
        assert event._force_stopped is True  # stop_event 兜底行为不变

    def test_silence_none_event_noop(self):
        silence_event(None)  # 不抛异常


# ======================================================================
# A3 / A4 / S3 / 日更守卫 / W1 接线（源码契约）
# ======================================================================
def _func_src(name: str) -> str:
    tree = ast.parse(_MAIN_SRC)
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == name:
            return ast.get_source_segment(_MAIN_SRC, node) or ""
    return ""


class TestWiringContracts:
    def test_w1_delay_hook_stops_via_finally_stop_for(self):
        """_typing_delay_before_send 统一在 finally 中 stop_for(umo)，覆盖全部早退与异常分支。"""
        src = _func_src("_typing_delay_before_send")
        assert "finally:" in src
        assert src.count("self._typing_presence.stop_for(") >= 1
        assert "self._typing_presence.stop()" not in src
        assert 'getattr(event, "unified_msg_origin", "")' in src

    def test_after_message_sent_uses_stop_for(self):
        src = _func_src("_on_bot_sent")
        assert "self._typing_presence.stop_for(" in src
        assert "self._typing_presence.stop()" not in src

    def test_unconditional_stop_only_in_terminate(self):
        # 无条件 stop() 仅保留给 terminate（契约③）
        assert _MAIN_SRC.count("self._typing_presence.stop()") == 1
        assert "self._typing_presence.stop()" in _func_src("terminate")
        assert _MAIN_SRC.count("self._typing_presence.stop_for(") >= 3

    def test_a3_emotion_getter_injected(self):
        src = _func_src("__init__")
        assert "emotion_config_getter" in src
        # v4.3.2（P1-2）：注入的是 _emotion_state_getter（bool 档位键走
        # _emo_flag），而非此前裸读 _emo 的 lambda。
        assert "_emotion_state_getter" in src
        assert "def _emotion_state_getter" in _MAIN_SRC
        assert "_emo_flag(key" in _MAIN_SRC
        # 签名探测守卫：轨 B 参数未就位/热重载旧缓存时不传
        assert "inspect.signature" in src

    def test_a4_followup_checks_active_window(self):
        src = _func_src("_proactive_loop")
        # 追问分支：in_quiet or not in_active（对照常规分支）
        assert "if in_quiet(now_dt, quiet) or not in_active:" in src
        # 窗外到期重排到 next_active_start（追问段内）
        followup_seg = src.split("self._proactive_followups.items()")[1]
        assert "next_active_start(now_dt, active_spec)" in followup_seg
        assert 'fu["due_ts"]' in followup_seg

    def test_s3_apply_warning_line(self):
        # v4.3.14：style_learn 实现下沉 services/style_commands.py。
        svc_src = (
            Path(__file__).resolve().parent.parent / "services" / "style_commands.py"
        ).read_text(encoding="utf-8")
        assert (
            "提示：学到的语料会作为风格示例用于所有会话（含群聊），请确认内容可公开。"
            in svc_src
        )

    def test_daily_loop_guards_double_generation(self):
        # v4.3.14：日更循环实现下沉 services/life_timeline.py。
        svc_src = (
            Path(__file__).resolve().parent.parent / "services" / "life_timeline.py"
        ).read_text(encoding="utf-8")
        assert "plugin._life_generating" in svc_src
        assert "plugin._life_gen_tasks.get(date)" in svc_src
        # 守卫必须在 await 生成之前
        loop_seg = svc_src.split("async def life_daily_loop")[1]
        assert loop_seg.find("plugin._life_generating") < loop_seg.find(
            "await plugin._generate_life_async(now, date)"
        )

    def test_f1_stash_wiring(self):
        # import 期捕获 + __init__ 消费（消费先于三个既有迁移调用）
        assert "_capture_raw_config_stash()" in _MAIN_SRC
        init_src = _func_src("__init__")
        assert "_consume_raw_config_stash()" in init_src
        assert "merge_legacy_raw(self.config, _raw_legacy)" in init_src
        assert init_src.find("merge_legacy_raw") < init_src.find("migrate_flat_to_groups(")