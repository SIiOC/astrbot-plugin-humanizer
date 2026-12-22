# -*- coding: utf-8 -*-
"""风格指纹：把「像真人」从形容词变成可注入的数字。

从用户语料池的 user 消息统计：长度分布、问句/感叹/句号/省略号/波浪号比例、
每条逗号数、语气词比例、最常用语气词。输出两部分：

1. ``compute_fingerprint``：结构化 dict（可落盘/可测试）；
2. ``fingerprint_prompt``：压缩成 4–6 行注入 system_prompt 的中文提示。

设计约束：
- 纯函数、零 astrbot 依赖、零网络、零 LLM；
- 样本不足（<20 条）时返回空提示，避免用几条消息带偏模型；
- 只描述「输出形式」（句长/标点/语气词），不描述内容，不存储原句。
"""

from __future__ import annotations

import re
from collections import Counter
from typing import Any, Iterable

# 样本少于该值不生成提示（几条消息的统计没有代表性）。
MIN_SAMPLE = 20

# 只取最常用的几个语气词，避免把生僻字也塞进 prompt。
# v4.3.7（R7-D）：补「吧」。真实语料里「吧」作为句尾语气词出现 70 次（6.3%），
# 旧表缺它会漏计 8.1% 的消息（实测「吧」是唯一体现语气词的消息有 89 条）。
# 注意本表用于「是否带语气词」的布尔统计，顺序不影响结果。
_PARTICLES = (
    "呢", "啦", "嘛", "哦", "呗", "呀", "啊", "嗯", "唔", "诶", "嗷", "哈", "吧",
)

# v4.3.7（R7-D）：句尾语气词的候选集（统计 top_particles 用，顺序无关）。
# 与 _PARTICLES 分开是因为两者用途不同：_PARTICLES 判「有没有」，本表判「句尾是谁」。
_TAIL_PARTICLES = _PARTICLES

# 包裹符：真实语料绝大多数是「角色台词」形式，被 []/「」/（）等包着。
# v4.3.7（R7-D）：位置判定前必须剥掉，否则 `[……xxx` 的省略号起点恒为 1，
# 会被一律判成「句中」——这正是 v4.3.5/v4.3.6 两轮修复建立在假数据上的原因。
_WRAP_PAIRS = (("[", "]"), ("［", "］"), ("「", "」"), ("『", "』"), ("(", ")"), ("（", "）"))


def _unwrap(text: str) -> str:
    """剥掉最外层的包裹符（只剥一层，不递归）。

    `[欢迎光临———]` -> `欢迎光临———`；未包裹的原样返回（去首尾空白）。
    """
    s = (text or "").strip()
    for left, right in _WRAP_PAIRS:
        if len(s) >= 2 and s.startswith(left) and s.endswith(right):
            return s[1:-1].strip()
    return s


def _ellipsis_position(text: str) -> str:
    """省略号在句首 / 句中 / 句尾 / 无（v4.3.7：先剥包裹符再判位置）。

    支持「……」与「...」两种写法；同时出现时取更靠前的那个。
    空文本或没有省略号返回 "none"。
    """
    s = _unwrap(text)
    positions = []
    for token in ("……", "..."):
        idx = s.find(token)
        if idx >= 0:
            positions.append((idx, token))
    if not positions:
        return "none"
    idx, token = min(positions, key=lambda kv: kv[0])
    if idx == 0:
        return "head"
    if not s[idx + len(token):].strip():
        return "tail"
    return "mid"


def _tail_char(text: str) -> str:
    """取剥壳去标点后的最后一个字符（用于句尾语气词统计）。

    剥掉句末标点与空白；空串返回 ""。
    """
    s = _unwrap(text).rstrip("。！？!?…~～—- \t\u3000")
    return s[-1] if s else ""


_EMOJI_RE = re.compile(
    "[\U0001F300-\U0001F5FF\U0001F600-\U0001F64F\U0001F680-\U0001F6FF"
    "\U0001F900-\U0001F9FF\U0001FA70-\U0001FAFF\U00002600-\U000027BF]"
)


