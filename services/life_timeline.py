# -*- coding: utf-8 -*-
"""生活状态与每日 LLM 时间线服务（v4.3.14 从 main.py 抽离）。

承接基础日程模板渲染、每日 LLM 时间线懒加载/日更循环、模板回退与提示词组装。
通过 ``plugin`` 门面读写配置、缓存与后台任务注册表，保持 ``main.py`` 为薄编排层。
"""

from __future__ import annotations

import asyncio
import re
from datetime import timedelta
from typing import Any

from astrbot.api import logger

from humanizer_core.life import (
    build_life_context,
    mood_for_day,
    parse_schedule,
    resolve_doing,
)
from humanizer_core.llm_target import parse_configured_target
from humanizer_core.time_flow import (
    LifeState,
    TimelineEntry,
    basic_schedule_to_timeline,
    build_life_slot_text,
    extract_json_object,
    minute_of_day,
    now_cn,
    parse_schedule_template,
    select_current_slot,
)
from humanizer_core.llm_calls import invoke_llm

LIFE_MAX_AUTO_FAILURES = 3
LIFE_GEN_TIMEOUT = 90.0


def persona_prompt_text(persona: Any) -> str:
    if isinstance(persona, dict):
        return str(persona.get("prompt") or persona.get("system_prompt") or "").strip()
    if persona is not None:
        return str(
            getattr(persona, "prompt", "") or getattr(persona, "system_prompt", "") or ""
        ).strip()
    return ""


def life_activity_text(
    schedule: str,
    fallback: str,
    mood_pool: tuple[str, ...],
    enable_mood: bool,
    *,
    now_fn: Any = now_cn,
) -> str:
    """只渲染「正在做什么 + 心情」两行（时间行由墙钟统一提供，不重复）。"""
    now = now_fn()
    doing = resolve_doing(parse_schedule(schedule), now)
    if not doing:
        doing = fallback
    mood = mood_for_day(now, mood_pool) if enable_mood else ""
    lines = []
    if doing:
        lines.append(f"你正在：{doing}")
    if mood:
        lines.append(f"心情：{mood}")
    return "\n".join(lines)


def life_block(
    plugin: Any,
    compact: bool | None = None,
    *,
    now_fn: Any = now_cn,
) -> str:
    """构建基础生活状态文本（v2.5 日程模板；v4.3.13 统一东八区 now_cn）。"""
    if not plugin._time_flag("enable_life", True):
        return ""
    try:
        schedule = str(plugin._life("schedule") or "").strip() or None
        fallback = str(plugin._life("fallback_doing") or "").strip()
        pool = plugin._life("mood_pool")
        if isinstance(pool, str) and pool.strip():
            mood_pool = tuple(
                p.strip() for p in pool.replace("，", ",").split(",") if p.strip()
            )
        else:
            mood_pool = ()
        use_compact = (
            bool(plugin._time("enable_gap", True)) if compact is None else bool(compact)
        )
        if use_compact:
            return plugin._life_activity_text(
                schedule or "",
                fallback,
                mood_pool,
                bool(plugin._life("mood_enabled", True)),
            )
        return build_life_context(
            now_fn(),
            schedule=schedule or "",
            fallback_doing=fallback,
            mood_pool=mood_pool,
            enable_mood=bool(plugin._life("mood_enabled", True)),
        )
    except Exception as e:  # noqa: BLE001
        if plugin._life("debug", False):
            logger.warning(f"[Humanizer] 生活状态构建失败（已跳过）: {e}")
        return ""


def life_state_text(plugin: Any) -> tuple[str, str]:
    """生活状态文本 + 行标签（主语明确限定为 bot 自己）。"""
    if not plugin._time_flag("enable_life", True):
        return "", "你自己当前状态"
    if bool(plugin._life("enable_llm_timeline", False)):
        text = plugin._llm_timeline_text()
        if text:
            return text, "你自己当前时段"
    return plugin._life_block(compact=True), "你自己当前状态"


def llm_timeline_text(plugin: Any, *, now_fn: Any = now_cn) -> str:
    """LLM 生活时间线时段文案（无当日时间线/生成中时返回空串，绝不阻塞回复）。"""
    try:
        now = now_fn()
        state = plugin._ensure_life_state(now)
        if state is None:
            return ""
        match = select_current_slot(state.timeline, minute_of_day(now))
        if match is None:
            return ""
        return build_life_slot_text(
            state,
            match,
            mood_enabled=bool(plugin._life("mood_enabled", True)),
            mood_pool=str(plugin._life("mood_pool") or "").strip(),
        )
    except Exception as e:  # noqa: BLE001
        if plugin._life("debug", False):
            logger.warning(f"[Humanizer] LLM 时间线渲染失败（已跳过）: {e}")
        return ""


