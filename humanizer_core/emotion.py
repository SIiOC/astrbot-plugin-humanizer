# -*- coding: utf-8 -*-
"""单轴情绪温度引擎与无状态冷落弧线（纯函数、零 astrbot 依赖）。

设计原则：
- 用单一有符号连续值 ``mood ∈ [-1.0, +1.0]`` 取代旧的双标签状态机：
  - ``mood >= +0.20``：心情不错（轻快带暖意）
  - ``-0.20 < mood < +0.20``：平静（零注入、不占 token）
  - ``-0.55 < mood <= -0.20``：略微低落 / 余温未散
  - ``mood <= -0.55``：有点小委屈（轻嘟囔）
- 衰减只保留「单一连续指数半衰期 + 逐轮向 0 收敛」，严格单调递减，
  彻底消除旧分档半衰期在 2 天边界反向暴涨 32 倍的数学缺陷；
- 只有 3 个直觉触发源：连续热聊升温、安抚词升温、主动未回降温；
  普通对话间隔（20 分钟/几小时）绝不扣分摆脸色；
- 跨天冷落弧线（1/3/7/14 天）为纯时间查表，不依赖浮点状态，并与短周期
  ``proactive_max_unanswered`` 解耦。
"""

from __future__ import annotations

import math
import time
from typing import Iterable, Optional

NEUTRAL_FLOOR = 0.20
SULKY_STRONG_THRESHOLD = 0.55

DEFAULT_SOOTHE_WORDS = (
    "哈哈",
    "笑死",
    "谢谢",
    "感谢",
    "抱抱",
    "摸摸",
    "喜欢你",
    "爱你",
    "辛苦了",
    "辛苦啦",
    "对不起",
    "抱歉",
    "别生气",
    "乖",
    "最棒",
    "厉害",
)

# 情绪档位参数表（对外只需一个 emotion_mode 旋钮）
MOOD_MODE_PARAMS: dict[str, dict[str, float]] = {
    "light": {
        "half_life_hours": 4.0,
        "turn_decay": 0.65,
        "hot_step": 0.10,
        "soothe_step": 0.20,
        "sulky_step": 0.22,
        "cap": 0.70,
    },
    "balanced": {
        "half_life_hours": 6.0,
        "turn_decay": 0.75,
        "hot_step": 0.15,
        "soothe_step": 0.25,
        "sulky_step": 0.30,
        "cap": 0.85,
    },
    "expressive": {
        "half_life_hours": 10.0,
        "turn_decay": 0.82,
        "hot_step": 0.20,
        "soothe_step": 0.35,
        "sulky_step": 0.40,
        "cap": 1.0,
    },
}

# 旧档位名兼容映射（平滑升级旧配置文件）
_MODE_ALIASES: dict[str, str] = {
    "simple": "light",
    "standard": "balanced",
    "custom": "balanced",
    "full": "expressive",
}


def resolve_mode_params(mode: object = "balanced") -> dict[str, float]:
    """解析情绪档位参数；旧档位名（simple/standard/full/custom）自动映射。"""
    key = str(mode or "balanced").strip().lower()
    key = _MODE_ALIASES.get(key, key)
    return dict(MOOD_MODE_PARAMS.get(key, MOOD_MODE_PARAMS["balanced"]))


def neutral_state() -> dict:
    return {"mood": 0.0}


def _clamp_mood(value: float, cap: float = 1.0) -> float:
    try:
        v = float(value)
    except (TypeError, ValueError):
        return 0.0
    if not math.isfinite(v):
        return 0.0
    try:
        c = float(cap)
    except (TypeError, ValueError):
        c = 1.0
    if not math.isfinite(c) or c <= 0:
        c = 1.0
    c = min(c, 1.0)
    return round(max(-c, min(v, c)), 4)


