# -*- coding: utf-8 -*-
"""提示词注入管线（v4.8.0 声明式注册表；v4.3.8 R8-A 补顺序真源/校验/预算）。

设计约定：
- 每个 injector 只声明「顺序 + 记录键 + 落点 + 依赖」，具体取文本由 main 的
  ``_produce_*`` 方法负责，纯数据模块不依赖 astrbot；
- **运行时顺序 = ``priority`` 升序**（``INJECTORS = order_injectors(_DECLARED)``）。
  v4.3.8 之前 ``priority`` 只被测试当顺序代理读、运行时按元组字面顺序执行：
  两者一旦漂移，测试仍绿而线上顺序已变（R8-A F1 实测）。现在 priority 是
  唯一真源，元组里怎么写都不影响执行顺序；
- ``depends_on`` 表示前序注入器没有产出时跳过（例如风格未启用时跳过检索示例）；
- ``placement`` 决定文本落在 system_prompt 还是请求尾部（extra_user_content_parts）；
- ``MAX_CHARS_BY_NAME`` + ``clamp_inject_text`` 是**每项字符预算**的单一事实源：
  v4.3.8 实测 live 全开一轮注入约 3.7k 字符，其中风格段 2027 字（55%）且
  档案内容长度没有任何上限（style_core.inject 只对 corrections/examples 限条数）。
  预算表默认只挡「病态膨胀」，接入点见 main.py 补丁建议（R8-A 报告 P1-3）。

控制台只读展示「本轮各注入器是否生效、各占多少字符」靠 ``injector_specs()``。
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from typing import Any, Iterable, Mapping

# 合法落点（与 main._apply_injection 的分支一一对应）
PLACEMENT_SYSTEM = "system"
PLACEMENT_TAIL = "extra_tail"
PLACEMENT_TAIL_OR_SYSTEM = "extra_tail_or_system"
PLACEMENTS: tuple[str, ...] = (
    PLACEMENT_SYSTEM,
    PLACEMENT_TAIL,
    PLACEMENT_TAIL_OR_SYSTEM,
)


@dataclass(frozen=True)
class InjectorSpec:
    """一个提示词注入器的声明。"""

    name: str
    label: str
    priority: int
    record_key: str
    handler: str
    placement: str  # system | extra_tail | extra_tail_or_system
    depends_on: tuple[str, ...] = ()

    def as_dict(self) -> dict:
        return {
            "name": self.name,
            "label": self.label,
            "priority": self.priority,
            "placement": self.placement,
            "depends_on": list(self.depends_on),
        }


# 声明表：**顺序随意**，执行顺序由 priority 决定（order_injectors 排序）。
# 语义顺序：时间 → 发送纪律 → 情绪 → 规则 → 语言趋同 → 风格 → 检索示例。
#
# v4.3.7（R7-A/R7-F）：落点按「内容稳定性」分层，而不是按业务域。
# 原则（AstrBot 官方 on_llm_request 文档明确警告过）：
#   每轮都会变的内容写进 system_prompt 会让服务端 prompt cache 前缀每轮失效，
#   官方量化口径是「约 7–20 倍价格」，同时抬高首 token 延迟。
# 因此：
#   system       —— 跨轮稳定：发送纪律、说话风格（按会话稳定）
#   extra_tail   —— 每轮变化：情绪温度、语言趋同观察、检索示例、时间
#   extra_tail_or_system —— 规则（优先贴尾，旧框架回退 system）
_DECLARED: tuple[InjectorSpec, ...] = (
    InjectorSpec(
        name="time",
        label="时间上下文",
        priority=10,
        record_key="time",
        handler="_produce_time_text",
        placement="extra_tail",
    ),
    InjectorSpec(
        name="discipline",
        label="发送纪律",
        priority=20,
        record_key="discipline",
        handler="_produce_discipline_text",
        placement="system",
    ),
    InjectorSpec(
        name="emotion",
        label="情绪惯性",
        priority=30,
        record_key="emotion",
        handler="_produce_emotion_text",
        # v4.3.7：情绪强度逐轮变化 → 移到尾部，避免污染 system 前缀缓存。
        placement="extra_tail",
    ),
    InjectorSpec(
        name="rules",
        label="真人感规则",
        priority=40,
        record_key="rules",
        handler="_produce_rules_text",
        placement="extra_tail_or_system",
    ),
    InjectorSpec(
        name="lang",
        label="语言趋同",
        priority=50,
        record_key="lang",
        handler="_produce_lang_text",
        # v4.3.7：趋同目标随对方消息变化 → 移到尾部。
        placement="extra_tail",
    ),
    InjectorSpec(
        name="style",
        label="说话风格",
        priority=60,
        record_key="style",
        handler="_produce_style_text",
        # 风格档案 + 指纹按语料文件 mtime 缓存，跨轮稳定 → 保留 system。
        placement="system",
    ),
    InjectorSpec(
        name="examples",
        label="检索示例",
        priority=70,
        record_key="examples",
        handler="_produce_examples_text",
        # v4.3.7：检索结果每轮不同 → 移到尾部。
        placement="extra_tail",
        depends_on=("style",),
    ),
)


def order_injectors(specs: Iterable[InjectorSpec]) -> tuple[InjectorSpec, ...]:
    """按 priority 升序确定**运行时执行顺序**（同优先级按 name 稳定兜底）。

    v4.3.8（R8-A F1）：此前执行顺序取元组字面顺序、priority 只在测试里当
    顺序代理；改一个 priority 不影响行为，删一行顺序就整体错位而测试全绿。
    现在顺序由 priority 派生，声明表怎么写都不改变语义。
    """
    return tuple(sorted(specs, key=lambda spec: (spec.priority, spec.name)))


# 运行时唯一的执行顺序（main.on_llm_request 直接迭代本元组）
INJECTORS: tuple[InjectorSpec, ...] = order_injectors(_DECLARED)
INJECTOR_NAMES: tuple[str, ...] = tuple(spec.name for spec in INJECTORS)
INJECTOR_BY_NAME: dict[str, InjectorSpec] = {spec.name: spec for spec in INJECTORS}


# ---------------------------------------------------------------------------
# 每项字符预算（v4.3.8 R8-A F3：此前各注入器只靠自身内部上限，跨项没有总预算，
# 其中 style 段的内容长度完全不受限——档案里 catchphrases/sentence_patterns/
# examples 的条数与单条长度都没有夹逼）。数值按 live 实测留出 ~20% 余量，
# 默认不触发；只有病态膨胀才截断，绝不改变正常轮的注入内容。
# ---------------------------------------------------------------------------
MAX_CHARS_BY_NAME: dict[str, int] = {
    "time": 900,            # 实测 269
    "discipline": 420,      # 固定文案 360
    "emotion": 240,         # 实测 33
    "rules": 1500,          # INJECT_MAX_RULES=20 × INJECT_MAX_CONTENT=60
    "lang": 400,            # 实测 111（lang_mirror_topk 夹到 ≤5 后）
    "style": 2400,          # 实测 2027（live「我的风格」）
    "examples": 1400,       # top_k ≤5 × 单条 120 字 × 成对两行 + 页眉
}

TRUNCATE_MARK = "…"

# 每轮跨项总字符预算（live 全开实测 ~3.5k–3.7k 字；4500 字给正常轮留 ~20%
# 余量，绝不误伤常规配置，但兜底拦住大档案 + 多规则 + 长示例叠加膨胀）。
TOTAL_INJECT_BUDGET = 4500

# 低优先级项压缩后剩余空间不足此阈值时直接跳过，避免给模型塞半截废话。
MIN_TRIM_KEEP_CHARS = 60

# 跨项总预算超限时的裁剪顺序（从低优先级到高优先级依次让出空间）：
# 优先保发送纪律/当前情绪/核心风格，先裁检索示例与语言趋同观察。
TRIM_ORDER: tuple[str, ...] = (
    "examples",
    "lang",
    "rules",
    "time",
    "style",
    "emotion",
    "discipline",
)

# 闭合围栏行（如「【/人类对话风格】」「【/参考示例】」），截断时尽量保留，
# 避免破掉数据围栏。
_CLOSING_FENCE_RE = re.compile(r"^【/[^】\n]{1,32}】$")


def _split_closing_fence(text: str) -> tuple[str, str]:
    """若文本末非空行是闭合围栏标签，返回 (正文, 闭合行)；否则 (原文本, "")。"""
    stripped = text.rstrip("\n")
    if not stripped:
        return text, ""
    body, sep, last = stripped.rpartition("\n")
    if sep and _CLOSING_FENCE_RE.match(last.strip()):
        return body, last.strip()
    return text, ""


def _resolve_budget(
    spec_or_name: Any, budgets: dict[str, int] | None = None
) -> int:
    name = getattr(spec_or_name, "name", None) or str(spec_or_name or "")
    table = MAX_CHARS_BY_NAME if budgets is None else budgets
    try:
        return int(table.get(name, 0) or 0)
    except (TypeError, ValueError):
        return 0


def clamp_inject_text(
    spec_or_name: Any,
    text: str,
    *,
    budgets: dict[str, int] | None = None,
) -> str:
    """按注入器预算截断文本；预算未配置/为 0/未超限时原样返回。

    截断优先落在行边界（不把一行切成两半），末尾补 ``…`` 表示被截；
    若原文末行是 ``【/...】`` 闭合围栏标签且预算足够，则保留闭合行避免围栏残缺。
    """
    if not text:
        return text
    budget = _resolve_budget(spec_or_name, budgets)
    if budget <= 0 or len(text) <= budget:
        return text
    body, closing = _split_closing_fence(text)
    if closing and budget > len(closing) + len(TRUNCATE_MARK) + 4:
        suffix = f"{TRUNCATE_MARK}\n{closing}"
        avail = budget - len(suffix)
        cut = body[: max(0, avail)]
        head, sep, _tail = cut.rpartition("\n")
        if sep and head.strip():
            cut = head
        return cut.rstrip() + suffix
    cut = text[: max(0, budget - len(TRUNCATE_MARK))]
    head, sep, _tail = cut.rpartition("\n")
    if sep and head.strip():
        cut = head
    return cut.rstrip() + TRUNCATE_MARK


def apply_turn_budget(
    produced: Mapping[str, str],
    *,
    per_item_budgets: dict[str, int] | None = None,
    total_budget: int = TOTAL_INJECT_BUDGET,
    specs: Iterable[InjectorSpec] | None = None,
    trim_order: Iterable[str] = TRIM_ORDER,
    min_keep_chars: int = MIN_TRIM_KEEP_CHARS,
) -> list[dict[str, Any]]:
    """对单轮所有注入产出执行「单项预算 + 跨项总预算」两阶段约束（纯函数）。

    返回按执行顺序排列的列表，每项为：
    ``{name, label, placement, record_key, text, raw_chars, chars, budget, truncated, dropped}``。
    仅包含 ``produced`` 中非空字符串的项；正常轮未超限时零改动透传。
    """
    source = INJECTORS if specs is None else order_injectors(specs)
    items: list[dict[str, Any]] = []
    by_name: dict[str, dict[str, Any]] = {}

    for spec in source:
        raw = produced.get(spec.name, "")
        if not raw:
            continue
        item_budget = _resolve_budget(spec, per_item_budgets)
        clamped = clamp_inject_text(spec, raw, budgets=per_item_budgets)
        entry = {
            "name": spec.name,
            "label": spec.label,
            "placement": spec.placement,
            "record_key": spec.record_key,
            "text": clamped,
            "raw_chars": len(raw),
            "chars": len(clamped),
            "budget": item_budget,
            "truncated": len(clamped) < len(raw),
            "dropped": False,
        }
        items.append(entry)
        by_name[spec.name] = entry

    try:
        cap = int(total_budget or 0)
    except (TypeError, ValueError):
        cap = 0
    if cap <= 0:
        return items

    total = sum(entry["chars"] for entry in items)
    if total <= cap:
        return items

    excess = total - cap
    order = list(trim_order) + [e["name"] for e in items if e["name"] not in trim_order]
    for name in order:
        if excess <= 0:
            break
        entry = by_name.get(name)
        if not entry or not entry["text"]:
            continue
        cur_len = entry["chars"]
        target = cur_len - excess
        if target < min_keep_chars:
            entry["text"] = ""
            entry["chars"] = 0
            entry["truncated"] = True
            entry["dropped"] = True
            excess -= cur_len
        else:
            trimmed = clamp_inject_text(
                name, entry["text"], budgets={name: target}
            )
            saved = cur_len - len(trimmed)
            entry["text"] = trimmed
            entry["chars"] = len(trimmed)
            if saved > 0:
                entry["truncated"] = True
            excess -= saved

    return items


def placement_groups(
    specs: Iterable[InjectorSpec] | None = None,
) -> dict[str, tuple[str, ...]]:
    """按落点分组的执行顺序清单（控制台/测试核对「system N / tail M / 择机 K」）。

    三个键恒存在（对应落点可能为空），值按运行时执行顺序排列。
    """
    source = INJECTORS if specs is None else order_injectors(specs)
    groups: dict[str, list[str]] = {placement: [] for placement in PLACEMENTS}
    for spec in source:
        groups.setdefault(spec.placement, []).append(spec.name)
    return {key: tuple(value) for key, value in groups.items()}


def validate_injectors(
    specs: Iterable[InjectorSpec] | None = None,
    *,
    metric_keys: Iterable[str] | None = None,
) -> list[str]:
    """校验声明表的结构不变量；返回问题码列表（空列表 = 通过）。

    纯函数、无副作用：供测试与启动自检调用。检查项：
    - 名字唯一、priority 唯一（否则顺序不可判定）；
    - 传入表必须已按 priority 升序（等价于 ``order_injectors(specs) == tuple(specs)``）；
    - placement 合法；handler 以 ``_produce_`` 开头；
    - record_key 非空；给定 ``metric_keys`` 时必须是已知指标键；
    - depends_on 指向存在的注入器，且被依赖项必须**先于**依赖项执行
      （否则依赖永远不满足，静默失效）。
    """
    source = tuple(INJECTORS if specs is None else specs)
    problems: list[str] = []
    ordered = order_injectors(source)
    if ordered != source:
        problems.append("order_not_sorted_by_priority")

    seen_names: set[str] = set()
    seen_priorities: set[int] = set()
    known_metric_keys = (
        None if metric_keys is None else {str(key) for key in metric_keys}
    )
    position = {spec.name: index for index, spec in enumerate(source)}
    for spec in source:
        name = spec.name
        if not name:
            problems.append("empty_name")
            continue
        if name in seen_names:
            problems.append(f"duplicate_name:{name}")
        seen_names.add(name)
        try:
            priority = int(spec.priority)
        except (TypeError, ValueError):
            problems.append(f"invalid_priority:{name}")
            priority = None
        if priority is not None:
            if priority in seen_priorities:
                problems.append(f"duplicate_priority:{name}:{priority}")
            seen_priorities.add(priority)
        if spec.placement not in PLACEMENTS:
            problems.append(f"unknown_placement:{name}:{spec.placement}")
        if not str(spec.handler or "").startswith("_produce_"):
            problems.append(f"handler_not_produce:{name}:{spec.handler}")
        if not spec.record_key:
            problems.append(f"missing_record_key:{name}")
        elif known_metric_keys is not None and spec.record_key not in known_metric_keys:
            problems.append(f"metric_key_unknown:{name}:{spec.record_key}")
        for dep in spec.depends_on:
            if dep not in position:
                problems.append(f"depends_on_unknown:{name}:{dep}")
            elif position[dep] >= position[name]:
                problems.append(f"depends_on_forward:{name}:{dep}")
    return problems


def injector_specs() -> list[dict]:
    """只读展示用清单（控制台/测试共用）。"""
    return [spec.as_dict() for spec in INJECTORS]


__all__ = [
    "INJECTOR_BY_NAME",
    "INJECTOR_NAMES",
    "INJECTORS",
    "InjectorSpec",
    "MAX_CHARS_BY_NAME",
    "MIN_TRIM_KEEP_CHARS",
    "PLACEMENTS",
    "PLACEMENT_SYSTEM",
    "PLACEMENT_TAIL",
    "PLACEMENT_TAIL_OR_SYSTEM",
    "TOTAL_INJECT_BUDGET",
    "TRIM_ORDER",
    "TRUNCATE_MARK",
    "apply_turn_budget",
    "clamp_inject_text",
    "injector_specs",
    "order_injectors",
    "placement_groups",
    "validate_injectors",
]
