# -*- coding: utf-8 -*-
"""配置档位（v4.1.1 P1：把同质的多组细分开关收敛成「档位」，纯函数、零 astrbot 依赖）。

设计约定：
- ``custom`` 是默认档：不做任何覆盖，完全按各细分开关的现有语义工作（向后兼容）；
- 其余档位只在**读取配置时**覆盖少量键，不修改用户已保存的配置值；
- 档位表是唯一事实源，main 通过 ``preset_value`` 查询，避免在编排层散落 if 分支。
"""

from __future__ import annotations

from typing import Any, Mapping

# 时间感知：minimal=仅保留沉默时长（关闭虚拟日程/节奏/历法，适合搭配独立记忆插件）；
# simple=只保留 gap + 生活状态；standard=加节奏/连续性/历法；full=再加双向最后发言。
TIME_MODES: dict[str, dict[str, Any]] = {
    "custom": {},
    "minimal": {
        "rhythm_enable": False,
        "continuity_inject": False,
        "include_calendar": False,
        "include_last_chat": False,
        "enable_life": False,
    },
    "simple": {
        "rhythm_enable": False,
        "continuity_inject": False,
        "include_calendar": False,
        "include_last_chat": False,
    },
    "standard": {
        "include_last_chat": False,
    },
    "full": {
        "include_last_chat": True,
    },
}

# 情绪档位：light=轻柔 / balanced=均衡 / expressive=明显，仅控制情绪强度与半衰期，
# 不劫持用户显式配置的 emotion_cold_war（冷落弧线由独立开关或顶层人格预设控制）。
# 兼容保留旧档位名 simple/standard/full 的历史覆盖表。
EMOTION_MODES: dict[str, dict[str, Any]] = {
    "custom": {},
    "light": {},
    "balanced": {},
    "expressive": {},
    "simple": {
        "emotion_cold_war": False,
    },
    "standard": {
        "emotion_cold_war": False,
    },
    "full": {
        "emotion_cold_war": True,
    },
}

# 主动聊天：reserved=克制（无追问/无未回小情绪）；standard=默认；
# clingy=黏人（追问+未回小情绪）。
# v4.3.1（A2）核对：standard 保持空表（不覆盖）。schema proactive_preset
# hint 语义为「standard=默认」——即回落细分开关（两键默认 false，用户可
# 自行开启）；reserved 是强制关闭、clingy 是强制开启。hint 未承诺 standard
# 含轻追问，故不补 True；standard 与 reserved 仅在细分开关全默认时行为等价，
# 语义上并不相同（standard 尊重用户细分设置）。
PROACTIVE_PRESETS: dict[str, dict[str, Any]] = {
    "custom": {},
    "reserved": {
        "proactive_followup_enable": False,
        "proactive_pout_on_unanswered": False,
    },
    "standard": {},
    "clingy": {
        "proactive_followup_enable": True,
        "proactive_pout_on_unanswered": True,
    },
}

# 发送节奏预设（v4.3.14）：把打字延迟 + 自适应防抖的 7 个常用时间阈值收敛成 1 个旋钮；
# custom（默认）不做任何覆盖，完全尊重已保存细分参数。
TYPING_PRESETS: dict[str, dict[str, Any]] = {
    "custom": {},
    "snappy": {
        "delay_min": 0.5,
        "delay_max": 4.0,
        "debounce_time": 1.5,
        "enable_adaptive_debounce": True,
        "adaptive_min_wait": 0.8,
        "adaptive_max_wait": 3.5,
        "adaptive_max_total_wait": 8.0,
    },
    "natural": {
        "delay_min": 1.5,
        "delay_max": 10.0,
        "debounce_time": 2.0,
        "enable_adaptive_debounce": True,
        "adaptive_min_wait": 1.0,
        "adaptive_max_wait": 6.0,
        "adaptive_max_total_wait": 12.0,
    },
    "unhurried": {
        "delay_min": 2.5,
        "delay_max": 15.0,
        "debounce_time": 3.5,
        "enable_adaptive_debounce": True,
        "adaptive_min_wait": 2.0,
        "adaptive_max_wait": 9.0,
        "adaptive_max_total_wait": 20.0,
    },
}


def preset_value(groups: Mapping[str, Mapping[str, Any]] | None, mode: Any, key: str) -> Any:
    """查询某档位对某个键的覆盖值；无覆盖返回 None（调用方回落细分开关）。"""
    if not isinstance(groups, Mapping):
        return None
    table = groups.get(str(mode or "custom")) or {}
    if not isinstance(table, Mapping):
        return None
    return table.get(key)


# ---------------------------------------------------------------------------
# v4.8.0：跨域「人格」预设
#
# 人格不新增覆盖键，而是**组合**上面三张域档位表：选「克制」= time.simple +
# emotion.simple + proactive.reserved。这样用户只需要一个旋钮，底层仍是同一份
# 档位事实源；custom 表示完全按细分开关，行为与 v4.7.0 一致。
# ---------------------------------------------------------------------------

