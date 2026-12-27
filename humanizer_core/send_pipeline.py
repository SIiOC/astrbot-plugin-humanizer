# -*- coding: utf-8 -*-
"""发送前决策的纯函数（纯判定，离线可测）。

- ``voice_only_sent(sent_keys)``：本轮是否已通过工具发送过 Record 语音；
- ``dedupe_hit(text, sent_texts, threshold)``：待发文本与本轮已发文本的复读相似度；
- ``match_observability(text, sent_texts, threshold)``：复读判定的可解释结果；
- ``clamp_delay(delay, delay_min, delay_max)``：目标延迟上下界裁剪。
"""

from __future__ import annotations

from typing import Any

from humanizer_core.dedupe import explain_match
from humanizer_core.dedupe import match_sent_text
from humanizer_core.typing import clamp_delay

_VOICE_KEY_PREFIX = "record:"


def voice_only_sent(sent_keys: Any) -> bool:
    """sent_keys 里是否登记过 Record 语音组件（``record:<path>``）。"""
    if not isinstance(sent_keys, list):
        return False
    return any(
        isinstance(k, str) and k.startswith(_VOICE_KEY_PREFIX) for k in sent_keys
    )


def dedupe_hit(
    text: str,
    sent_texts: Any,
    threshold: float,
) -> float:
    """待发文本与本轮已发文本的复读相似度；命中返回正分，否则 0.0。"""
    if not isinstance(sent_texts, list) or not sent_texts:
        return 0.0
    if not isinstance(text, str) or not text.strip():
        return 0.0
    return match_sent_text(text, sent_texts, threshold)


def match_observability(text: str, sent_texts, threshold: float) -> dict:
    """复读拦截的判定解释（转发 dedupe.explain_match）。"""
    score, reason = explain_match(text, sent_texts, threshold)
    return {"score": score, "hit": bool(score), "reason": reason}


__all__ = [
    "clamp_delay",
    "dedupe_hit",
    "explain_match",
    "match_observability",
    "voice_only_sent",
]
