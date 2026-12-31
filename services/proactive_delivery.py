# -*- coding: utf-8 -*-
"""主动消息 Agent Pipeline 构建、阶段发送、aiocqhttp self_id 路由与历史写回服务。

v4.3.14 从 main.py 抽离。接收 ``runtime`` 符号字典（来自 main 模块 globals），
确保既有测试对 main 模块级符号（如 ``build_main_agent`` / ``AgentWakeupEvent`` /
``MainAgentBuildConfig``）的 monkeypatch 行为 100% 保持一致。
"""

from __future__ import annotations

import asyncio
import inspect
from typing import Any

from astrbot.api import logger
from astrbot.api.all import MessageChain
from astrbot.api.event import AstrMessageEvent

from humanizer_core.proactive import extract_last_messages


async def generate_proactive_reply(
    plugin: Any,
    umo: str,
    prompt: str,
    *,
    runtime: dict[str, Any],
    run_state: dict | None = None,
) -> tuple[str | None, object | None, object | None]:
    """通过 AgentWakeupEvent/CronMessageEvent + build_main_agent 走完整 Agent Pipeline 生成主动回复。"""
    agent_pipeline_api = runtime.get("_AGENT_PIPELINE_API") or "unknown"
    message_session_cls = runtime["MessageSession"]
    platform_meta_cls = runtime["PlatformMetadata"]
    agent_wakeup_cls = runtime.get("AgentWakeupEvent")
    cron_event_cls = runtime.get("CronMessageEvent")
    has_pipeline = bool(runtime.get("HAS_AGENT_PIPELINE"))
    build_config_cls = runtime["MainAgentBuildConfig"]
    build_main_agent_fn = runtime["build_main_agent"]
    call_event_hook_fn = runtime["call_event_hook"]
    event_type_cls = runtime["EventType"]
    agent_timeout = float(runtime.get("_PROACTIVE_AGENT_TIMEOUT", 180.0))

    logger.debug(
        f"[Humanizer] pipeline start (api={agent_pipeline_api}) "
        f"umo={umo[:40]}… prompt_len={len(prompt)}"
    )
    session = message_session_cls.from_str(umo)
    resolved_self_id = plugin._resolve_platform_self_id(umo) or "astrbot"
    cron_meta = platform_meta_cls(
        name="cron",
        description="CronJob",
        id=session.platform_id,
        support_proactive_message=False,
    )
    if agent_wakeup_cls is not None:
        cron_event = agent_wakeup_cls(
            context=plugin.context,
            session=session,
            platform_meta=cron_meta,
            prompt=prompt,
            source="plugin",
            source_id="humanizer_proactive",
        )
        try:
            cron_event.message_obj.self_id = resolved_self_id
        except Exception:  # noqa: BLE001
            pass
        cron_event.set_extra("humanizer_proactive", True)
    else:
        cron_event = cron_event_cls(
            context=plugin.context,
            session=session,
            message=prompt,
            extras={"humanizer_proactive": True},
            sender_id=resolved_self_id,
        )
        if has_pipeline:
            try:
                cron_event.platform_meta = cron_meta
            except Exception as e:  # noqa: BLE001
                logger.debug(f"[Humanizer] 覆写主动事件平台元数据失败: {e}")

    base_event_send = cron_event.send

    async def _proactive_event_send(message):
        if message is None:
            return
        routed = await plugin._send_aiocqhttp_with_self_id(umo, message)
        if routed is True:
            if isinstance(cron_event, AstrMessageEvent):
                await AstrMessageEvent.send(cron_event, message)
            else:
                setattr(cron_event, "_has_send_oper", True)
            return
        return await base_event_send(message)

    cron_event.send = _proactive_event_send

    astr_conf = plugin.context.get_config(umo=umo)
    config_fields = getattr(build_config_cls, "__dataclass_fields__", {})
    if callable(getattr(build_config_cls, "from_config", None)):
        config = build_config_cls.from_config(astr_conf or {})
        for _f, _v in (
            ("streaming_response", False),
            ("llm_safety_mode", False),
            ("add_cron_tools", False),
            ("enable_message_delivery", False),
            ("call_request_hook", True),
        ):
            if hasattr(config, _f):
                setattr(config, _f, _v)
    else:
        provider_settings = (
            astr_conf.get("provider_settings", {}) if astr_conf else {}
        )
        config_defaults: dict[str, object] = {
            "tool_call_timeout": 120,
            "tool_schema_mode": "full",
            "sanitize_context_by_modalities": False,
            "context_limit_reached_strategy": "truncate_by_turns",
            "llm_compress_instruction": "",
            "llm_compress_provider_id": "",
            "max_context_length": -1,
            "dequeue_context_length": 1,
            "safety_mode_strategy": "system_prompt",
            "computer_use_runtime": "local",
            "max_quoted_fallback_images": 20,
        }
        config_kwargs = {
            key: provider_settings.get(key, default)
            for key, default in config_defaults.items()
            if key in config_fields
        }
        for _f, _v in (
            ("streaming_response", False),
            ("llm_safety_mode", False),
            ("provider_settings", provider_settings),
        ):
            if _f in config_fields:
                config_kwargs[_f] = _v
        if "add_cron_tools" in config_fields:
            config_kwargs["add_cron_tools"] = False
        if "enable_message_delivery" in config_fields:
            config_kwargs["enable_message_delivery"] = False
        if "call_request_hook" in config_fields:
            config_kwargs["call_request_hook"] = True
        if "timezone" in config_fields:
            config_kwargs["timezone"] = (
                astr_conf.get("timezone") if astr_conf else None
            )
        if "llm_compress_keep_recent_ratio" in config_fields:
            config_kwargs["llm_compress_keep_recent_ratio"] = (
                provider_settings.get("llm_compress_keep_recent_ratio", 0.15)
            )
        elif "llm_compress_keep_recent" in config_fields:
            config_kwargs["llm_compress_keep_recent"] = provider_settings.get(
                "llm_compress_keep_recent", 4
            )
        config = build_config_cls(**config_kwargs)

    try:
        build_params = inspect.signature(build_main_agent_fn).parameters
    except (TypeError, ValueError):
        build_params = {}
    supports_apply_reset = "apply_reset" in build_params
    build_kwargs: dict[str, object] = {
        "event": cron_event,
        "plugin_context": plugin.context,
        "config": config,
        "provider": None,
        "req": None,
    }
    if supports_apply_reset:
        build_kwargs["apply_reset"] = False
        if hasattr(config, "call_request_hook"):
            setattr(config, "call_request_hook", False)

    result = await build_main_agent_fn(**build_kwargs)
    hook_already_called = (not supports_apply_reset) and bool(
        getattr(config, "call_request_hook", False)
    )
    if not result or not result.agent_runner:
        if hook_already_called and getattr(
            cron_event, "is_stopped", lambda: False
        )():
            logger.debug(f"[Humanizer] OnLLMRequestEvent 终止主动消息: {umo}")
            setattr(cron_event, "_humanizer_terminated", True)
            return None, cron_event, None
        logger.warning(f"[Humanizer] build_main_agent 返回空结果: {umo}")
        return None, cron_event, None

    reset_coro = getattr(result, "reset_coro", None)
    reset_consumed = False

    def _discard_reset() -> None:
        if reset_coro and not reset_consumed:
            reset_coro.close()

    if not hook_already_called:
        try:
            terminated = await call_event_hook_fn(
                cron_event, event_type_cls.OnLLMRequestEvent, result.provider_request
            )
        except Exception:
            _discard_reset()
            raise
        if terminated:
            _discard_reset()
            logger.debug(f"[Humanizer] OnLLMRequestEvent 终止主动消息: {umo}")
            setattr(cron_event, "_humanizer_terminated", True)
            return None, cron_event, None

        if reset_coro:
            try:
                await reset_coro
            except Exception as e:  # noqa: BLE001
                logger.warning(
                    f"[Humanizer] 会话重置钩子执行失败（不影响本轮生成）: {e}"
                )
            reset_consumed = True

    runner = result.agent_runner
    conv_writer = getattr(result, "conversation_events", None)
    if conv_writer is not None:
        try:
            conv_writer.closed = True
        except Exception:  # noqa: BLE001
            pass
    if getattr(runner, "_conversation_event_sink", None) is not None:
        try:
            runner._conversation_event_sink = None
        except Exception:  # noqa: BLE001
            pass
    ctx_cfg = getattr(runner, "request_context_manager_config", None)
    if getattr(ctx_cfg, "request_event_emitter", None) is not None:
        try:
            ctx_cfg.request_event_emitter = None
        except Exception:  # noqa: BLE001
            pass

    if run_state is not None:
        run_state["llm_invoked"] = True
    try:
        await asyncio.wait_for(
            plugin._drain_runner(runner), timeout=agent_timeout
        )
    except asyncio.TimeoutError:
        logger.warning(f"[Humanizer] 主动消息 agent 生成超时({umo})")
        _discard_reset()
        if cron_event is not None:
            setattr(cron_event, "_humanizer_pipeline_failed", True)
        return None, cron_event, None

    llm_resp = runner.get_final_llm_resp()
    conversation = getattr(getattr(result, "provider_request", None), "conversation", None)
    if not llm_resp or not llm_resp.completion_text:
        logger.debug(f"[Humanizer] Agent 无文本响应: {umo}")
        if cron_event is not None and not runtime["was_already_sent_by_agent"](cron_event):
            setattr(cron_event, "_humanizer_pipeline_failed", True)
        _discard_reset()
        return None, cron_event, conversation

    if str(getattr(llm_resp, "role", "") or "").strip().lower() == "err":
        logger.warning(
            f"[Humanizer] 主动消息模型返回错误响应(role=err)，已丢弃: "
            f"{str(llm_resp.completion_text)[:120]!r} ({umo})"
        )
        plugin._bump_stats("proactive_model_error")
        if cron_event is not None:
            setattr(cron_event, "_humanizer_pipeline_failed", True)
        _discard_reset()
        return None, cron_event, None

    response_text = llm_resp.completion_text.strip()
    if not response_text:
        if cron_event is not None and not runtime["was_already_sent_by_agent"](cron_event):
            setattr(cron_event, "_humanizer_pipeline_failed", True)
        _discard_reset()
        return None, cron_event, conversation
    return response_text, cron_event, conversation


