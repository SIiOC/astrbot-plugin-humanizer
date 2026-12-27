# -*- coding: utf-8 -*-
"""
配置结构迁移：扁平结构 → humanize/proactive 两个分组。

v1.3.0 之前 _conf_schema.json 是扁平结构（enabled、enable_llm_rewrite、rewrite_model ...
全部在顶层）。v1.3.0 之后改为两个平级 object 分组：
- "humanize"：润色设置
- "proactive"：主动聊天

AstrBot 的 AstrBotConfig 用新 schema 生成嵌套默认配置后，会把已保存的扁平配置
合并到顶层（self.update(conf)），因此会出现"顶层既有 humanize/proactive 分组
（默认值），又有旧的扁平键（用户设置）"的混合状态。本模块负责把旧扁平键的
用户设置迁移进对应分组，并删除旧扁平键，最后保存。

纯函数、不依赖 astrbot，便于单元测试。
"""

from __future__ import annotations

# 旧版扁平结构的所有顶层键
_OLD_TOP_KEYS = (
    "enabled",
    "enable_llm_rewrite",
    "rewrite_model",
    "remove_emoji",
    "remove_reasoning",
    "min_length",
    "max_chars",
    "debug",
    "enable_proactive",
    "idle_after_minutes",
    "idle_fluctuation_minutes",
    "proactive_quiet_hours",
    "proactive_prompt",
)

# 各分组包含的键
_HUMANIZE_KEYS = (
    "enabled",
    # v4.3.2（P3）：enable_llm_rewrite / rewrite_model / remove_reasoning /
    # max_chars 对应功能已于 v4.1.0 移除、schema 亦无这些键——迁移不再搬它们，
    # 否则写进配置后宿主下次加载又会当死键剥离（迁移清单与 schema 不同步）。
    "remove_emoji",
    "min_length",
    "debug",
)
_PROACTIVE_KEYS = (
    "enable_proactive",
    "idle_after_minutes",
    "idle_fluctuation_minutes",
    "proactive_quiet_hours",
    "proactive_prompt",
)

# v2.0.0：主动聊天键名差异化（与同生态插件错开命名）。旧键 → 新键，
# 迁移函数只搬旧键值，新键在 schema 有默认值，不会覆盖用户其他设置。
_PROACTIVE_KEY_RENAMES = {
    "idle_after_minutes": "silence_after_minutes",
    "idle_fluctuation_minutes": "silence_fluctuation_minutes",
}


def migrate_flat_to_groups(config: dict) -> bool:
    """把扁平结构的配置迁移为 humanize/proactive 分组。

    就地修改 config；返回是否发生了迁移。已是新结构或无需迁移时返回 False。
    用户设置（旧扁平键的值）会被保留并覆盖进对应分组，绝不丢失。
    """
    # 存在旧扁平键才需要迁移
    old_present = [k for k in _OLD_TOP_KEYS if k in config]
    if not old_present:
        return False

    # 确保分组存在（schema 默认可能已生成，也可能没有）
    humanize = config.setdefault("humanize", {})
    proactive = config.setdefault("proactive", {})

    # 旧扁平值覆盖进分组（保留用户设置）
    for k in _HUMANIZE_KEYS:
        if k in config:
            humanize[k] = config[k]
    for k in _PROACTIVE_KEYS:
        if k in config:
            proactive[k] = config[k]

    # 删除旧扁平键
    for k in _OLD_TOP_KEYS:
        config.pop(k, None)

    return True


def migrate_proactive_key_names(config: dict) -> bool:
    """把主动聊天旧键名迁移为新键名（idle_* → silence_*）。

    顶层与 proactive 分组内的旧键都会被检查：有值且新键不存在时，
    值搬入新键并删除旧键。就地修改 config；返回是否发生了迁移。
    """
    changed = False
    group = config.get("proactive") if isinstance(config, dict) else None
    for source in (config, group if isinstance(group, dict) else None):
        if not isinstance(source, dict):
            continue
        for old, new in _PROACTIVE_KEY_RENAMES.items():
            if old in source and new not in source:
                source[new] = source[old]
                source.pop(old, None)
                changed = True
    return changed


# ---------------------------------------------------------------------------
# v3.8.1 引入、v3.9.0 随版发布的分组重构迁移：语义分区合并（life→time、debounce/send_discipline→typing、
# humaneness→style、commitments→proactive）。旧组键有用户值且新键不存在时搬入，
# 迁移后删除旧组。debug 类键不做数值搬迁，仅按 OR 语义并入目标组调试开关。
# ---------------------------------------------------------------------------