def _to_texts(rows: Iterable[Any]) -> list[str]:
    """把各种行格式归一成文本列表（只取用户侧）。"""
    users: list[str] = []
    others: list[str] = []
    for row in rows or []:
        if isinstance(row, str):
            text = row
        elif isinstance(row, dict):
            role = str(row.get("role", "") or "").strip().lower()
            text = row.get("content") or row.get("text") or ""
            if role and role not in ("user", "human"):
                if isinstance(text, str) and text.strip():
                    others.append(text)
                continue
        else:
            continue
        if isinstance(text, str) and text.strip():
            users.append(text)
    # 没有 role 标记的语料（纯 content 行）全部当用户文本。
    return users or others


def collect_user_texts(rows: Iterable[Any]) -> list[str]:
    """从语料行中收集用户侧文本（公开函数，便于测试/工具复用）。"""
    return _to_texts(rows)


def _ratio(values: list[bool]) -> float:
    if not values:
        return 0.0
    return sum(1 for v in values if v) / len(values)


def compute_fingerprint(texts: Iterable[str], *, sample_limit: int = 5000) -> dict:
    """统计用户消息的「输出形式」指纹。

    返回字段均为 JSON 可序列化；样本为空时返回 ``{"sample_size": 0}``。
    """
    cleaned = [t.strip() for t in texts if isinstance(t, str) and t.strip()]
    if sample_limit > 0:
        cleaned = cleaned[-sample_limit:]
    n = len(cleaned)
    if n == 0:
        return {"version": 1, "sample_size": 0}

    lengths = sorted(len(t) for t in cleaned)

    def percentile(p: float) -> int:
        idx = min(len(lengths) - 1, max(0, int(round((len(lengths) - 1) * p))))
        return lengths[idx]

    particle_hits = Counter()
    for text in cleaned:
        for ch in _PARTICLES:
            if ch in text:
                particle_hits[ch] += 1

    # v4.3.7（R7-D）：top_particles 改「句尾」口径。
    # 旧实现统计**任意位置**出现次数，与提示词里「最常用：…」的语义不符——
    # 模型该学的是「句尾挂哪个语气词」，不是「正文里哪个字出现得多」。
    # 实测差异是实质性的：任意位置 TOP3 = 啊/呢/哦，句尾 TOP3 = 呢/啊/哦，
    # 旧口径把「啊」排在第一位，直接强化了模型对「啊」的偏好
    # （真实语料句尾「啊」仅 5.7%，而 bot 实际输出 73.2%）。
    tail_hits = Counter()
    for text in cleaned:
        ch = _tail_char(text)
        if ch and ch in _TAIL_PARTICLES:
            tail_hits[ch] += 1

    comma_total = sum(text.count("，") + text.count(",") for text in cleaned)
    # 句尾口径为空时（例如语料全用句号收尾）退回任意位置口径，避免渲染成空。
    top_particles = [
        p for p, _ in (tail_hits.most_common(3) or particle_hits.most_common(3))
    ]

    return {
        "version": 1,
        "sample_size": n,
        "avg_chars": round(sum(lengths) / n, 1),
        "median_chars": percentile(0.5),
        "p10_chars": percentile(0.1),
        "p90_chars": percentile(0.9),
        "short_ratio": round(_ratio([ln < 10 for ln in lengths]), 4),
        "long_ratio": round(_ratio([ln >= 40 for ln in lengths]), 4),
        "question_ratio": round(_ratio(["？" in t or "?" in t for t in cleaned]), 4),
        "exclaim_ratio": round(_ratio(["！" in t or "!" in t for t in cleaned]), 4),
        "period_ratio": round(_ratio(["。" in t or "." in t for t in cleaned]), 4),
        "ellipsis_ratio": round(_ratio(["……" in t or "..." in t for t in cleaned]), 4),
        "tilde_ratio": round(_ratio(["~" in t or "～" in t for t in cleaned]), 4),
        "emoji_ratio": round(_ratio([bool(_EMOJI_RE.search(t)) for t in cleaned]), 4),
        "comma_per_msg": round(comma_total / n, 2),
        "particle_ratio": round(_ratio([any(p in t for p in _PARTICLES) for t in cleaned]), 4),
        "top_particles": top_particles,
    }