async def save_proactive_history(
    plugin: Any,
    umo: str,
    response_text: str,
    conversation: object | None = None,
    *,
    runtime: dict[str, Any],
) -> None:
    """把主动消息写回会话历史（确认发送成功后调用）。"""
    try:
        conv_mgr = plugin.context.conversation_manager
        if conversation is None:
            curr_cid = await conv_mgr.get_curr_conversation_id(umo)
            if not curr_cid:
                logger.debug(f"[Humanizer] 会话为空，跳过主动消息历史写回: {umo}")
                return
            conversation = await conv_mgr.get_conversation(umo, curr_cid)
        if not conversation:
            logger.debug(f"[Humanizer] 会话不存在，跳过历史写回: {umo}")
            return
        cid = getattr(conversation, "cid", None)
        if not cid:
            return

        user_prompt = "[主动消息] 请自然地延续对话。"
        if runtime.get("HAS_NEW_MESSAGE_API"):
            try:
                user_cls = runtime["UserMessageSegment"]
                assistant_cls = runtime["AssistantMessageSegment"]
                text_part_cls = runtime["TextPart"]
                user_msg = user_cls(content=[text_part_cls(text=user_prompt)])
                assistant_msg = assistant_cls(
                    content=[text_part_cls(text=response_text)]
                )
                await conv_mgr.add_message_pair(
                    cid=cid,
                    user_message=user_msg,
                    assistant_message=assistant_msg,
                )
                return
            except Exception as e:  # noqa: BLE001
                logger.debug(
                    f"[Humanizer] add_message_pair(新API) 失败，降级 dict: {e}"
                )

        await conv_mgr.add_message_pair(
            cid=cid,
            user_message={"role": "user", "content": user_prompt},
            assistant_message={"role": "assistant", "content": response_text},
        )
    except Exception as e:  # noqa: BLE001
        logger.warning(f"[Humanizer] 主动消息历史写回失败({umo}): {e}")