# (源组, 源键) -> (目标组, 目标键)；源值非缺失即搬（目标已有值不覆盖）
_GROUP_MERGE_MOVES = {
    ("humaneness", "rules_enable"): ("style", "rules_enable"),
    ("humaneness", "qc_enable"): ("style", "qc_enable"),
    ("life", "enable_life"): ("time", "enable_life"),
    ("life", "enable_llm_timeline"): ("time", "enable_llm_timeline"),
    ("life", "extract_model"): ("time", "life_extract_model"),
    ("life", "prompt_template"): ("time", "prompt_template"),
    ("life", "schedule"): ("time", "schedule"),
    ("life", "fallback_doing"): ("time", "fallback_doing"),
    ("life", "day_note"): ("time", "day_note"),
    ("life", "mood_enabled"): ("time", "mood_enabled"),
    ("life", "mood_pool"): ("time", "mood_pool"),
    ("debounce", "enable"): ("typing", "debounce_enable"),
    ("debounce", "debounce_time"): ("typing", "debounce_time"),
    ("debounce", "enable_adaptive_debounce"): ("typing", "enable_adaptive_debounce"),
    ("debounce", "adaptive_min_wait"): ("typing", "adaptive_min_wait"),
    ("debounce", "adaptive_max_wait"): ("typing", "adaptive_max_wait"),
    ("debounce", "adaptive_max_total_wait"): ("typing", "adaptive_max_total_wait"),
    ("debounce", "adaptive_short_message_threshold"): ("typing", "adaptive_short_message_threshold"),
    ("debounce", "max_session_wait"): ("typing", "max_session_wait"),
    ("debounce", "command_prefixes"): ("typing", "command_prefixes"),
    ("debounce", "merge_separator"): ("typing", "merge_separator"),
    ("debounce", "enable_recall_filter"): ("typing", "enable_recall_filter"),
    ("debounce", "enable_typing_detection"): ("typing", "enable_typing_detection"),
    ("debounce", "max_typing_wait"): ("typing", "max_typing_wait"),
    ("send_discipline", "enabled"): ("typing", "send_discipline_enabled"),
    ("send_discipline", "debug"): ("typing", "send_discipline_debug"),
    ("commitments", "enable"): ("proactive", "commitments_enable"),
    ("commitments", "track_groups"): ("proactive", "commitments_track_groups"),
    ("commitments", "llm_confirm"): ("proactive", "llm_confirm"),
    ("commitments", "inject_in_chat"): ("proactive", "inject_in_chat"),
    ("commitments", "remind_grace_days"): ("proactive", "remind_grace_days"),
    ("commitments", "extract_model"): ("proactive", "commitments_extract_model"),
    ("commitments", "extract_timeout"): ("proactive", "commitments_extract_timeout"),
    ("commitments", "debug"): ("proactive", "commitments_debug"),
}

# OR 合并：源真值且目标为假值时，目标继承真值（调试开关语义）
_GROUP_MERGE_OR = [
    ("humaneness", "debug", "style", "debug"),
    ("life", "debug", "time", "debug"),
]

# v4.3.2（P3）+ v4.3.13：已经下线功能对应的死键——迁移（含兜底搬运）不得写入；
# 历史残留也在迁移收尾时清掉，否则宿主下次加载仍会把它们当 schema 外键剥离。
_DEAD_KEYS = {
    "humanize": (
        "enable_llm_rewrite",
        "rewrite_model",
        "remove_reasoning",
        "max_chars",
    ),
    "proactive": (
        "commitments_enable",
        "commitments_track_groups",
        "llm_confirm",
        "inject_in_chat",
        "remind_grace_days",
        "commitments_extract_model",
        "commitments_extract_timeout",
        "commitments_debug",
    ),
    "time": (
        "include_wall_clock",
        "include_first_seen",
        "rhythm_delay_hot_min",
        "rhythm_delay_hot_max",
        "rhythm_delay_cold_min",
        "rhythm_delay_cold_max",
    ),
    "emotion": (
        "emotion_decay",
        "emotion_soothe_boost",
        "emotion_heat_drift_enable",
        "emotion_hot_drift",
        "emotion_cold_drift",
        "emotion_intensity_cap",
        "emotion_time_half_life_hours",
        "emotion_reunion_inject",
        "emotion_absent_tier_days",
        "emotion_absent_half_life_hours",
    ),
    "typing": (
        "total_delay_cap",
        "split_enable",
        "split_threshold",
        "split_max_segments",
        "split_min_part",
        "split_gap_min",
        "split_gap_max",
        "split_gap_long_prob",
        "split_gap_long_min",
        "split_gap_long_max",
    ),
}

