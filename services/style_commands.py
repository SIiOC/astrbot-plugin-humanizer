# -*- coding: utf-8 -*-
"""风格档案命令、语料导入、colleague 转换与自动提炼服务（v4.3.14 从 main.py 抽离）。"""

from __future__ import annotations

import os
import random
from typing import Any

from astrbot.api import logger
from astrbot.api.all import MessageChain
from astrbot.api.event import AstrMessageEvent

from style_core.colleague_import import (
    build_colleague_import_prompt,
    parse_colleague_meta,
)
from style_core.corpus import (
    append_learned_pairs,
    append_pairs_to_pool,
    new_files,
    parse_corpus_text,
    pool_stats,
    read_pool,
    sample_merged,
)
from style_core.extract_prompt import build_extract_prompt, build_refine_prompt
from style_core.history import (
    collect_pairs_from_db,
    filter_new_pairs,
    summarize_pairs,
)
from style_core.profiles import (
    add_correction,
    find_profile,
    list_profile_names,
    normalize_profile,
    save_profile_file,
)

COLLEAGUE_INPUT_MAX_BYTES = 128 * 1024


def _plain_chain(text: str) -> MessageChain:
    return MessageChain().message(text)


def resolve_allowed_corpus_path(plugin: Any, body: str) -> str:
    """把用户给的语料路径解析为插件数据目录内的绝对路径；越界或不存在返回空串。"""
    raw = (body or "").strip()
    if not raw:
        return ""
    allow_dirs = list(getattr(plugin, "_style_upload_dirs", None) or [])
    if not allow_dirs:
        try:
            from astrbot.core.utils.astrbot_path import get_astrbot_plugin_data_path

            pd = get_astrbot_plugin_data_path()
            allow_dirs = [
                os.path.join(pd, "astrbot_plugin_wanna_be_human"),
                os.path.join(pd, "astrbot_plugin_human_style"),
            ]
        except Exception:  # noqa: BLE001
            allow_dirs = [os.path.dirname(plugin._user_corpus_path)]

    expanded = os.path.expanduser(raw)
    candidates: list[str] = []
    if os.path.isabs(expanded):
        candidates.append(expanded)
    else:
        for d in allow_dirs:
            candidates.append(os.path.join(d, expanded))
        candidates.append(expanded)

    existing_outside = False
    for cand in candidates:
        if not os.path.isfile(cand):
            continue
        real_candidate = os.path.realpath(cand)
        for d in allow_dirs:
            if plugin._is_within_dir(real_candidate, d):
                return real_candidate
        existing_outside = True

    if existing_outside:
        logger.warning(f"[HumanStyle] 拒绝越界语料路径: {body!r}")
    return ""


async def load_custom_corpus_files(plugin: Any) -> list[str]:
    """读取配置里用户上传的自定义语料文件，导入用户语料池（幂等去重）。"""
    newly_imported: list[str] = []
    try:
        files = plugin._cfg("custom_corpus_files") or []
        if not isinstance(files, list) or not files:
            return newly_imported
        base_dir = None
        try:
            from astrbot.core.utils.astrbot_path import get_astrbot_plugin_data_path

            pd = get_astrbot_plugin_data_path()
            mine = os.path.join(pd, "astrbot_plugin_wanna_be_human")
            legacy = os.path.join(pd, "astrbot_plugin_human_style")
            base_dir = mine
            plugin._style_upload_dirs = [mine, legacy]
        except Exception:  # noqa: BLE001
            base_dir = None
            plugin._style_upload_dirs = []
        imported = 0
        for rel in files:
            if not isinstance(rel, str) or rel in plugin._imported_files:
                continue
            if (
                os.path.isabs(rel)
                or ".." in rel.split(os.sep)
                or ".." in rel.split("/")
            ):
                logger.warning(f"[HumanStyle] 拒绝越界语料路径: {rel!r}")
                continue
            abs_path = ""
            for d in getattr(
                plugin, "_style_upload_dirs", [base_dir] if base_dir else []
            ):
                if not d:
                    continue
                cand = os.path.join(d, rel)
                try:
                    if os.path.isfile(cand) and plugin._is_within_dir(cand, d):
                        abs_path = os.path.realpath(cand)
                        break
                except OSError:
                    continue
            if not abs_path or not os.path.isfile(abs_path):
                continue
            try:
                with open(abs_path, "r", encoding="utf-8", errors="replace") as f:
                    text = f.read()
                pairs = parse_corpus_text(text, os.path.basename(abs_path))
                added = append_pairs_to_pool(plugin._user_corpus_path, pairs)
                plugin._imported_files.add(rel)
                plugin._save_style_state()
                newly_imported.append(rel)
                imported += added
            except Exception as e:  # noqa: BLE001
                logger.warning(f"[HumanStyle] 自定义语料 {rel} 导入失败: {e}")
        if imported:
            logger.info(
                f"[HumanStyle] 自定义语料已导入 {imported} 对到用户语料池（与内置语料结合）"
            )
    except Exception as e:  # noqa: BLE001
        logger.warning(f"[HumanStyle] 自定义语料加载失败: {e}")
    return newly_imported