def resolve_platform_self_id(plugin: Any, umo: str) -> str:
    """解析该会话应使用的 OneBot self_id。"""
    try:
        platform_id = str(umo).split(":", 1)[0]
        platform = plugin.context.get_platform_inst(platform_id)
        clients = (
            getattr(getattr(platform, "bot", None), "_wsr_api_clients", None)
            if platform is not None
            else None
        )
        keys = [str(k) for k in clients if k] if isinstance(clients, dict) else []
        umo_sid = getattr(plugin, "_umo_self_ids", {}).get(umo, "")
        plat_sid = getattr(plugin, "_platform_self_ids", {}).get(platform_id, "")
        if keys:
            if umo_sid and umo_sid in keys:
                return umo_sid
            if plat_sid and plat_sid in keys:
                return plat_sid
            if len(keys) == 1:
                return keys[0]
            if platform is not None:
                meta = platform.meta()
                mid = str(getattr(meta, "id", "") or "")
                if mid in keys:
                    return mid
            return ""
        return umo_sid or plat_sid or ""
    except Exception:  # noqa: BLE001
        return ""


def aiocqhttp_diag_suffix(plugin: Any, umo: str, exc: BaseException) -> str:
    """ApiNotAvailable 报错时附带连接数与 self_id 诊断。"""
    if type(exc).__name__ != "ApiNotAvailable":
        return ""
    try:
        platform_id = str(umo).split(":", 1)[0]
        platform = plugin.context.get_platform_inst(platform_id)
        bot = getattr(platform, "bot", None) if platform is not None else None
        clients = getattr(bot, "_wsr_api_clients", None)
        client_count = len(clients) if isinstance(clients, dict) else -1
        sid = plugin._resolve_platform_self_id(umo) or "-"
        return f" [aiocqhttp diag: self_id={sid}, wsr_clients={client_count}]"
    except Exception:  # noqa: BLE001
        return ""