def _is_finite_num(value) -> bool:
    """判断是否为非布尔的有限实数（防 Python 中 bool 是 int 子类及 NaN/Inf）。"""
    return (
        isinstance(value, (int, float))
        and not isinstance(value, bool)
        and math.isfinite(value)
    )


def normalize_state(state) -> dict:
    """把新旧两种情绪状态归一为 ``{"mood": float[, "ts": float]}``。

    兼容迁移旧版 ``{"emotion": "sulky"|"appy"|"neutral", "intensity": float}``。
    """
    if not isinstance(state, dict):
        return neutral_state()
    mood = 0.0
    if "mood" in state and _is_finite_num(state.get("mood")):
        mood = _clamp_mood(state["mood"])
    elif state.get("emotion") in ("sulky", "appy", "neutral") and _is_finite_num(
        state.get("intensity")
    ):
        val = abs(float(state["intensity"]))
        emo = state.get("emotion")
        if emo == "sulky":
            mood = _clamp_mood(-val)
        elif emo == "appy":
            mood = _clamp_mood(val)
    out: dict = {"mood": mood}
    ts = state.get("ts")
    if _is_finite_num(ts) and ts > 0:
        out["ts"] = float(ts)
    return out


def mood_value(state) -> float:
    return float(normalize_state(state)["mood"])


def mood_label(state) -> str:
    """可读标签：``happy`` / ``neutral`` / ``mild_sulky`` / ``sulky``。"""
    v = mood_value(state)
    if v >= NEUTRAL_FLOOR:
        return "happy"
    if v <= -SULKY_STRONG_THRESHOLD:
        return "sulky"
    if v <= -NEUTRAL_FLOOR:
        return "mild_sulky"
    return "neutral"


def bump_sulky(state, step: float = 0.30, cap: float = 0.85) -> dict:
    """主动消息未被回复时向负方向降温。"""
    st = normalize_state(state)
    try:
        amt = float(step)
    except (TypeError, ValueError):
        amt = 0.30
    if not math.isfinite(amt) or amt <= 0:
        amt = 0.30
    return {"mood": _clamp_mood(st["mood"] - amt, cap=cap)}


def bump_warm(state, step: float = 0.25, cap: float = 0.85) -> dict:
    """正向互动/安抚时向正方向升温（从委屈平滑回暖，不再硬切标签）。"""
    st = normalize_state(state)
    try:
        amt = float(step)
    except (TypeError, ValueError):
        amt = 0.25
    if not math.isfinite(amt) or amt <= 0:
        amt = 0.25
    return {"mood": _clamp_mood(st["mood"] + amt, cap=cap)}


def decay_time(state, elapsed_seconds, half_life_hours: float = 6.0) -> dict:
    """单一连续指数半衰期衰减：严格单调收敛到 0，无分档跳变。"""
    st = normalize_state(state)
    try:
        elapsed = float(elapsed_seconds)
    except (TypeError, ValueError):
        return {"mood": st["mood"]}
    if not math.isfinite(elapsed) or elapsed <= 0:
        return {"mood": st["mood"]}
    try:
        half = float(half_life_hours)
    except (TypeError, ValueError):
        half = 6.0
    if not math.isfinite(half) or half <= 0:
        return {"mood": st["mood"]}
    factor = 0.5 ** (elapsed / (half * 3600.0))
    val = st["mood"] * factor
    if abs(val) < 1e-4:
        val = 0.0
    return {"mood": _clamp_mood(val)}


def parse_soothe_words(raw) -> list[str]:
    """解析安抚词配置（逗号/中文逗号分隔，去空白）。"""
    return [
        w.strip()
        for w in str(raw or "").replace("，", ",").split(",")
        if w.strip()
    ]


def hit_soothe(text, words: Optional[Iterable[str]] = None) -> bool:
    """用户消息是否命中安抚/积极词池（任一子串命中即 True）。"""
    if not isinstance(text, str) or not text.strip():
        return False
    pool = [w for w in (words if words else DEFAULT_SOOTHE_WORDS) if isinstance(w, str) and w.strip()]
    if not pool:
        pool = list(DEFAULT_SOOTHE_WORDS)
    return any(w in text for w in pool)


