# -*- coding: utf-8 -*-
"""检索规划纯函数（v4.0 Phase 4/8，从 main._retrieve_examples 下沉）。

把检索前的参数派生（top_k 夹逼、rerank 候选池、检索超时校验、缓存键
摘要）集中为可离线单测的纯函数；框架读取（event/kb_manager/config）与
IO 编排留在 main 适配层。

语义逐字对齐旧内联实现：
- top_k：`max(1, min(cfg, 5))`，cfg 非法回落 3；
- 候选池：仅 rerank 生效时放大到 `max(top_k, min(cfg_default_12, 30))`；
  非 rerank 时恒等于 top_k；
- 检索超时：非法/非正一律回落 5.0（v3.7.0 事故同型防线）；
- 缓存键摘要：查询完整规范化文本的 sha256 前 24 位（前缀截断会让长查询
  前 64 字相同者错误命中同一缓存）。

v4.3.8（R8-A F3/P2）：补 ``clamp_phrase_topk``——语言趋同的「注入高频短语数」
在 main 里直接 `int(_group_num(...) or 3)` 读，**没有上界**，而 schema 提示是
1~5。配置成 50 时 ``build_lang_mirror_text`` 会真的渲染 50 个短语（每项预算
失守）。夹逼纯函数放这里与其余检索参数派生同源，main 只需一行接入。
"""

from __future__ import annotations

import hashlib
import re
from typing import Any

_TOP_K_DEFAULT = 3
_TOP_K_MAX = 5
_RERANK_CANDIDATES_DEFAULT = 12
_RERANK_CANDIDATES_MAX = 30
_RETRIEVAL_TIMEOUT_DEFAULT = 5.0
_PHRASE_TOPK_DEFAULT = 3
_PHRASE_TOPK_MAX = 5
_SHORT_QUERY_THRESHOLD = 8
_SHORT_QUERY_CTX_MAX = 48

_STRIP_PUNCT_RE = re.compile(r"[\s,!;:~～，。！、；：…·—_（）()\[\]【】「」『』\"'`]+")
_REPEAT_CHAR_RE = re.compile(r"(.)\1{2,}")

# 纯应答/敷衍短词：无语义信息，触发知识库检索只会捞出无关例句并浪费延迟
_TRIVIAL_FILLERS = frozenset({
    "嗯", "嗯嗯", "嗯哼", "哦", "哦哦", "噢", "噢噢", "啊", "额", "呃",
    "好", "好的", "好吧", "好呀", "好哦", "好的呢", "好嘞", "行", "行吧",
    "成", "妥", "中", "可以", "没问题", "收到", "明白", "知道", "知道了",
    "懂", "懂了", "是", "是的", "对", "对的", "确实", "没错", "ok", "okay",
    "哈", "哈哈", "呵", "呵呵", "嘿", "嘿嘿", "嘻", "嘻嘻", "噗", "草", "笑死",
    "em", "emm", "1", "11", "6", "66",
})


def clamp_top_k(raw: Any, default: int = _TOP_K_DEFAULT) -> int:
    """检索 top_k：非法回落 default，再夹到 [1, 5]。"""
    try:
        val = int(raw)
    except (TypeError, ValueError):
        val = default
    return max(1, min(val, _TOP_K_MAX))


def clamp_phrase_topk(raw: Any, default: int = _PHRASE_TOPK_DEFAULT) -> int:
    """语言趋同注入的高频短语数：非正/非法回落 default，正数夹到 [1, 5]。

    v4.3.8（R8-A）：`_conf_schema.json` 对 ``lang_mirror_topk`` 的提示是
    「每次注入的高频短语上限（1~5）」，但 main._lang_mirror_text 只做了
    ``int(...) or 3``——没有上界。与 ``clamp_top_k`` 同型，保证「配置上限」
    与「实际注入条数」不会脱钩。

    非正值按「未配置」处理回落 default（沿用 main 原 ``or 3`` 对 0 的语义）；
    ``clamp_top_k`` 的 ``max(1, ...)`` 相反，是历史契约，不改。
    """
    try:
        val = int(raw)
    except (TypeError, ValueError):
        val = default
    if val <= 0:
        val = default
    return min(val, _PHRASE_TOPK_MAX)