async def send_aiocqhttp_with_self_id(
    plugin: Any, umo: str, chain: MessageChain
) -> bool | None:
    """在 aiocqhttp 平台上显式携带 self_id 发送消息。"""
    parts = str(umo).split(":", 2)
    if len(parts) != 3:
        return None
    platform_id, msg_type, raw_session_id = parts
    platform = plugin.context.get_platform_inst(platform_id)
    if platform is None:
        return None
    bot = getattr(platform, "bot", None)
    if bot is None or not hasattr(bot, "send_private_msg"):
        return None
    if not isinstance(getattr(bot, "_wsr_api_clients", None), dict):
        return None
    is_group = msg_type == "GroupMessage"
    session_id = raw_session_id.split("_")[-1] if is_group else raw_session_id
    if not session_id or not session_id.isdigit():
        return None
    self_id = plugin._resolve_platform_self_id(umo)
    if not self_id:
        return None
    try:
        from aiocqhttp import Event as OneBotEvent
        from astrbot.core.platform.sources.aiocqhttp.aiocqhttp_message_event import (
            AiocqhttpMessageEvent,
        )
    except ImportError:
        return None
    self_id_val: int | str = int(self_id) if self_id.isdigit() else self_id
    synthetic_event = OneBotEvent({"self_id": self_id_val})
    await AiocqhttpMessageEvent.send_message(
        bot=bot,
        message_chain=chain,
        event=synthetic_event,
        is_group=is_group,
        session_id=session_id,
    )
    return True