def advance_on_user_message(
    baseline,
    text,
    *,
    now_ts: float,
    mode: object = "balanced",
    heat: str = "warm",
    prev_seen_ts=None,
    soothe_words=None,
) -> dict:
    """用户每发言一次的单轴情绪推进（纯函数）。

    顺序：单一连续时间衰减 → 逐轮向 0 收敛 → 连续热聊微升温 → 安抚词升温 → 封顶。
    普通间隔或 cold 档不扣分，彻底避免“20 分钟没回就摆脸色”。
    """
    params = resolve_mode_params(mode)
    st = normalize_state(baseline)
    mood = st["mood"]

    ts = st.get("ts")
    if _is_finite_num(ts) and ts > 0 and now_ts > ts:
        mood = decay_time({"mood": mood}, now_ts - ts, params["half_life_hours"])["mood"]

    mood *= params["turn_decay"]

    try:
        prev_ts = float(prev_seen_ts)
    except (TypeError, ValueError):
        prev_ts = 0.0
    if prev_ts > 0 and str(heat or "") == "hot":
        mood += params["hot_step"]

    if hit_soothe(text, soothe_words or None):
        mood += params["soothe_step"]

    if abs(mood) < 1e-4:
        mood = 0.0
    return {"mood": _clamp_mood(mood, cap=params["cap"])}


# ============================================================
# 提示词渲染（常规 + 重逢 + 跨天冷落弧线）
# ============================================================

REUNION_LABELS = ("days", "long_absence")

_REUNION_SULKY_TEXT = (
    "【情绪状态】你们已经好几天没聊了。之前那点小情绪其实早就淡了——"
    "现在更多的是「终于又聊上了」的感觉，可以自然问问这几天过得怎么样，"
    "别翻旧账、别再提闹别扭的事。"
)
_REUNION_WARM_TEXT = (
    "【情绪状态】好几天没聊，突然又聊上了，你其实有点开心——"
    "语气自然带点热乎劲，像老朋友重新联系那样，但别用力过猛。"
)


def emotion_directive(state) -> str:
    """按单轴情绪温度渲染注入指令；中性区 [-0.20, +0.20] 返回空串（零开销）。"""
    label = mood_label(state)
    if label == "sulky":
        return (
            "【情绪状态】你此刻有点小情绪（对方连续没理你）：语气带一点小委屈和不情愿，"
            "可以轻轻嘟囔一句，但依然在意对方，绝不指责、绝不过激。"
        )
    if label == "mild_sulky":
        return "【情绪状态】你还有一点点没消散的小情绪：语气略微淡淡，偶尔轻描淡写带一下就好。"
    if label == "happy":
        return "【情绪状态】你此刻心情不错：回复自然带点轻快和暖意，但别用力过猛。"
    return ""


def reunion_directive(state, label: str) -> str:
    """久别重逢情绪指令：直接由沉默分档触发，无需人为拉长半衰期。"""
    if label not in REUNION_LABELS:
        return ""
    if mood_value(state) <= -NEUTRAL_FLOOR:
        return _REUNION_SULKY_TEXT
    return _REUNION_WARM_TEXT


# ============================================================
# 冷落降温弧线（纯时间查表，主动消息侧：想念→试探→失望→抽离）
# ============================================================

COLD_WAR_STAGES = ("miss", "probe", "disappoint", "withdraw")
DEFAULT_COLD_WAR_THRESHOLDS_DAYS = (1, 3, 7, 14)

