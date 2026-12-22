# -*- coding: utf-8 -*-
"""Optional request/confirmed-delivery adapter; never changes sending policy.

Only metadata reaches the engine. UMO and resolved persona are transient scope
inputs, not event fields. A failed persona resolution disables this request.
"""
from __future__ import annotations

import asyncio
import hashlib
import json
import sys
import time
import uuid
from collections.abc import Callable, Mapping
from pathlib import Path

from humanizer_core.growth_engine import normalize_config
from humanizer_core.growth_service import GrowthService


def _friend_message_types() -> frozenset[str]:
    """Resolve the host's private-chat enum only if the framework is already up.

    Importing ``astrbot.core`` here would initialize the framework and, without
    ASTRBOT_ROOT, make it write ``data/cmd_config.json`` under the current
    directory (observed leak). The literal stays as the documented fallback.
    """
    values = {"FriendMessage"}
    if "astrbot" in sys.modules:
        try:
            from astrbot.core.platform.message_type import MessageType  # type: ignore

            values.add(str(MessageType.FRIEND_MESSAGE.value))
        except Exception:
            pass
    return frozenset(values)


_FRIEND_TYPES = _friend_message_types()

#: 失败日志节流窗口（秒）。成长观察是逐消息调用，异常若逐条记录会把日志刷爆；
#: 首次失败立刻记一行，之后同类失败按窗口折叠并带累计次数。
_FAILURE_LOG_INTERVAL = 600.0


def _log_warning(message: str) -> None:
    """失败可观测出口：宿主 logger 可用就写 warning，离线单测里静默跳过。"""
    try:
        from astrbot.api import logger

        logger.warning(f"[Humanizer] {message}")
    except Exception:  # noqa: BLE001
        pass