async def maybe_extract_from_config(
    plugin: Any, newly_imported: list[str] | None = None
) -> None:
    """配置界面驱动的提炼动作（rebuild_style 或新增上传自动提炼）。"""
    try:
        if plugin._cfg("rebuild_style", False):
            target = str(plugin._cfg("active_style") or "").strip() or "我的风格"
            logger.info(f"[HumanStyle] 配置触发：重新提炼风格「{target}」…")
            await plugin._build_profile(target, n=50, reply_to=None)
            plugin._set_cfg("rebuild_style", False)
            await plugin.config.save_config_async()
            logger.info(f"[HumanStyle] 风格「{target}」已重新提炼")
            return
        if newly_imported is None:
            files = plugin._cfg("custom_corpus_files") or []
            if not new_files(files, sorted(plugin._imported_files)):
                return
            newly_imported = await plugin._load_custom_corpus_files()
        if not newly_imported:
            return
        if not plugin._cfg("auto_extract_on_upload", True):
            return
        logger.info(
            f"[HumanStyle] 检测到 {len(newly_imported)} 个新上传语料文件，自动提炼「我的风格」…"
        )
        await plugin._build_profile("我的风格", n=50, reply_to=None)
    except Exception as e:  # noqa: BLE001
        logger.warning(f"[HumanStyle] 配置驱动提炼失败（已跳过）: {e}")