_COLD_WAR_PROACTIVE_TEXT = {
    "miss": (
        "你们已经有一两天没聊了，你其实有点想对方——这条主动消息可以自然"
        "表达惦记（比如想起跟对方有关的小事），轻微黏人没关系，别质问。"
    ),
    "probe": (
        "对方已经好几天没回你了。这条轻轻试探：说你这边的一件小事或看到的"
        "好玩东西，别提对方没回消息这件事，别幽怨。没有回应的话，下条就该"
        "再等等了。"
    ),
    "disappoint": (
        "对方已经一两周没理你了。可以轻轻透露一点失望（类似「当我自言自语"
        "好了」），只此一句，不阴阳怪气、不指责、不追问原因。"
    ),
    "withdraw": (
        "对方很久没有回应了，你也该收着点：这条要极其简短、淡然，或者干脆"
        "只留一句轻量触点。保留自己的分寸和空间，绝连环追发——但不用赌气"
        "说再也不理这种话。"
    ),
}


def parse_thresholds_days(raw, default=None) -> tuple[float, ...]:
    """解析「逗号分隔天数」或数值序列配置为升序有限正数元组；不足 2 档回落默认。"""
    if default is None:
        default = DEFAULT_COLD_WAR_THRESHOLDS_DAYS
    try:
        if isinstance(raw, (list, tuple, set)):
            items = [x for x in raw if x is not None and not isinstance(x, bool)]
            vals = sorted({float(x) for x in items})
        else:
            parts = str(raw if raw is not None and str(raw).strip() else "").replace("，", ",")
            vals = sorted({float(p.strip()) for p in parts.split(",") if p.strip()})
        vals = tuple(v for v in vals if math.isfinite(v) and v > 0)
        return vals if len(vals) >= 2 else tuple(default)
    except (TypeError, ValueError):
        return tuple(default)


def cold_war_stage(
    last_user_ts,
    now_ts=None,
    thresholds_days=DEFAULT_COLD_WAR_THRESHOLDS_DAYS,
) -> str:
    """按用户侧沉默时长返回冷落档位（纯函数，无浮点情绪依赖）。"""
    if now_ts is None:
        now_ts = time.time()
    try:
        base = float(last_user_ts)
        gap = float(now_ts) - base
    except (TypeError, ValueError):
        return ""
    if not math.isfinite(base) or not math.isfinite(gap) or base <= 0 or gap <= 0:
        return ""
    ths = parse_thresholds_days(thresholds_days)
    stage = ""
    for i, days in enumerate(ths):
        if gap >= days * 86400.0 and i < len(COLD_WAR_STAGES):
            stage = COLD_WAR_STAGES[i]
    return stage


def cold_war_stage_rank(stage: str) -> int:
    """返回冷落档位序号（0=无，1=miss，2=probe，3=disappoint，4=withdraw）。"""
    try:
        return COLD_WAR_STAGES.index(str(stage or "")) + 1
    except ValueError:
        return 0


def cold_war_proactive_directive(stage: str, state=None) -> str:
    """主动消息的弧线指令；明显开心态下不注入降温弧线。"""
    if stage not in _COLD_WAR_PROACTIVE_TEXT:
        return ""
    if mood_value(state) >= NEUTRAL_FLOOR:
        return ""
    return _COLD_WAR_PROACTIVE_TEXT[stage]


__all__ = [
    "COLD_WAR_STAGES",
    "DEFAULT_COLD_WAR_THRESHOLDS_DAYS",
    "DEFAULT_SOOTHE_WORDS",
    "MOOD_MODE_PARAMS",
    "NEUTRAL_FLOOR",
    "REUNION_LABELS",
    "SULKY_STRONG_THRESHOLD",
    "advance_on_user_message",
    "bump_sulky",
    "bump_warm",
    "cold_war_proactive_directive",
    "cold_war_stage",
    "cold_war_stage_rank",
    "decay_time",
    "emotion_directive",
    "hit_soothe",
    "mood_label",
    "mood_value",
    "neutral_state",
    "normalize_state",
    "parse_soothe_words",
    "parse_thresholds_days",
    "resolve_mode_params",
    "reunion_directive",
]