PROFILES: dict[str, dict[str, str]] = {
    "custom": {},
    "reserved": {"time": "simple", "emotion": "light", "proactive": "reserved"},
    "natural": {"time": "standard", "emotion": "balanced", "proactive": "standard"},
    "clingy": {"time": "full", "emotion": "expressive", "proactive": "clingy"},
    # 工作：安静优先（关闭主动），其余按克制档
    "work": {"time": "simple", "emotion": "light", "proactive": "reserved"},
}

PROFILE_LABELS: dict[str, str] = {
    "custom": "自定义",
    "reserved": "克制",
    "natural": "自然",
    "clingy": "黏人",
    "work": "工作",
}

# 人格的额外硬覆盖（不属于域强度档位表的键）
PROFILE_EXTRA: dict[str, dict[str, dict[str, Any]]] = {
    "reserved": {"emotion": {"emotion_cold_war": False}},
    "natural": {"emotion": {"emotion_cold_war": False}},
    "clingy": {"emotion": {"emotion_cold_war": True}},
    "work": {
        "emotion": {"emotion_cold_war": False},
        "proactive": {"enable_proactive": False},
    },
}

_DOMAIN_TABLES: dict[str, Mapping[str, Mapping[str, Any]]] = {
    "time": TIME_MODES,
    "emotion": EMOTION_MODES,
    "proactive": PROACTIVE_PRESETS,
    "typing": TYPING_PRESETS,
}


def profile_mode(profile: Any, domain: str) -> str | None:
    """人格在某个域上等价于哪个档位；custom/未知人格返回 None。"""
    table = PROFILES.get(str(profile or "custom")) or {}
    return table.get(domain)


def profile_value(profile: Any, domain: str, key: str) -> Any:
    """人格对某域某键的覆盖值；无覆盖返回 None（回落该域档位/细分开关）。"""
    name = str(profile or "custom")
    if name == "custom":
        return None
    extra = (PROFILE_EXTRA.get(name) or {}).get(domain) or {}
    if key in extra:
        return extra[key]
    mode = profile_mode(name, domain)
    if not mode:
        return None
    return preset_value(_DOMAIN_TABLES.get(domain), mode, key)


def profile_label(profile: Any) -> str:
    """人格显示名；未知值原样返回。"""
    name = str(profile or "custom")
    return PROFILE_LABELS.get(name, name)


# ---------------------------------------------------------------------------
# v4.9.0（R8-C O3）：可解释的覆盖链
#
# 档位覆盖是「静默」的：用户把某个细分开关打开，实际读到的却是档位的值，
# 面板上没有任何地方能看到「这个键被谁覆盖了、当前生效值是多少」。两个纯
# 函数把 main 侧 getter 的三级链（人格 > 域档位 > 细分配置 > 默认）抽出来
# 变成可查询事实，供控制台 / 诊断命令 / 测试调用，不改变任何运行语义。
# ---------------------------------------------------------------------------

# 覆盖链的各层，按优先级从高到低（前一层命中即停止）
OVERRIDE_SOURCES = ("profile_extra", "profile", "preset", "config", "default")

_LAYER_DETAIL = {
    "profile_extra": "人格对该域的额外硬覆盖（PROFILE_EXTRA）",
    "profile": "人格映射到的域档位覆盖",
    "preset": "域档位（awareness_mode / emotion_mode / proactive_preset）覆盖",
    "config": "用户保存的细分配置（未被任何档位覆盖）",
    "default": "调用点默认值（配置里没有该键）",
}