async def load_colleague_input(
    plugin: Any,
    body: str,
    *,
    max_bytes: int = COLLEAGUE_INPUT_MAX_BYTES,
) -> tuple[str, str]:
    """读取 colleague 导入输入，返回 (persona_text, meta_text)。"""
    allow_dirs = plugin._colleague_allow_dirs()

    def in_allowed(real_p: str) -> bool:
        return any(plugin._is_within_dir(real_p, d) for d in allow_dirs)

    expanded_dir = os.path.expanduser(body.strip())
    if os.path.isdir(expanded_dir):
        real_dir = os.path.realpath(expanded_dir)
        if not in_allowed(real_dir):
            logger.warning(f"[Humanizer] 拒绝越界 colleague 目录: {body!r}")
            return "", ""
        meta_text, persona_text = "", ""
        for fn in ("meta.json", "persona.md", "persona.txt"):
            p = os.path.join(expanded_dir, fn)
            if not os.path.isfile(p):
                continue
            real_p = os.path.realpath(p)
            if not (plugin._is_within_dir(real_p, real_dir) and in_allowed(real_p)):
                logger.warning(f"[Humanizer] 拒绝越界 colleague 文件: {p!r}")
                continue
            content = plugin._read_capped(real_p, max_bytes)
            if fn.startswith("meta"):
                meta_text = content
            else:
                persona_text = content
        return persona_text, meta_text

    candidate = plugin._resolve_allowed_corpus_path(body)
    if candidate:
        content = plugin._read_capped(candidate, max_bytes)
        if os.path.basename(candidate).startswith("meta"):
            return "", content
        return content, ""

    if plugin._looks_like_file_path(body):
        logger.warning(
            f"[Humanizer] colleague 文件路径不可用或越界，已拒绝按纯文本处理: {body!r}"
        )
        return "", ""

    if len(body.strip()) > 20:
        max_chars = max(max_bytes // 4, 1000)
        return body[:max_chars], ""
    return "", ""


async def cmd_style_import_colleague(
    plugin: Any, event: AstrMessageEvent, arg: str = ""
) -> None:
    parts = arg.split(maxsplit=1)
    if len(parts) < 2:
        await event.send(
            _plain_chain(
                "用法：/style_import_colleague <风格名> <persona.md|meta.json|目录|粘贴文本>\n"
                "把 colleague-skill 的人物人格产物转成风格档案。传目录时读取其中的 meta.json + persona.md。"
            )
        )
        return
    name = parts[0].strip()
    body = parts[1].strip()
    if len(name) > 32:
        await event.send(_plain_chain("风格名最多 32 个字符，请换一个更短的名称。"))
        return
    if plugin._building:
        await event.send(_plain_chain("已有提炼任务在运行，请稍后再试。"))
        return

    persona_text, meta_text = await plugin._load_colleague_input(body)
    if not persona_text and not meta_text:
        await event.send(
            _plain_chain(
                "未能读取到有效输入。请提供 persona.md 文本/路径，或一个包含 meta.json + persona.md 的目录。"
            )
        )
        return
    meta = parse_colleague_meta(meta_text) if meta_text else None
    prompt = build_colleague_import_prompt(
        meta, persona_text, source_note="colleague-skill"
    )
    await event.send(_plain_chain("正在把 colleague 人格转换为风格档案…"))
    result = await plugin._call_llm_for_profile(prompt, event)
    if result is None:
        return
    profile = normalize_profile(result)
    profile["name"] = name
    save_profile_file(plugin._styles_dir, profile)
    plugin._set_cfg("active_style", name)
    await plugin.config.save_config_async()
    plugin._inject_schema_options()
    await event.send(
        _plain_chain(
            f"风格档案「{name}」已从 colleague 人格导入并启用。\n"
            f"人设：{profile.get('persona', '')}\n"
            f"口癖：{'、'.join('「' + c + '」' for c in profile.get('catchphrases', [])[:5]) or '无'}\n"
            f"决策规则 {len(profile.get('decision_rules', []))} 条，人际脚本 {len(profile.get('interaction_scripts', []))} 条，"
            f"纠错记录 {len(profile.get('corrections', []))} 条。"
        )
    )


async def cmd_style_correct(
    plugin: Any, event: AstrMessageEvent, arg: str = ""
) -> None:
    parts = arg.split(maxsplit=1)
    if len(parts) < 2:
        await event.send(
            _plain_chain("用法：/style_correct <风格名> <场景>：<错误说法> → <正确说法>")
        )
        return
    name = parts[0].strip()
    body = parts[1].strip()
    profile = find_profile(plugin._styles_dir, name)
    if profile is None:
        await event.send(
            _plain_chain(
                f"找不到风格 {name!r}。先用 /style_build 或 /style_import_colleague 生成档案。"
            )
        )
        return
    scene, wrong, correct = "", "", ""
    if "→" in body:
        before, correct = body.rsplit("→", 1)
        correct = correct.strip()
        if "：" in before:
            scene, wrong = before.split("：", 1)
            scene, wrong = scene.strip(), wrong.strip()
        elif ":" in before:
            scene, wrong = before.split(":", 1)
            scene, wrong = scene.strip(), wrong.strip()
    if not (scene and wrong and correct):
        await event.send(
            _plain_chain(
                "格式无法解析。用：/style_correct <风格名> <场景>：<错误说法> → <正确说法>"
            )
        )
        return
    new_profile, err = add_correction(profile, scene, wrong, correct)
    if err:
        await event.send(_plain_chain(f"无法添加纠错记录：{err}"))
        return
    save_profile_file(plugin._styles_dir, new_profile)
    await event.send(
        _plain_chain(
            f"已为「{name}」添加纠错记录（共 {len(new_profile['corrections'])} 条）：\n"
            f"场景「{scene}」：不说「{wrong}」，应说「{correct}」"
        )
    )


async def cmd_style_import(
    plugin: Any, event: AstrMessageEvent, arg: str = ""
) -> None:
    raw = (arg or "").strip()
    if not raw:
        await event.send(
            _plain_chain(
                "用法：/style_import <文件路径|语料文本>\n"
                "支持 txt（每行一句）、jsonl、json 数组、csv。"
            )
        )
        return
    if "\n" in raw or raw.startswith(("[", "{")):
        body = raw
    else:
        parts = raw.split(maxsplit=1)
        if len(parts) == 2:
            first = parts[0].strip()
            rest = parts[1].strip()
            is_file_like = (
                os.path.isfile(os.path.expanduser(first))
                or "/" in first
                or "\\" in first
                or first.lower().endswith((".txt", ".json", ".jsonl", ".csv"))
            )
            if not is_file_like and len(first) <= 16 and rest:
                body = rest
            else:
                body = raw
        else:
            body = raw

    text = body
    filename = ""
    candidate = plugin._resolve_allowed_corpus_path(body)
    if candidate:
        try:
            with open(candidate, "r", encoding="utf-8", errors="replace") as f:
                text = f.read(1_000_001)
            filename = os.path.basename(candidate)
        except OSError as e:
            await event.send(_plain_chain(f"读取文件失败：{e}"))
            return
        if len(text) > 1_000_000:
            await event.send(
                _plain_chain("语料过大（超过约 100 万字符），请拆分后再导入。")
            )
            return

    pairs = parse_corpus_text(text, filename)
    if not pairs:
        await event.send(
            _plain_chain("未能从输入中解析出有效对话对（内容过短或格式无法识别）。")
        )
        return

    added = append_pairs_to_pool(plugin._user_corpus_path, pairs)
    if added == 0:
        await event.send(
            _plain_chain(
                f"没有新增内容（全部重复）。用户语料池当前 {pool_stats(plugin._user_corpus_path)['pairs']} 对。"
            )
        )
        return
    plugin._invalidate_kb_index()
    await event.send(
        _plain_chain(
            f"已导入 {added} 对到用户语料池（与内置 base 自动结合，共 "
            f"{pool_stats(plugin._user_corpus_path)['pairs']} 对）。\n"
            "用 /style_build <风格名> 提炼，或 /style_refine <风格名> <新语料> 增量融合。"
        )
    )


async def cmd_style_learn(
    plugin: Any, event: AstrMessageEvent, arg: str = ""
) -> None:
    parts = arg.split()
    mode = parts[0].lower() if parts else "preview"
    limit = 100
    if mode == "apply" and len(parts) >= 2:
        try:
            limit = max(1, min(500, int(parts[1])))
        except (TypeError, ValueError):
            await event.send(_plain_chain("数量需为 1–500 的整数。"))
            return
    if mode not in ("preview", "apply", "status"):
        await event.send(
            _plain_chain(
                "用法：/style_learn [preview|apply N|status]\n"
                "preview=预览可学习条数；apply=写入语料池；status=看池子状态。"
            )
        )
        return

    try:
        from astrbot.core.utils.astrbot_path import get_astrbot_data_path

        db_path = os.path.join(get_astrbot_data_path(), "data_v4.db")
    except Exception:  # noqa: BLE001
        await event.send(_plain_chain("取不到 AstrBot 数据目录，无法读取会话库。"))
        return

    try:
        platform = str(event.get_platform_name() or "")
    except Exception:  # noqa: BLE001
        platform = ""
    try:
        sender = str(event.get_sender_id() or "")
    except Exception:  # noqa: BLE001
        sender = ""
    if not sender:
        await event.send(_plain_chain("取不到发送者 ID，无法定位你的聊天记录。"))
        return

    pairs = collect_pairs_from_db(
        db_path,
        user_id_like=sender,
        platform_id=platform,
        conversation_limit=20,
        pair_limit=200,
    )
    if not pairs and platform:
        pairs = collect_pairs_from_db(
            db_path,
            user_id_like=sender,
            conversation_limit=20,
            pair_limit=200,
        )
    if not pairs:
        await event.send(
            _plain_chain(
                "没有找到可学习的私聊记录。\n"
                "当前 P0 只支持私聊；群聊消息无法区分发言人，暂不采集。"
            )
        )
        return

    fresh = filter_new_pairs(plugin._user_corpus_path, pairs)
    total_stats = summarize_pairs(pairs)
    fresh_stats = summarize_pairs(fresh)
    duplicate = len(pairs) - len(fresh)
    pool = pool_stats(plugin._user_corpus_path)

    if mode == "preview":
        await event.send(
            _plain_chain(
                f"扫描到 {total_stats['count']} 对私聊消息（平均 "
                f"{total_stats['avg_len']} 字，短句 {total_stats['short']} 条）；"
                f"语料池已有 {duplicate} 条重复，可新增 {fresh_stats['count']} 条。\n"
                f"当前用户语料池：{pool.get('pairs', 0)} 对。\n"
                "发送 /style_learn apply [数量] 写入（默认 100，最多 500）。"
            )
        )
        return

    if mode == "status":
        await event.send(
            _plain_chain(
                f"用户语料池：{pool.get('pairs', 0)} 对；"
                f"本次可新增 {fresh_stats['count']} 条（已去重）。\n"
                "预览：/style_learn　写入：/style_learn apply 100"
            )
        )
        return

    selected = fresh[:limit]
    added = append_learned_pairs(plugin._user_corpus_path, selected)
    if added == 0:
        await event.send(_plain_chain("没有新增内容（全部重复）。"))
        return
    plugin._invalidate_kb_index()
    await event.send(
        _plain_chain(
            f"已从聊天记录学习 {added} 对（本次上限 {limit}），"
            f"用户语料池共 {pool_stats(plugin._user_corpus_path).get('pairs', 0)} 对。\n"
            "语料已参与下一次风格指纹；要更新静态风格档案可再发 /style_build <风格名>。\n"
            "提示：学到的语料会作为风格示例用于所有会话（含群聊），请确认内容可公开。"
        )
    )


async def build_profile(
    plugin: Any,
    name: str,
    n: int,
    reply_to: AstrMessageEvent | None,
    pool_name: str | None = None,
) -> None:
    """从「有效语料」采样 n 句 → LLM 提炼档案 → 保存。"""
    base = read_pool(os.path.join(plugin._corpora_dir, "base.jsonl"))
    user = read_pool(plugin._user_corpus_path)
    sampled = sample_merged(base, user, n * 2)
    sentences = [
        r.get("content", "") for r in sampled if r.get("content", "").strip()
    ]
    if len(sentences) < 4:
        if reply_to:
            await reply_to.send(_plain_chain("有效语料太少了（不足 4 句），无法提炼。"))
        return
    prompt = build_extract_prompt(sentences)
    result = await plugin._call_llm_for_profile(prompt, reply_to)
    if result is None:
        return
    profile = normalize_profile(result)
    profile["name"] = name
    save_profile_file(plugin._styles_dir, profile)
    plugin._set_cfg("active_style", name)
    await plugin.config.save_config_async()
    plugin._bump_stats("style_built")
    plugin._inject_schema_options()
    if reply_to:
        await reply_to.send(
            _plain_chain(
                f"风格档案「{name}」已生成并启用（基于有效语料）。\n"
                f"人设：{profile.get('persona', '')}\n"
                f"口癖：{'、'.join('「' + c + '」' for c in profile.get('catchphrases', [])[:5]) or '无'}\n"
                "用 /style_list 查看所有档案。"
            )
        )


async def maybe_auto_build_default(plugin: Any) -> None:
    """首次使用确保有可用风格（无论成败只尝试一次）。"""
    if plugin._auto_built:
        return
    plugin._auto_built = True
    try:
        if not plugin._cfg("auto_build_default", True):
            return
        if str(plugin._cfg("active_style") or "").strip():
            return
        if not plugin._cfg("active_style_autofallback", True):
            return
        names = list_profile_names(plugin._styles_dir)
        if names:
            plugin._set_cfg("active_style", names[0])
            await plugin.config.save_config_async()
            plugin._inject_schema_options()
            logger.info(f"[HumanStyle] 已启用现有风格档案: {names[0]}")
            return
        pool_path = os.path.join(plugin._corpora_dir, "base.jsonl")
        stats = pool_stats(pool_path)
        if stats["empty"] and pool_stats(plugin._user_corpus_path)["empty"]:
            return
        logger.info("[HumanStyle] 首次使用：正在用有效语料自动提炼默认风格…")
        await plugin._build_profile("默认风格", n=50, reply_to=None)
        logger.info("[HumanStyle] 默认风格已自动生成并启用")
    except Exception as e:  # noqa: BLE001
        logger.warning(f"[HumanStyle] 自动提炼默认风格失败: {e}")


async def cmd_style_refine(
    plugin: Any, event: AstrMessageEvent, arg: str = ""
) -> None:
    parts = arg.split(maxsplit=1)
    if len(parts) < 2:
        await event.send(_plain_chain("用法：/style_refine <风格名> <新语料文件|文本>。"))
        return
    name = parts[0].strip()
    body = parts[1].strip()
    profile = find_profile(plugin._styles_dir, name)
    if profile is None:
        await event.send(
            _plain_chain(
                f"找不到风格 {name!r}。先用 /style_build 或 /style_import 生成档案。"
            )
        )
        return
    text = body
    filename = ""
    candidate = plugin._resolve_allowed_corpus_path(body)
    if candidate:
        try:
            _max_bytes = 1024 * 1024
            if os.path.getsize(candidate) > _max_bytes:
                await event.send(_plain_chain("语料文件超过 1MB 上限，请精简后再融合。"))
                return
            with open(candidate, "r", encoding="utf-8", errors="replace") as f:
                text = f.read(_max_bytes + 1)
            filename = os.path.basename(candidate)
        except OSError as e:
            await event.send(_plain_chain(f"读取文件失败：{e}"))
            return
    pairs = parse_corpus_text(text, filename)
    if not pairs:
        await event.send(_plain_chain("未能从输入中解析出有效对话对。"))
        return
    if plugin._building:
        await event.send(_plain_chain("已有提炼任务在运行，请稍后再试。"))
        return
    append_pairs_to_pool(plugin._user_corpus_path, pairs)
    plugin._invalidate_kb_index()
    # 仅采样真实人类表达侧，避免把历史 AI 侧回复混入风格提炼
    all_new = [u for u, _a in pairs if str(u or "").strip()]
    if not all_new:
        all_new = [a for _u, a in pairs if str(a or "").strip()]
    rng = random.Random(42)
    sentences = rng.sample(all_new, min(60, len(all_new)))
    prompt = build_refine_prompt(profile, sentences)
    await event.send(_plain_chain("正在融合新旧语料，生成更新后的风格档案…"))
    result = await plugin._call_llm_for_profile(prompt, event)
    if result is None:
        return
    new_profile = normalize_profile(result)
    new_profile["name"] = name
    save_profile_file(plugin._styles_dir, new_profile)
    plugin._set_cfg("active_style", name)
    await plugin.config.save_config_async()
    await event.send(
        _plain_chain(
            f"风格档案「{name}」已融合更新。\n"
            f"人设：{new_profile.get('persona', '')}\n"
            f"口癖：{'、'.join('「' + c + '」' for c in new_profile.get('catchphrases', [])[:5]) or '无'}"
        )
    )
