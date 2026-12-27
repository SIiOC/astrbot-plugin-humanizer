# -*- coding: utf-8 -*-
"""拟人打字延迟（极简纯逻辑层）。

一步到位估算目标回复耗时：
    target = (起手基线 + 字数 × 每字耗时) × 轻微随机抖动 × 热度系数 × 深夜系数
再夹进 [delay_min, delay_max]，最终按补足式语义 ``max(0, target - elapsed)``
决定还需等待多久（自然耗时已达标则零补足）。
"""

from __future__ import annotations

import math
import random
from typing import Optional

BASE_DELAY = 1.0            # 起手基线（秒）
PER_CHAR_SECONDS = 0.25     # 每字自然打字耗时（秒，约 4 字/秒）
JITTER_RANGE = (0.85, 1.15) # ±15% 轻微随机抖动
HOT_FACTOR = 0.6            # 热聊快回系数
NIGHT_FACTOR = 1.25         # 深夜（23:00–06:59）稍慢系数
DEFAULT_DELAY_MIN = 1.5
DEFAULT_DELAY_MAX = 12.0


def time_factor(hour: Optional[int]) -> float:
    """按小时返回时段系数：深夜 23:00–06:59 稍慢（1.25×），其余 1.0。"""
    if hour is None:
        return 1.0
    try:
        h = int(hour) % 24
    except (TypeError, ValueError):
        return 1.0
    return NIGHT_FACTOR if (h >= 23 or h < 7) else 1.0


def heat_factor(heat: Optional[str]) -> float:
    """按对话热度微调系数：hot 快回（0.6×），其余 1.0。"""
    return HOT_FACTOR if str(heat or "").strip().lower() == "hot" else 1.0


def clamp_delay(
    delay: float,
    delay_min: float = 0.0,
    delay_max: float = 0.0,
) -> float:
    """按 [delay_min, delay_max] 裁剪延迟（0 表示不限，min>max 自动互换）。"""
    try:
        val = float(delay or 0.0)
    except (TypeError, ValueError):
        val = 0.0
    if not math.isfinite(val) or val < 0:
        val = 0.0

    try:
        d_min = float(delay_min or 0.0)
    except (TypeError, ValueError):
        d_min = 0.0
    try:
        d_max = float(delay_max or 0.0)
    except (TypeError, ValueError):
        d_max = 0.0
    if not math.isfinite(d_min) or d_min < 0:
        d_min = 0.0
    if not math.isfinite(d_max) or d_max < 0:
        d_max = 0.0

    if d_min > 0 and d_max > 0 and d_min > d_max:
        d_min, d_max = d_max, d_min
    if d_max > 0:
        val = min(val, d_max)
    if d_min > 0:
        val = max(val, d_min)
    return max(0.0, val)


def compute_delay(
    reply_text: str,
    *,
    delay_min: float = 0.0,
    delay_max: float = DEFAULT_DELAY_MAX,
    heat: str = "warm",
    hour: Optional[int] = None,
    rng: Optional[random.Random] = None,
) -> float:
    """一步计算目标回复延迟（秒）。"""
    text = str(reply_text or "")
    n_chars = sum(1 for c in text if not c.isspace())
    r = rng or random
    base = BASE_DELAY + n_chars * PER_CHAR_SECONDS
    jitter = r.uniform(*JITTER_RANGE)
    target = base * jitter * heat_factor(heat) * time_factor(hour)
    return round(clamp_delay(target, delay_min=delay_min, delay_max=delay_max), 3)


def settle_delay(target_delay: float, elapsed: float) -> float:
    """补足式延迟：目标总延迟减去本轮已自然耗时，下限 0（防御 NaN/负数）。"""
    try:
        target = float(target_delay or 0.0)
    except (TypeError, ValueError):
        target = 0.0
    try:
        el = float(elapsed or 0.0)
    except (TypeError, ValueError):
        el = 0.0
    if not math.isfinite(target) or target < 0:
        target = 0.0
    if not math.isfinite(el) or el < 0:
        el = 0.0
    return max(0.0, target - el)


__all__ = [
    "BASE_DELAY",
    "DEFAULT_DELAY_MAX",
    "DEFAULT_DELAY_MIN",
    "HOT_FACTOR",
    "JITTER_RANGE",
    "NIGHT_FACTOR",
    "PER_CHAR_SECONDS",
    "clamp_delay",
    "compute_delay",
    "heat_factor",
    "settle_delay",
    "time_factor",
]