def ensure_life_state(
    plugin: Any,
    now: Any,
    *,
    max_auto_failures: int = LIFE_MAX_AUTO_FAILURES,
) -> LifeState | None:
    """取当日生活线；没有则触发后台生成，失败超限回退模板。"""
    date = now.date().isoformat()
    cur = plugin._life_state_cache.get(date)
    if cur is None and plugin._life_store is not None:
        cur = plugin._life_store.current_for_date(date)
    if cur is not None:
        return cur
    if plugin._life_store is not None:
        plugin._life_store.archive_before_generation(date)
    if plugin._life_failures.get(date, 0) >= max_auto_failures:
        return plugin._fallback_life_state(date)
    existing = plugin._life_gen_tasks.get(date)
    if existing is not None and not existing.done():
        return None
    if not plugin._life_generating:
        try:
            plugin._life_generating = True
            task = asyncio.create_task(plugin._generate_life_async(now, date))
            plugin._life_gen_tasks[date] = task
            plugin._bg_tasks.track(task, f"life:{date}")
            task.add_done_callback(
                lambda t, d=date: plugin._life_gen_tasks.pop(d, None)
            )
        except RuntimeError:
            plugin._life_generating = False
    return None


async def generate_life_async(plugin: Any, now: Any, date: str) -> None:
    """后台生成当日生活时间线，成败更新失败计数。"""
    plugin._life_generating = True
    try:
        state = await plugin._generate_life_state(now, date)
        if state is not None:
            plugin._life_failures.pop(date, None)
        else:
            plugin._life_failures[date] = plugin._life_failures.get(date, 0) + 1
    finally:
        plugin._life_generating = False


async def generate_life_state(
    plugin: Any,
    now: Any,
    date: str,
    extra: str | None = None,
) -> LifeState | None:
    """用 LLM 生成当日生活时间线并落盘；失败返回 None。"""
    if plugin._life_store is not None:
        try:
            plugin._life_store.archive_before_generation(date)
        except Exception as e:  # noqa: BLE001
            logger.warning(f"[Humanizer] 生活时间线归档失败（忽略）: {e}")
    history = (
        plugin._life_store.get_recent_history(date, limit=3)
        if plugin._life_store is not None
        else []
    )
    persona = await plugin._get_life_persona()
    prompt = plugin._build_life_prompt(date, persona, history, extra)
    text = await plugin._call_llm_for_timeline(prompt)
    if not text:
        return None
    data = extract_json_object(text)
    if not isinstance(data, dict):
        return None
    state = LifeState.from_dict(data)
    if state is None or state.status != "ok" or state.date != date:
        return None
    state.generated_at = now.strftime("%Y-%m-%d %H:%M")
    plugin._life_state_cache[date] = state
    if plugin._life_store is not None:
        plugin._life_store.set(state)
    logger.info(f"[Humanizer] 已生成 {date} 生活时间线（{len(state.timeline)} 条）")
    return state


async def get_life_persona(plugin: Any) -> str:
    """获取生活时间线生成用的人设（会话无关，退默认人设）。"""
    pm = getattr(plugin.context, "persona_manager", None)
    if pm is None:
        return ""
    try:
        result = await pm.get_default_persona_v3()
    except Exception:  # noqa: BLE001
        return ""
    text = plugin._persona_prompt_text(result)
    return text if text else ""