# 已下线的顶层配置分组（仅清理配置字典，绝不删除磁盘数据文件）
_DEAD_TOP_GROUPS = ("growth",)

# v4.3.13：旧 emotion_mode 档位值迁移为三档强度值
_EMOTION_MODE_MIGRATION = {
    "custom": "balanced",
    "standard": "balanced",
    "simple": "light",
    "full": "expressive",
}


def _strip_dead_keys(config: dict) -> bool:
    """v4.3.2（P3）+ v4.3.13：清理已下线功能的死键与废弃顶层分组；返回是否发生变更。"""
    changed = False
    for group in _DEAD_TOP_GROUPS:
        if group in config:
            config.pop(group, None)
            changed = True
    for group, keys in _DEAD_KEYS.items():
        bucket = config.get(group)
        if not isinstance(bucket, dict):
            continue
        for key in keys:
            if key in bucket:
                bucket.pop(key, None)
                changed = True
    return changed


def migrate_simplified_schema(config: dict) -> bool:
    """v4.3.13：迁移精简后的配置枚举值并清理已下线分组/死键。

    - ``emotion.emotion_mode`` 旧值（``custom``/``standard`` → ``balanced``，
      ``simple`` → ``light``，``full`` → ``expressive``）自动归位，避免 WebUI
      保存配置时触发枚举 400 校验错误；
    - 移除已下线的 ``growth`` 顶层分组及 32 个已删除细分键（只改配置 dict，
      不触碰磁盘历史数据）。
    """
    if not isinstance(config, dict):
        return False
    changed = False
    emo = config.get("emotion")
    if isinstance(emo, dict) and "emotion_mode" in emo:
        raw_mode = emo.get("emotion_mode")
        mapped = _EMOTION_MODE_MIGRATION.get(str(raw_mode or "").strip())
        if mapped and mapped != raw_mode:
            emo["emotion_mode"] = mapped
            changed = True
    changed |= _strip_dead_keys(config)
    return changed

# 迁移完成后应消失的源组
_GROUP_MERGE_SOURCES = ("humaneness", "life", "debounce", "send_discipline", "commitments")

# 源组 -> 目标组（v3.9.5：搬运显式清单之外的剩余键用，防用户数据丢失）
_GROUP_MERGE_TARGETS = {
    "humaneness": "style",
    "life": "time",
    "debounce": "typing",
    "send_discipline": "typing",
    "commitments": "proactive",
}


def migrate_group_merges(config: dict) -> bool:
    """v3.8.1 编写、v3.9.0 发布的分组重构：把被合并组的用户设置搬入新组，删除旧组。

    就地修改 config；返回是否发生了迁移。规则：
    - 搬移仅在「源键存在且目标键不存在」时执行（不覆盖用户新设置）；
    - debug 类开关按 OR 语义并入目标组调试键；
    - 显式清单之外的剩余键按源组→目标组兜底搬运（v3.9.5，防静默丢数据）；
    - 全部搬移完成后删除空/已迁移的源组。
    """
    if not isinstance(config, dict):
        return False
    changed = False

    def _grp(name):
        g = config.get(name)
        return g if isinstance(g, dict) else None

    for (sg, sk), (dg, dk) in _GROUP_MERGE_MOVES.items():
        src, dst = _grp(sg), _grp(dg)
        if src is None or sk not in src:
            continue
        if dst is None:
            dst = config[dg] = {}
        if dk not in dst:
            dst[dk] = src[sk]
            changed = True

    for sg, sk, dg, dk in _GROUP_MERGE_OR:
        src, dst = _grp(sg), _grp(dg)
        if src is None or sk not in src:
            continue
        if dst is None:
            dst = config[dg] = {}
        if not dst.get(dk) and src.get(sk):
            dst[dk] = src[sk]
            changed = True

    # v3.9.5 修复：显式清单之外的剩余键原先随源组一起被删除——用户若在旧组里
    # 留下未被列出的键（手改、未来键、历史残留），迁移即静默丢数据。此处按
    # 源组→目标组兜底搬运，目标组已有同名键时不覆盖（用户新设置优先）。
    # v4.0.1：已按显式规则搬/并过的**源键**不再兜底搬运——改名搬移
    # （如 extract_model→commitments_extract_model）会把旧名键原样抄进
    # 目标组，造成同义键在新旧两个名字下并存，被完整性检查永久留存。
    moved_source_keys = {
        (sg, sk) for (sg, sk) in _GROUP_MERGE_MOVES
    } | {
        (sg, sk) for sg, sk, _dg, _dk in _GROUP_MERGE_OR
    }
    for sg, dg in _GROUP_MERGE_TARGETS.items():
        src = _grp(sg)
        if not src:
            continue
        dst = _grp(dg)
        if dst is None:
            dst = config[dg] = {}
        for sk, sv in list(src.items()):
            if (sg, sk) in moved_source_keys:
                continue
            if sk not in dst:
                dst[sk] = sv
                changed = True

    for sg in _GROUP_MERGE_SOURCES:
        if sg in config:
            config.pop(sg, None)
            changed = True
    # v4.3.2（P3）：迁移收尾清理死键（兜底搬运可能把它们重新写回配置）
    changed |= _strip_dead_keys(config)
    return changed