def resolve_candidates(
    rerank_active: bool,
    top_k: int,
    raw_candidates: Any = None,
) -> int:
    """检索候选池大小。

    非 rerank：恒等于 top_k（候选池==top_k 时重排只在几条内换序，无价值）。
    rerank 生效：`int(raw or 12)`（0/None/空 → 12；非法 → 12），
    再夹到 [top_k, 30]（候选池不得小于 top_k）。
    """
    if not rerank_active:
        return top_k
    try:
        val = int(raw_candidates or _RERANK_CANDIDATES_DEFAULT)
    except (TypeError, ValueError):
        val = _RERANK_CANDIDATES_DEFAULT
    return max(top_k, min(val, _RERANK_CANDIDATES_MAX))


def resolve_retrieval_timeout(
    raw: Any, default: float = _RETRIEVAL_TIMEOUT_DEFAULT
) -> float:
    """检索超时（秒）：非法/非正一律回落 default（防无超时挂起卡死钩子）。"""
    try:
        val = float(raw)
    except (TypeError, ValueError):
        return default
    if not (val > 0):
        return default
    return val


def query_digest(query: str) -> str:
    """查询完整规范化文本的摘要（空白折叠 + sha256 前 24 位）。"""
    norm = " ".join(str(query or "").split())
    return hashlib.sha256(norm.encode("utf-8", "replace")).hexdigest()[:24]


def is_trivial_filler_query(query: str) -> bool:
    """判断消息是否为纯应答/敷衍短词（如「嗯嗯」「好的」「哈哈哈」「ok」）。

    这类消息不含话题语境，跳过例句检索可避免捞出随机无关示例并省去一次检索延迟。
    含问号（如「可以？」「对？」）或超过 6 字的普通消息一律不跳过，绝不误伤。
    """
    raw = str(query or "").strip()
    if not raw:
        return True
    if "?" in raw or "？" in raw:
        return False
    cleaned = _STRIP_PUNCT_RE.sub("", raw).strip(".-").lower()
    if not cleaned:
        return True
    if len(cleaned) > 6:
        # 仅允许单一字符无限重复（如「哈哈哈哈哈哈哈」「嗯嗯嗯嗯嗯嗯嗯」）折叠后命中
        collapsed = _REPEAT_CHAR_RE.sub(r"\1", cleaned)
        return collapsed in _TRIVIAL_FILLERS
    if cleaned in _TRIVIAL_FILLERS:
        return True
    collapsed = _REPEAT_CHAR_RE.sub(r"\1", cleaned)
    return collapsed in _TRIVIAL_FILLERS


def augment_short_query(
    query: str,
    prev_user: str = "",
    prev_ai: str = "",
    *,
    short_threshold: int = _SHORT_QUERY_THRESHOLD,
    max_context_chars: int = _SHORT_QUERY_CTX_MAX,
) -> str:
    """短消息（< short_threshold 字）自动拼上一轮简短上下文，提升例句检索贴合度。

    优先拼上一轮 AI 发言（通常包含对方正在接的话头），缺省回退上一轮用户发言；
    消息本身已足够长或无可用上下文时原样返回。
    """
    q = " ".join(str(query or "").split())
    if not q or len(q) >= max(1, int(short_threshold)):
        return q
    ctx = " ".join(str(prev_ai or "").split()) or " ".join(str(prev_user or "").split())
    if not ctx or ctx == q:
        return q
    if len(ctx) > max_context_chars:
        ctx = ctx[-max_context_chars:]
    return f"{ctx} {q}"


__all__ = [
    "augment_short_query",
    "clamp_phrase_topk",
    "clamp_top_k",
    "is_trivial_filler_query",
    "query_digest",
    "resolve_candidates",
    "resolve_retrieval_timeout",
]