def build_life_prompt(
    plugin: Any,
    date: str,
    persona: str,
    history: Any,
    extra: str | None = None,
) -> str:
    """组装生活时间线生成提示词（内置模板 / 自定义模板占位符替换）。"""
    hist_lines = []
    for st in history[-3:]:
        slots = "；".join(f"{e.time}{e.schedule}" for e in st.timeline[:8])
        hist_lines.append(f"[{st.date}] {st.schedule_summary or ''} {slots}")
    history_text = "\n".join(hist_lines) if hist_lines else "（无，首次生成）"
    persona_text = persona.strip() if persona else "（未配置，按普通年轻人的日常生成）"
    extra_text = (extra or "").strip()
    tpl = str(plugin._life("prompt_template", "") or "").strip()
    if not tpl:
        use_builtin = True
    elif "{date}" not in tpl:
        logger.warning("[Humanizer] prompt_template 缺少 {date} 占位符，已回退内置模板")
        use_builtin = True
    else:
        use_builtin = False
    if use_builtin:
        return (
            "你为一个聊天机器人角色规划“今天的一天生活时间线”，用于对话时作为背景状态。\n\n"
            f"角色设定：\n{persona_text}\n\n"
            f"日期：{date}\n\n"
            f"最近几天的生活（保持连贯、有变化，不要照抄）：\n{history_text}\n\n"
            "要求：\n"
            "1. 只输出一个 JSON 对象，不要输出任何其他文字，不要用 markdown 代码块。\n"
            '2. 结构：{"date": "YYYY-MM-DD", "schedule_summary": "一句话概括今天", '
            '"timeline": [{"time": "...", "schedule": "...", "mood": "...", '
            '"location": "...", "note": "..."}]}\n'
            "3. date 必须等于上面的日期；timeline 至少 5 条、从凌晨到深夜覆盖全天。\n"
            '4. time 用 "HH:MM-HH:MM"（如 "08:00-12:00"）或自然时段名'
            "（凌晨/早上/上午/中午/下午/傍晚/晚上/深夜）。\n"
            "5. schedule 是简短的名词短语（在做什么）；mood/location/note 可选、简短自然。\n"
            "6. 生活平凡真实、贴合角色设定；不要出现任何对话对象，"
            "不要编排与用户的约定或互动。"
            + (f"\n\n附加约束：\n{extra_text}" if extra_text else "")
        )
    table = {
        "date": date,
        "persona": persona_text,
        "history": history_text,
        "extra": extra_text,
    }

    def _sub(m):
        key = m.group(1)
        return table.get(key, m.group(0))

    return re.sub(r"\{([a-z_]+)\}", _sub, tpl)


async def call_llm_for_timeline(
    plugin: Any,
    prompt: str,
    *,
    timeout_sec: float = LIFE_GEN_TIMEOUT,
) -> str:
    """调用 LLM 生成生活时间线；失败/超时返回空串。"""
    provider_id = await plugin._resolve_aux_provider_id(None)
    if not provider_id:
        logger.warning("[Humanizer] 无可用 LLM 提供商，跳过生活时间线生成")
        return ""
    configured = str(plugin._life("extract_model", "") or "").strip()
    configured_provider, configured_model = parse_configured_target(
        plugin.context, configured
    )
    try:
        resp = await invoke_llm(
            plugin.context.llm_generate,
            prompt=prompt,
            provider_id=configured_provider or provider_id,
            model=configured_model,
            timeout=plugin._bounded_timeout(timeout_sec, fallback=90.0),
        )
    except Exception as e:  # noqa: BLE001
        logger.warning(f"[Humanizer] 生活时间线 LLM 调用失败: {e}")
        return ""
    return str(getattr(resp, "completion_text", None) or "").strip()


def fallback_life_state(plugin: Any, date: str) -> LifeState:
    """LLM 生成失败时的三级模板兜底（内存缓存，不落盘）。"""
    cached = plugin._life_fallback_cache.get(date)
    if cached is not None:
        return cached
    schedule_text = str(plugin._life("schedule") or "")
    entries = parse_schedule_template(schedule_text)
    if not entries:
        entries = basic_schedule_to_timeline(schedule_text)
    if not entries:
        doing = str(plugin._life("fallback_doing") or "在休息").strip() or "在休息"
        entries = [TimelineEntry("00:00-24:00", doing, {})]
    state = LifeState(
        date=date,
        schedule_summary=str(plugin._life("day_note", "") or "").strip(),
        timeline=entries,
        status="ok",
        generated_at="",
    )
    plugin._life_fallback_cache[date] = state
    return state


async def life_daily_loop(plugin: Any, *, now_fn: Any = now_cn) -> None:
    """LLM 生活时间线日更：每天 00:05（北京时间）预生成当日时间线。"""
    while True:
        try:
            now = now_fn()
            target = now.replace(hour=0, minute=5, second=0, microsecond=0)
            if target <= now:
                target += timedelta(days=1)
            await asyncio.sleep(max(1.0, (target - now).total_seconds()))
            if not bool(plugin._time_flag("enable_life", True)) or not bool(
                plugin._life("enable_llm_timeline", False)
            ):
                continue
            now = now_fn()
            date = now.date().isoformat()
            cur = plugin._life_state_cache.get(date)
            if cur is None and plugin._life_store is not None:
                cur = plugin._life_store.current_for_date(date)
            if cur is None:
                existing_gen = plugin._life_gen_tasks.get(date)
                if plugin._life_generating or (
                    existing_gen is not None and not existing_gen.done()
                ):
                    continue
                await plugin._generate_life_async(now, date)
        except asyncio.CancelledError:
            return
        except Exception as e:  # noqa: BLE001
            logger.warning(f"[Humanizer] 生活时间线日更循环异常: {e}")
            await asyncio.sleep(60)