def _ellipsis_absolute_line(fingerprint: dict) -> str:
    """把省略号占比换算成「几条里有一条」的绝对表述（v4.3.6）。

    背景：2026-11-20 实测 bot 输出含省略号 **72–84%**（11-17 71.9 → 11-20 84.2%
    持续上升），而真实语料只有 **43%**。裸百分比容易被模型理解为「接近一半，
    那就多写点」。改写成绝对频率（N 条里有 1 条）更接近「事实陈述」而非配额，
    同时明确「一条最多一次」「放句中」两个位置/密度约束——这两点来自语料实证
    （2210 条里省略号全在句中，且几乎都是一条一次）。
    """
    try:
        ratio = float(fingerprint.get("ellipsis_ratio") or 0)
    except (TypeError, ValueError):
        ratio = 0.0
    if ratio <= 0:
        return "- 说话很少用省略号，不要主动加。"
    # 换算成「几条里 1 条」。用向下取整给下界、上界 +1 形成区间，
    # 避免 round(1/0.43)=2 被读成「一半」而比实际激进。
    # 高比例时区间会塌缩，此时改用「每 N 条里约 M 条」保持准确。
    every = 1.0 / ratio
    if ratio >= 0.55:
        pct = int(round(ratio * 100))
        return (
            f"- 省略号用得克制：大约 {pct}% 的消息带一次「……」，"
            "放在句中表示停顿/迟疑；一条最多一次。"
        )
    low = max(2, int(every))
    high = low + 1
    if low >= 8:
        span = f"每 {low} 条里 1 条"
    else:
        span = f"每 {low}–{high} 条里 1 条"
    return (
        f"- 省略号用得克制：大约{span}带一次「……」，"
        "放在句中表示停顿/迟疑；一条最多一次，多数消息不带。"
    )