def merge_legacy_raw(config: dict, raw: dict) -> bool:
    """v4.3.1（F1）：把 import 期捕获的原始配置旧键注回被宿主剥离的 config。

    背景：宿主 star_manager 先导入插件模块、后创建 AstrBotConfig；
    AstrBotConfig.check_config_integrity 会把 schema 外的旧扁平键/旧组
    剥离并立即落盘，插件 __init__ 里的 migrate_* 链拿到的已是剥离后的
    配置（迁移恒为空操作，跳级升级静默重置用户设置）。本函数消费
    import 期捕获的原始配置 raw：

    1. 旧扁平键（_OLD_TOP_KEYS）与旧组（_GROUP_MERGE_SOURCES）注入
       config 缺失处（不覆盖 config 已有值）；
    2. 移除被宿主默认值填充的新键——判据：raw 的对应新组里没有该新键，
       说明用户从未显式保存过它，config 里的现值必为宿主填的 schema
       默认值；移除后既有迁移的「目标键不存在才搬」才能把旧用户值搬入。
       raw 新组里存在的新键是用户新设置，保留（迁移不覆盖）；
    3. 依次调用既有 migrate_flat_to_groups / migrate_proactive_key_names /
       migrate_group_merges 完成迁移。

    就地修改 config；返回是否发生了注入或迁移。纯函数、不依赖 astrbot。
    已迁移配置（raw 无旧键）调用为无操作，返回 False。
    """
    if not isinstance(config, dict) or not isinstance(raw, dict):
        return False

    injected = False
    # 1) 旧扁平键注入缺失处
    for key in _OLD_TOP_KEYS:
        if key in raw and key not in config:
            config[key] = raw[key]
            injected = True
    # 1) 旧组注入缺失处（整组缺失则拷贝；组存在则补缺失键）
    for group in _GROUP_MERGE_SOURCES:
        src = raw.get(group)
        if not isinstance(src, dict):
            continue
        dst = config.get(group)
        if not isinstance(dst, dict):
            config[group] = dict(src)
            injected = True
            continue
        for k, v in src.items():
            if k not in dst:
                dst[k] = v
                injected = True

    # 2) 移除宿主默认值填充的新键（仅当 raw 有对应旧键、且 raw 新组无该新键）
    for (sg, sk), (dg, dk) in _GROUP_MERGE_MOVES.items():
        src = raw.get(sg)
        if not isinstance(src, dict) or sk not in src:
            continue
        raw_dst = raw.get(dg)
        if isinstance(raw_dst, dict) and dk in raw_dst:
            continue  # 用户显式保存过新键：尊重用户新设置
        dst = config.get(dg)
        if isinstance(dst, dict):
            dst.pop(dk, None)
    # idle_* → silence_* 改名同理（旧键可能在顶层扁平或 proactive 组内）
    raw_proactive = raw.get("proactive")
    if not isinstance(raw_proactive, dict):
        raw_proactive = {}
    dst = config.get("proactive")
    if isinstance(dst, dict):
        for old, new in _PROACTIVE_KEY_RENAMES.items():
            has_old = old in raw or old in raw_proactive
            has_new = new in raw or new in raw_proactive
            if has_old and not has_new:
                dst.pop(new, None)

    # 3) 既有迁移链（顺序与 main.__init__ 一致）
    changed = migrate_flat_to_groups(config)
    changed |= migrate_proactive_key_names(config)
    changed |= migrate_group_merges(config)
    changed |= migrate_simplified_schema(config)
    return bool(injected or changed)
