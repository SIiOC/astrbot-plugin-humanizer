# -*- coding: utf-8 -*-
"""
复读拦截（纯逻辑层）。

背景（2026-09-06 日志实证，当天 5 对样本）：agent 模式下模型先调
send_message_to_user 把回复发一遍，agent 循环继续后又生成一段内容几乎
相同的「最终回复」，由 RespondStage 再次发出——QQ 侧收到两条复读。
框架 respond 阶段已有「待发文本 in 已发文本列表」的原生防护，但匹配是
strip 后逐字相等，只差一个尾句号/空格就漏（当天 3/5 对属于此类）。

本模块在归一化（去空白/标点/emoji、转小写）后做三重判定：
1. 单条相似：与任一已发文本 SequenceMatcher ratio >= 阈值；
2. 包含：待发文本包含某条已发文本（改写+追加型），或被其包含；
3. 拼接：模型分段发送后把全文拼着重发（与已发文本的拼接串互含）。

判定方向：宁漏勿误杀——异常、低置信、过短文本一律放行，最坏退化为
现状（漏拦），绝不吞正常回复。真实样本校准记录：
- 命中：同文+尾句号（ratio=1.0）、同文+句中空格（1.0）、一字之差改写（~0.83）
- 放行：强改写有增量型（"瑞幸9.9安排上"→"9块9的冰美式直接安排"，~0.14，
  有新信息，非复读）
"""

import re
from difflib import SequenceMatcher

# 归一化：中文属 Unicode 字母类会被 \w 保留，空白/标点/emoji 落入 \W 被去除。
_NORM_RE = re.compile(r"[\s\W_]+", re.UNICODE)

# 待发文本归一化后短于该长度不判——过短的高相似（"好呀宝"类寒暄）误杀面大。
MIN_NORM_LEN = 8

# v4.3.9（R8-E O3）：子集方向的覆盖率下限。
#
# 判定 3 原本用的是「拼接串与待发文本互含」，两个方向被同等对待：
#   - `joined in a`：待发全文包含本轮已发的**全部**内容 → 明确复读，拦；
#   - `a in joined`：待发文本只是已发内容的**一小段** → 这往往是正常收尾，
#     不是复读。反例：本轮已发 300 字（问候+说明），最终回复只补一句
#     "嗯，知道了"（10 字）恰好被那段长文本包含 → 旧实现直接判 1.0 拦掉，
#     用户看到的是「说了长话却没回应」。
# 因此子集方向要求待发文本至少覆盖拼接串的 MIN_SUBSET_COVERAGE 才拦。
MIN_SUBSET_COVERAGE = 0.5

# 判定原因码（explain_match 返回，便于控制台/日志展示为什么拦或放行）
REASON_SCORE = "similarity"        # 单条相似度达标
REASON_CONTAINED = "contained"     # 待发已含某条已发全文（改写+追加型）
REASON_JOINED = "joined"           # 与已发拼接串互相包含（分段后整段重发）
REASON_BELOW = "below_threshold"   # 相似但未达阈值
REASON_TOO_SHORT = "too_short"     # 归一化后过短，不判
REASON_NO_SENT = "no_sent_texts"   # 本轮没有登记已发文本，不判
REASON_EMPTY = "empty_text"        # 待发文本为空
# v4.3.9（R8 审查新增）：字面高度相似但关键差异词不同 → 语义不同，放行。
REASON_KEY_DIFF = "key_diff"       # 时间/否定/数量词不同，不判复读

# v4.3.9（R8 审查）：关键差异词保护。
#
# 字符级 SequenceMatcher 分不清「我们明天几点集合」与「我们后天几点集合」——
# 实测相似度 **0.875**，超过默认阈值 0.82，于是后一句被判定为复读**直接丢弃
# （chain=[] 且 return，用户收不到这条）**。这类「仅差一个关键实词」的句子
# 语义完全不同，属于必须放行的假阳性。
#
# 保护策略（只放宽、不收紧，因此不会让真复读漏网）：
#   若两串的差异**恰好且仅**落在下列关键词集合内（即把关键词各替换成占位符后
#   完全相同），说明差别只在时间/否定/数量/人称这些「换一个就换意思」的位置，
#   语义不等价，放行。
_KEY_DIFF_TOKENS = (
    # 时间
    "昨天", "今天", "明天", "后天", "前天", "大后天",
    "上午", "下午", "中午", "早上", "晚上", "凌晨", "白天", "半夜",
    "周一", "周二", "周三", "周四", "周五", "周六", "周日", "周天",
    "这周", "下周", "上周", "这个月", "下个月", "上个月",
    "现在", "马上", "已经", "还没", "刚刚", "等会", "一会儿",
    # 否定（翻转语义）
    "不", "没", "别", "勿", "未", "非",
    # 数量/程度
    "一", "二", "三", "四", "五", "六", "七", "八", "九", "十",
    "两", "半", "几", "多少", "多", "少", "很", "太", "最",
    # 人称/指向（换成对方就换了对象）
    "我", "你", "他", "她", "它", "我们", "你们", "他们",
)