def fingerprint_prompt(fingerprint: dict | None) -> str:
    """把指纹压缩成注入段；样本不足/无效返回空串。"""
    if not isinstance(fingerprint, dict):
        return ""
    try:
        n = int(fingerprint.get("sample_size") or 0)
    except (TypeError, ValueError):
        return ""
    if n < MIN_SAMPLE:
        return ""

    def pct(key: str) -> int:
        try:
            return int(round(float(fingerprint.get(key) or 0) * 100))
        except (TypeError, ValueError):
            return 0

    avg = fingerprint.get("avg_chars", 0)
    median = fingerprint.get("median_chars", 0)
    p10 = fingerprint.get("p10_chars", 0)
    p90 = fingerprint.get("p90_chars", 0)
    top = fingerprint.get("top_particles") or []
    top_text = "、".join(str(x) for x in top[:3]) if top else "（无明显偏好）"

    lines = [
        "【你的真实说话数据（来自你过去的聊天，写的时候向这些数字靠拢）】",
        f"- 样本 {n} 条：平均 {avg} 字，中位 {median} 字；最少 10% 少于 {p10} 字，最多 10% 多于 {p90} 字。",
        f"- 短句(<10字) {pct('short_ratio')}%，长段(>=40字) {pct('long_ratio')}%；"
        f"问句 {pct('question_ratio')}%，感叹 {pct('exclaim_ratio')}%，句号 {pct('period_ratio')}%。",
        # v4.3.6：省略号改用「绝对频率」而非裸百分比。实测 bot 输出 72–84%，
        # 而真实语料只有 43% —— 裸百分比容易被读成「接近一半，那就多写点」。
        # 换算成「几条里有一条」后与语料口径一致，也更难被当成配额放大。
        _ellipsis_absolute_line(fingerprint),
        f"- 波浪号 {pct('tilde_ratio')}%，"
        # v4.3.9（R8-D）：emoji_ratio 此前算出来零消费者（纯死字段）。接进
        # 渲染而非删掉——它给“别堆 emoji”这条档案 avoid 项一个数字口径：
        # live 语料实测 0.2%（1105 条里 2 条），模型输出 emoji 就会明显偏离。
        f"表情符号 {pct('emoji_ratio')}%，"
        f"每条平均 {fingerprint.get('comma_per_msg', 0)} 个逗号；"
        f"带语气词的消息 {pct('particle_ratio')}%，最常用：{top_text}。",
        "【硬性表达习惯（比统计更重要，每条回复都要检查）】",
        # v4.3.7（R7-D）：删掉「每 3 条回复至少 1 条少于 10 字」与「每 2 条至少
        # 1 条带语气词」两条**硬配额**。它们与上方统计行自相矛盾：
        #   短句配额 33% vs 统计 16%（差 17.4 个百分点）
        #   语气词配额 50% vs 统计 47%
        # 而且这正是 v4.3.5 给省略号删掉的那类缺陷——当时注释写明「删掉省略号
        # 硬配额因为模型过度补偿」，但**同类缺陷只修了省略号一条**，短句与
        # 语气词原样留着。实测后果：语料句尾「啊」仅 5.7%，bot 实际输出 73.2%。
        # 现在统一改为「按上方统计比例自然出现，不设硬指标」。
        "- 句长按上面的分位走：该短就短，但不要为了凑短句把话切碎。",
        "- 语气词按上面的比例自然带出，优先放句尾；不要每条都挂，也不要一个不用。",
        # v4.3.5：删掉「每 2–3 条至少 1 条用「……」」的硬配额。实测该配额与上方
        # 统计行（省略号 N%）重复约束，模型过度补偿后 **93.8% 的回复以「……」开头**、
        # 句尾 0%（2026-11-19 实测 30/32）。v4.3.7 补正：当时依据的「真实语料省略号
        # 全在句中（句首 0 / 句尾 0）」是测量假象（语料 93.4% 被 []/「」包裹），
        # 剥壳后真实分布是 句中 69.5% / 句尾 16.9% / 句首 13.6%。删配额的结论不变
        # （配额确实会造成过度补偿），但依据已更新。
        "- 接话不是追问：默认只接住对方的话（回应/吐槽/补充），不提问。",
        "- 只有同时满足才追问：①对方刚说了未闭合的具体信息（计划/困扰/选择/结果/"
        "时间地点）；②这个细节影响你怎么接；③问题指向具体的人/事/时间/原因；"
        "④最近 3 条内没问过。一条最多一个问题。",
        "- 禁止豆包式提问：空泛的「你呢/你说呢/你怎么看/还有吗/想聊点什么」、"
        "复述对方原话的提问、每条都问、用问题填空白。对方在抱怨或情绪低落时"
        "只接情绪，不追问。",
        "生成时像这些真实消息一样断句：该短就短，不要每条都写成完整、匀称的段落；"
        "语气词按上面的比例自然出现，不要堆；省略号按上面的频率用，多数消息不带。",
    ]
    return "\n".join(lines)


def _stable_unique(values: list[str]) -> list[str]:
    """保序去重（dict 保插入序；不用 set，避免哈希种子影响遍历顺序）。"""
    out: list[str] = []
    seen: set[str] = set()
    for v in values:
        if v in seen:
            continue
        seen.add(v)
        out.append(v)
    return out