def explain_override(
    domain: str,
    key: str,
    *,
    profile: Any = "custom",
    mode: Any = "custom",
    raw: Any = None,
    default: Any = None,
) -> dict:
    """解释某个配置键的最终生效值与来源（v4.9.0，R8-C O3，纯函数）。

    与 main 的三个 getter 逐字同序（见 `main._p` / `main._time_flag` /
    `main._emo_flag`）：**人格额外硬覆盖 → 人格映射的域档位 → 显式域档位 →
    细分配置 → 调用点默认值**，前一层命中断言即返回。调用方把已读到的细分
    配置值传进 `raw`、把调用点默认值传进 `default`，无需任何 astrbot 依赖。

    :param domain: ``"time"`` / ``"emotion"`` / ``"proactive"``
    :param key: 配置键（如 ``"include_calendar"``）
    :param profile: ``persona.preset`` 的值
    :param mode: 该域的档位值（``awareness_mode`` / ``emotion_mode`` /
        ``proactive_preset``）；无关域传 ``"custom"`` 即可
    :param raw: 该键在细分配置里的原始值（未配置传 None）
    :param default: 调用点默认值
    :returns: 见下例——

    >>> explain_override("time", "include_calendar", profile="reserved",
    ...                  raw=True, default=True)["source"]
    'profile'
    >>> explain_override("time", "include_calendar", profile="custom",
    ...                  raw=True, default=False)["source"]
    'config'

    返回结构：``{domain, key, value, source, overridden, profile,
    profile_mode, mode, detail, chain}``；``chain`` 是逐层留痕
    （``[{layer, value, applied, detail}, ...]``，按优先级降序），便于控制台
    直接把「为什么不生效」摊开给用户看。
    """
    dom = str(domain or "").strip()
    if dom not in _DOMAIN_TABLES:
        raise ValueError(
            f"未知域 {domain!r}（可选：{' / '.join(_DOMAIN_TABLES)}）"
        )
    k = str(key or "").strip()
    if not k:
        raise ValueError("key 不能为空")
    name = str(profile or "custom").strip() or "custom"
    domain_mode = profile_mode(name, dom)
    effective_mode = str(mode or "custom").strip() or "custom"

    chain: list[dict] = []

    def _layer(layer: str, value: Any, applied: bool, detail: str = "") -> None:
        chain.append(
            {
                "layer": layer,
                "value": value,
                "applied": bool(applied),
                "detail": detail or _LAYER_DETAIL[layer],
            }
        )

    # 1) 人格额外硬覆盖（例如 work 档强制 enable_proactive=False）
    extra = (PROFILE_EXTRA.get(name) or {}).get(dom) or {}
    if k in extra:
        _layer("profile_extra", extra[k], True, f"人格 {name} 对 {dom} 域的额外硬覆盖")
        return _explained(dom, k, extra[k], "profile_extra", name, domain_mode,
                          effective_mode, chain)
    _layer("profile_extra", None, False)

    # 2) 人格 → 域档位
    if domain_mode:
        hit = preset_value(_DOMAIN_TABLES[dom], domain_mode, k)
        if hit is not None:
            _layer("profile", hit, True,
                   f"人格 {name} → {dom} 域 {domain_mode} 档覆盖")
            return _explained(dom, k, hit, "profile", name, domain_mode,
                              effective_mode, chain)
        _layer("profile", None, False,
               f"人格 {name} → {dom} 域 {domain_mode} 档未覆盖此键")
    else:
        _layer("profile", None, False, f"人格 {name} 未映射 {dom} 域")

    # 3) 显式域档位
    hit = preset_value(_DOMAIN_TABLES[dom], effective_mode, k)
    if hit is not None:
        _layer("preset", hit, True, f"{dom} 域档位 {effective_mode} 覆盖")
        return _explained(dom, k, hit, "preset", name, domain_mode,
                          effective_mode, chain)
    _layer("preset", None, False, f"{dom} 域档位 {effective_mode} 未覆盖此键")

    # 4) 细分配置
    if raw is not None:
        _layer("config", raw, True)
        return _explained(dom, k, raw, "config", name, domain_mode,
                          effective_mode, chain)
    _layer("config", None, False, "细分配置里没有该键")

    # 5) 调用点默认值
    _layer("default", default, True)
    return _explained(dom, k, default, "default", name, domain_mode,
                      effective_mode, chain)


def _explained(domain, key, value, source, profile, profile_mode_used,
               mode, chain) -> dict:
    """组装 explain_override 的返回体（内部辅助，保持单一结构）。"""
    return {
        "domain": domain,
        "key": key,
        "value": value,
        "source": source,
        "overridden": source in ("profile_extra", "profile", "preset"),
        "profile": profile,
        "profile_mode": profile_mode_used,
        "mode": mode,
        "detail": _LAYER_DETAIL[source],
        "chain": list(chain),
    }


def covered_keys(profile: Any) -> dict[str, dict[str, Any]]:
    """某人格实际覆盖的键（v4.9.0，R8-C O3；domain → {key: value}）。

    只列**真正被覆盖**的键（值非 None），并把 `PROFILE_EXTRA` 的硬覆盖算在
    内——这就是「用户改了这个开关也白改」的完整清单。``custom``/未知人格
    返回空 dict。控制台可据此渲染「当前人格实际管到哪些键」。
    """
    name = str(profile or "custom")
    out: dict[str, dict[str, Any]] = {}
    if name == "custom":
        return out
    for dom, table in _DOMAIN_TABLES.items():
        mode = profile_mode(name, dom)
        if not mode:
            continue
        keys = {k for overrides in table.values() for k in overrides}
        hits = {
            k: preset_value(table, mode, k)
            for k in sorted(keys)
            if preset_value(table, mode, k) is not None
        }
        if hits:
            out[dom] = hits
    for dom, extra in (PROFILE_EXTRA.get(name) or {}).items():
        if extra:
            out.setdefault(dom, {}).update(dict(extra))
    return out


__all__ = [
    "EMOTION_MODES",
    "OVERRIDE_SOURCES",
    "PROFILE_EXTRA",
    "PROFILE_LABELS",
    "PROFILES",
    "PROACTIVE_PRESETS",
    "TIME_MODES",
    "TYPING_PRESETS",
    "covered_keys",
    "explain_override",
    "preset_value",
    "profile_label",
    "profile_mode",
    "profile_value",
]