def _strip_key_diffs(text: str) -> str:
    """删除关键差异词（长词优先，避免「后天」被拆成「后」「天」两次删）。"""
    out = text
    for token in sorted(_KEY_DIFF_TOKENS, key=len, reverse=True):
        out = out.replace(token, "")
    return out


def _differs_only_in_key_tokens(a: str, b: str) -> bool:
    """两串是否「仅关键差异词不同」。

    v4.3.9（R8 审查修正）：首版用「掩码成占位符后相等」，只能覆盖**替换型**
    差异（「明天」→「后天」）。但否定词最常见的是**插入/删除型**：
    「不太可行」vs「太可行」——多一个「不」字，掩码后长度不同，保护失效
    （实测相似度 0.957 仍被判复读）。改为「删除关键词后比较」，
    替换/插入/删除三种形态一并覆盖。

    守卫：删除后太短（<4 字）说明整句几乎都是关键词，差异不可信，不触发保护。
    """
    if a == b:
        return False
    sa, sb = _strip_key_diffs(a), _strip_key_diffs(b)
    if sa != sb:
        return False
    return len(sa) >= 4


def normalize(text: str) -> str:
    """归一化：去除空白、标点、emoji 与下划线后转小写。"""
    return _NORM_RE.sub("", text or "").lower()


def _decide(text: str, sent_texts, threshold: float):
    """复读判定的单一真源：返回 (分数或 0.0, 原因码)。

    match_sent_text 与 explain_match 共用本函数，保证「拦/放行」与
    「展示给用户的原因」永不脱节。
    """
    if not sent_texts or not isinstance(sent_texts, (list, tuple)):
        return 0.0, REASON_NO_SENT
    a = normalize(text)
    if not a:
        return 0.0, REASON_EMPTY
    if len(a) < MIN_NORM_LEN:
        return 0.0, REASON_TOO_SHORT

    norms = [n for n in (normalize(s) for s in sent_texts) if n]
    if not norms:
        return 0.0, REASON_NO_SENT

    # 判定 3（拼接）：分段发送后全文拼着重发；顺带覆盖待发内容已是
    # 已发内容子集的情形（仅当子集占比足够大，见 MIN_SUBSET_COVERAGE）。
    # v4.3.13（D-2）：同样校验关键差异词，避免单条否定/时间词增删
    # （如「不去图书馆…」vs「去图书馆…」）被拼接规则抢先吞掉。
    saw_key_diff = False
    joined = "".join(norms)
    if len(joined) >= MIN_NORM_LEN:
        if joined in a or (
            a in joined and len(a) / len(joined) >= MIN_SUBSET_COVERAGE
        ):
            if _differs_only_in_key_tokens(a, joined):
                saw_key_diff = True
            else:
                return 1.0, REASON_JOINED

    best = 0.0
    for b in norms:
        # 判定 2（包含）：改写+追加型——待发文本已含某条已发全文。
        if len(b) >= MIN_NORM_LEN and (a.startswith(b) or b in a):
            # v4.3.9（R8 审查）：包含关系同样要看关键差异词。反例
            # 「我们明天几点集合」/「我们后天几点集合」在归一化后长度相同、
            # 不构成包含，但若一条是另一条的前缀（如「他说不去」/「他说不去吗」
            # 之外的时间词替换场景），仍可能误判。
            if _differs_only_in_key_tokens(a, b):
                saw_key_diff = True
                continue
            return 1.0, REASON_CONTAINED
        # 判定 1（相似）：改写型复读。autojunk=False：默认值在长文本上
        # 会把高频字当 junk 导致 ratio 失真。
        r = SequenceMatcher(None, a, b, autojunk=False).ratio()
        # v4.3.13（D-2）：仅差关键实词时只跳过当前条目，不再提前 return，
        # 以免漏检后续条目中的真正逐字复读。
        if r >= threshold and _differs_only_in_key_tokens(a, b):
            saw_key_diff = True
            continue
        if r > best:
            best = r
    if best >= threshold:
        return best, REASON_SCORE
    if saw_key_diff:
        return 0.0, REASON_KEY_DIFF
    return 0.0, REASON_BELOW


def match_sent_text(text: str, sent_texts, threshold: float) -> float:
    """判定待发文本是否复读本轮回合已发内容。

    Args:
        text: 待发送的最终回复全文（消息链上所有 Plain 拼接）。
        sent_texts: 框架 v20260831 补丁登记在
            ``_send_message_to_user_current_session_plain_texts`` 的本轮
            已发纯文本列表（strip 后）。
        threshold: 单条相似度判定阈值（0~1），实测 0.82 可拦一字之差
            的 12 字短句且距正常"另说一段"场景（<0.6）有充足间隔。

    Returns:
        命中时的相似度分数（用于日志），未命中返回 0.0。
    """
    score, _reason = _decide(text, sent_texts, threshold)
    return score


def explain_match(text: str, sent_texts, threshold: float):
    """同 match_sent_text，但额外返回原因码（v4.3.9，供控制台展示）。

    原因码见 REASON_* 常量：命中为 similarity / contained / joined，
    放行为 below_threshold / too_short / no_sent_texts / empty_text。
    """
    return _decide(text, sent_texts, threshold)