async def send_via_stages(
    plugin: Any,
    event: object,
    text: str,
    *,
    runtime: dict[str, Any],
) -> bool:
    """通过完整装饰/响应阶段发送主动消息（ResultDecorateStage + RespondStage）。"""
    result_content_type = runtime["ResultContentType"]
    pipeline_ctx_cls = runtime["PipelineContext"]
    decorate_stage_cls = runtime["ResultDecorateStage"]
    respond_stage_cls = runtime["RespondStage"]
    try:
        result = event.plain_result(text)
        result.set_result_content_type(result_content_type.LLM_RESULT)
        event.set_result(result)
        setattr(event, "__is_llm_reply", True)

        plugin_manager = getattr(plugin.context, "_star_manager", None)
        if not plugin_manager:
            result = event.get_result()
            if result and result.chain:
                await event.send(result)
                event.clear_result()
                return True
            event.clear_result()
            return False

        pipe_ctx = pipeline_ctx_cls(
            plugin.context.get_config(umo=event.unified_msg_origin),
            plugin_manager,
            event.get_platform_id(),
        )

        old_platform_meta = event.platform_meta
        platform = plugin.context.get_platform_inst(event.get_platform_id())
        if platform:
            event.platform_meta = platform.meta()

        send_confirmed = False
        original_send = event.send

        async def tracked_send(*args, **kwargs):
            nonlocal send_confirmed
            r = await original_send(*args, **kwargs)
            if r is not False and getattr(event, "_has_send_oper", False):
                send_confirmed = True
            return r

        event.send = tracked_send
        try:
            for stage_cls in (decorate_stage_cls, respond_stage_cls):
                stage = stage_cls()
                await stage.initialize(pipe_ctx)
                processed = stage.process(event)
                if hasattr(processed, "__aiter__"):
                    async for _ in processed:
                        pass
                else:
                    await processed
                if event.is_stopped():
                    break
            return send_confirmed
        finally:
            event.send = original_send
            event.platform_meta = old_platform_meta
    except Exception as e:  # noqa: BLE001
        logger.warning(
            f"[Humanizer] 主动消息发送阶段失败({getattr(event, 'unified_msg_origin', '?')}): {e}"
        )
        return False


async def get_last_messages(plugin: Any, umo: str) -> tuple[str, str]:
    """从会话历史取最近一条用户消息与 AI 消息。"""
    last_user, last_ai = "", ""
    try:
        conv_mgr = plugin.context.conversation_manager
        cid = await conv_mgr.get_curr_conversation_id(umo)
        if not cid:
            return last_user, last_ai
        conv = await conv_mgr.get_conversation(umo, cid)
        if not conv or not conv.history:
            return last_user, last_ai
        last_user, last_ai = extract_last_messages(conv.history)
    except Exception as e:  # noqa: BLE001
        logger.warning(f"[Humanizer] 读取会话历史失败({umo}): {e}")
    return last_user, last_ai


async def get_curr_persona_prompt(plugin: Any, umo: str) -> str:
    """获取当前会话生效的人设提示词（兼容 AstrBot ≤4.29 与 4.30+）。"""
    try:
        conv_mgr = plugin.context.conversation_manager
        cid = await conv_mgr.get_curr_conversation_id(umo)
        if not cid:
            return ""
        conv = await conv_mgr.get_conversation(umo, cid)
        conv_persona_id = getattr(conv, "persona_id", None) if conv else None
        platform_name = umo.split(":")[0] if ":" in umo else "webchat"
        persona_manager = plugin.context.persona_manager
        try:
            resolved = await persona_manager.resolve_selected_persona(
                umo=umo, platform_name=platform_name
            )
            persona = resolved[1] if len(resolved) > 1 else None
        except TypeError:
            _, persona, _, _ = await persona_manager.resolve_selected_persona(
                umo=umo,
                conversation_persona_id=conv_persona_id,
                platform_name=platform_name,
                provider_settings={},
            )
        if persona and isinstance(persona, dict):
            return str(persona.get("prompt") or "").strip()
    except Exception as e:  # noqa: BLE001
        logger.warning(f"[Humanizer] 读取会话人设失败({umo}): {e}")
    return ""