class GrowthAdapter:
    def __init__(self, data_dir: Path | None, config_getter: Callable, context):
        self._config_getter = config_getter
        self._context = context
        # R8-F：成长域此前把异常全吞（prepare/note_bot/observe_delivery/tick 的
        # except 里 return），线上「成长页没数据」无法区分三种情况：没启用 /
        # 真的没有消息 / 每次都在抛异常。这里补计数 + 节流日志，并在 snapshot()
        # 里随同一份响应暴露（控制台可直接读，不需要改 main.py）。
        # 注意顺序：失败容器必须先于 GrowthService 初始化——构造期 _config()
        # 抛异常时 _record_failure 就会用到它们。
        self._failures: dict[str, int] = {}
        self._last_failure = ''
        self._failure_logged_at: dict[str, float] = {}
        self.service = GrowthService(data_dir, self._config())
        self._last_tick = 0.0

    def _record_failure(self, kind: str, exc: BaseException) -> None:
        """累计一次失败并节流记录一行日志；绝不向外抛。"""
        self._failures[kind] = self._failures.get(kind, 0) + 1
        # 只保留「哪一步 + 异常类型」进快照：异常原文可能带路径/账号，
        # 快照会经 Web 响应到控制台，不把原文放进去。
        self._last_failure = f"{kind}:{type(exc).__name__}"
        now = time.time()
        total = self._failures[kind]
        last = self._failure_logged_at.get(kind, 0.0)
        if total == 1 or now - last >= _FAILURE_LOG_INTERVAL:
            self._failure_logged_at[kind] = now
            detail = ''
            # growth.debug 打开时才带异常原文（默认关，避免路径/账号进日志）。
            live_config = getattr(getattr(self, 'service', None), 'config', None) or {}
            if bool(live_config.get('debug')):
                detail = f'：{str(exc)[:160]}'
            _log_warning(
                f'成长观察器 {kind} 失败（累计 {total} 次，最近 {type(exc).__name__}{detail}）'
            )

    def failures(self) -> dict[str, int]:
        """失败计数副本（只读；供 snapshot/测试使用）。"""
        return dict(self._failures)

    def _config(self) -> dict:
        try:
            return normalize_config(self._config_getter())
        except Exception as exc:  # noqa: BLE001
            self._record_failure('config', exc)
            return normalize_config({})

    def _active(self) -> bool:
        cfg = self._config()
        self.service.configure(cfg)
        return cfg['enabled']

    @staticmethod
    def _private(event) -> bool:
        # CronMessageEvent.message_obj.type is always FRIEND_MESSAGE. The UMO,
        # not is_private_chat(), is authoritative for synthesized events too.
        try:
            parts = str(event.unified_msg_origin).split(':', 2)
            return len(parts) == 3 and parts[1] in _FRIEND_TYPES and bool(parts[0] and parts[2])
        except Exception:
            return False

    @staticmethod
    def _get(event, key, default=None):
        try:
            value = event.get_extra(key)
            return default if value is None else value
        except Exception:
            return getattr(event, key, default)

    @staticmethod
    def _set(event, key, value):
        try:
            event.set_extra(key, value)
        except Exception:
            setattr(event, key, value)

    @classmethod
    def _turn_id(cls, event) -> str:
        value = cls._get(event, '_humanizer_growth_turn')
        if not value:
            span = getattr(getattr(event, 'trace', None), 'span_id', None)
            value = hashlib.sha256(str(span or uuid.uuid4().hex).encode()).hexdigest()
            cls._set(event, '_humanizer_growth_turn', value)
        return value

    async def prepare(self, event, req) -> tuple[str, str]:
        """Bind once per request event, count a user turn, render cached facts."""
        if not self._active() or not self._private(event):
            return '', ''
        try:
            self._set(event, '_humanizer_growth_scope', None)
            conversation = getattr(req, 'conversation', None)
            if conversation is None:
                return '', ''
            manager = self._context.persona_manager
            # v4.3.12：对齐 main._get_curr_persona_prompt 的双宿主兼容策略——
            # 宿主 4.30+ 签名收敛为 (*, umo, platform_name) -> 3 元组；
            # 宿主 ≤4.29 接受 conversation_persona_id / provider_settings -> 4 元组。
            try:
                resolved = await manager.resolve_selected_persona(
                    umo=event.unified_msg_origin,
                    platform_name=event.get_platform_name(),
                )
            except TypeError:
                cfg = self._context.get_config(umo=event.unified_msg_origin) or {}
                resolved = await manager.resolve_selected_persona(
                    umo=event.unified_msg_origin,
                    conversation_persona_id=conversation.persona_id,
                    platform_name=event.get_platform_name(),
                    provider_settings=cfg.get('provider_settings', {}),
                )
            if len(resolved) == 3:
                selected, persona, special = resolved
            else:
                selected, persona, _, special = resolved
            # Include content identity too: editing a persona in place must not
            # silently reuse a different personality's observations.
            persona_prompt = persona.get('prompt', '') if isinstance(persona, Mapping) else ''
            content_key = hashlib.sha256(str(persona_prompt).encode('utf-8')).hexdigest()
            scope = hashlib.sha256(json.dumps(
                [str(event.unified_msg_origin), selected, bool(special), content_key], ensure_ascii=True,
            ).encode('utf-8')).hexdigest()
            self._set(event, '_humanizer_growth_scope', scope)
            turn = self._turn_id(event)
            now = time.time()
            if event.get_platform_name() != 'cron' and not self._get(event, 'humanizer_proactive', False):
                # Every private inbound message counts as one user turn; an
                # image-only message records length 0 and exposes no content.
                text = str(getattr(event, 'message_str', '') or '').strip()
                await asyncio.to_thread(self.service.note_user, scope, 'user:' + turn, now, min(len(text), 1000000))
            return await asyncio.to_thread(self.service.render, scope, now)
        except Exception as exc:  # noqa: BLE001
            # Do not guess an "unknown" persona or combine unrelated scopes.
            # R8-F：失败计数 + 节流日志，否则 persona 解析 API 变更会让成长域
            # 整整一版静默失效（旧实现此处只有 return）。
            self._record_failure('prepare', exc)
            self._set(event, '_humanizer_growth_scope', None)
            return '', ''

    def note_bot(self, event, text_length: int, source: str = 'reply') -> bool:
        if not self._active() or not self._private(event):
            return False
        scope = self._get(event, '_humanizer_growth_scope')
        if not scope or type(text_length) is not int or text_length <= 0:
            return False
        try:
            return self.service.note_bot(scope, 'bot:' + self._turn_id(event), time.time(), min(text_length, 1000000), source)
        except Exception as exc:  # noqa: BLE001
            self._record_failure('delivery', exc)
            return False

    def observe_delivery(self, event) -> None:
        """Observe successful send returns, including the split-bubble path.

        after_message_sent also runs after some send failures and is skipped for
        a cleared split chain. Do not use it as an acknowledgement. Each turn is
        counted once; text_length is the first acknowledged text fragment only.
        """
        if not self._active() or not self._private(event):
            return
        if not self._get(event, '_humanizer_growth_scope'):
            return
        if self._get(event, '_humanizer_growth_observed', False):
            return
        original_send = event.send

        async def observed_send(message, *args, **kwargs):
            outcome = await original_send(message, *args, **kwargs)
            try:
                # Cron send can return normally after a False transport result.
                is_cron = bool(self._get(event, 'humanizer_proactive', False)) or event.get_platform_name() == 'cron'
                if outcome is False or (is_cron and not getattr(event, '_has_send_oper', False)):
                    return outcome
                chain = getattr(message, 'chain', ()) or ()
                length = sum(len(str(getattr(comp, 'text', '') or '')) for comp in chain)
                if length:
                    await asyncio.to_thread(self.note_bot, event, length, 'proactive' if is_cron else 'reply')
            except Exception as exc:  # noqa: BLE001
                # 发送包装内的任何异常都不得改变 transport 结果，但也必须可观测。
                self._record_failure('delivery', exc)
            return outcome

        event.send = observed_send
        self._set(event, '_humanizer_growth_observed', True)

    def tick(self, now: float) -> None:
        if not self._active():
            return
        interval = self.service.config['tick_minutes'] * 60
        if now - self._last_tick >= interval:
            # R8-F：main._time_flush_loop 对 growth.tick 只有裸 `except: pass`
            # （无日志），失败在日志里完全不可见；这里先兜住并计数，让
            # 「维护循环一直在抛异常」可被控制台读到。
            try:
                self.service.tick(now)
            except Exception as exc:  # noqa: BLE001
                self._record_failure('tick', exc)
                return
            self._last_tick = now

    def snapshot(self, scope_id: str = '') -> dict:
        self.service.configure(self._config())
        state = self.service.snapshot(scope_id)
        # R8-F：适配器层失败（配置读取 / persona 解析 / 发送观察 / 维护 tick）
        # 不会进 GrowthService 的 pending/stuck 计数器，此前在控制台完全不可见。
        # 合并进同一份快照，前端忽略未知字段，无需改 webui/src。
        if self._failures:
            state['adapter_failures'] = dict(self._failures)
            state['adapter_last_failure'] = self._last_failure
        return state

    def events(self, scope_id: str = '', limit: int = 50) -> list:
        self.service.configure(self._config())
        return self.service.events(scope_id, limit)

    def diary(
        self, scope_id: str = '', days: int = 7, tz_offset_minutes: int = 0
    ) -> dict:
        """v4.3.2（P1-1）：成长日记委托。

        此前 adapter 只有 snapshot/events，web_growth_diary 调 growth.diary
        必抛 AttributeError → 路由恒 503（growth.enabled=false 也不能幸免）。
        与 snapshot/events 一致：先按当前配置刷新服务，再投影（禁用态由
        GrowthService.diary 返回零值日记，不报错）。
        """
        self.service.configure(self._config())
        return self.service.diary(scope_id, days, tz_offset_minutes)

    def close(self) -> None:
        self.service.close()