def select_exemplars(
    texts: Iterable[str], fingerprint: dict | None = None, *, limit: int = 3
) -> list[str]:
    """从真实语料里挑 2–3 条「语气锚点」示例，供 few-shot 注入。

    取长度分位附近的三条（短/中/长），而不是随机抽——让模型同时看到
    「短句怎么停」「中句怎么接」「长句怎么展开」。只返回原文，不做改写；
    内容属于用户自己的语料，调用方负责只在本地 prompt 使用。
    """
    cleaned = [t.strip() for t in texts if isinstance(t, str) and len(t.strip()) >= 2]
    if not cleaned or limit <= 0:
        return []
    fp = fingerprint if isinstance(fingerprint, dict) else {}
    lengths = sorted(len(t) for t in cleaned)
    n = len(lengths)

    def has_style_signal(text: str) -> bool:
        return (
            "……" in text
            or "..." in text
            or any(p in text for p in _PARTICLES)
            or text[:1] in "嗯哦啊唔诶"
        )

    # 优先选「本身带省略号/语气词」的真实消息，让 few-shot 真的示范语言习惯；
    # 风格样本不足时才退回纯长度分位。
    style_pool = [t for t in cleaned if has_style_signal(t)]
    pool = style_pool if len(style_pool) >= 3 else cleaned
    pool_lengths = sorted(len(t) for t in pool)
    # v4.3.7（R7-D）：更正 v4.3.5 的错误依据。旧注释称「真实语料 2210 条里省略号
    # 全在句中（句首 0 / 句尾 0）」——那是**测量假象**：语料 93.4% 被 []/「」包裹，
    # `[……` 的起点恒为 1，被一律判成句中。剥包裹后重算（1105 条真实语料）：
    #   含省略号 479 条 → 句中 333 / 句尾 81 / 句首 65（13.6% / 16.9% / 69.5%）。
    # 因此「排除句首样本」这个策略本身仍然成立（句首只占 13.6%，且喂给模型容易
    # 被抄成固定开头），但现在它排除的是**真实存在**的一小撮，而不是全部假象。
    ellipsis_pool = [
        t
        for t in pool
        if ("……" in t or "..." in t) and _ellipsis_position(t) != "head"
    ]

    def pick(target: int, candidates: list[str] | None = None) -> str | None:
        values = candidates or pool
        if not values:
            return None
        # v4.3.9（R8-D）：去重后必须**全序**排序。旧实现 `sorted(set(values),
        # key=(距离, 长度))` 在「多条样本同长度」时只靠排序稳定性决定胜负，
        # 而 set 的迭代顺序随进程哈希种子变化——同一份语料每次重启会选出
        # 完全不同的 3 条锚点（实测 PYTHONHASHSEED=0/1/2/3/42/12345 六次
        # 得到六组不同结果）。补 `t` 作为最终比较键后输出与进程无关。
        ordered = sorted(
            _stable_unique(values), key=lambda t: (abs(len(t) - target), len(t), t)
        )
        for item in ordered:
            if item not in seen:
                return item
        return None

    def quantile(values: list[int], p: float) -> int:
        return values[min(len(values) - 1, max(0, int(round((len(values) - 1) * p))))]

    targets = [
        quantile(pool_lengths, 0.1),
        quantile(pool_lengths, 0.5),
        quantile(pool_lengths, 0.9),
    ]
    picked: list[str] = []
    seen: set[str] = set()
    # v4.3.5：先整体剔除「以省略号开头」的样本，再进入任何挑选分支。
    # 仅在 candidates 层做过滤不够——下面的 `pick(target, pool)` 兜底会在
    # ellipsis_pool 为空/取尽时从全池捞回句首样本（实测漏出一条「……好」）。
    def _not_head_ellipsis(text: str) -> bool:
        return _ellipsis_position(text) != "head"

    safe_pool = [t for t in pool if _not_head_ellipsis(t)]
    safe_ellipsis_pool = [t for t in ellipsis_pool if _not_head_ellipsis(t)]

    for index, target in enumerate(targets):
        # v4.3.5：不再「前两条强制从带省略号的样本里挑」。该策略本意是让 few-shot
        # 至少示范一次停顿，但它把「省略号」特殊化了 —— 模型学会的是「这条消息
        # 该带省略号」，而不是「停顿在句中自然出现」。现改为：只在第 2 条（中位）
        # 优先取句中省略号样本，其余按长度分位从全池取，保持示例语气的多样性。
        use_ellipsis = index == 1 and len(safe_ellipsis_pool) >= 1
        candidates = safe_ellipsis_pool if use_ellipsis else safe_pool
        item = pick(target, candidates)
        if not item:
            item = pick(target, safe_pool)
        if not item:
            continue
        seen.add(item)
        picked.append(" ".join(item.split())[:80])
        if len(picked) >= limit:
            break
    return picked


def exemplar_prompt(exemplars: list[str] | None) -> str:
    """把语气锚点渲染成 few-shot 段；空列表返回空串。"""
    items = [e.strip() for e in (exemplars or []) if isinstance(e, str) and e.strip()]
    if not items:
        return ""
    lines = ["【语气锚点（来自你的真实消息，模仿节奏、停顿、省略号和语气词，不要照抄内容）】"]
    for item in items[:3]:
        lines.append(f"- {item}")
    return "\n".join(lines)

