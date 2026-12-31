# -*- coding: utf-8 -*-
"""检索结果的格式化与兜底。

main.py 调用框架 kb_manager.retrieve() 得到原始结果后，
交给本模块格式化为注入用的示例行；任何异常/空结果都返回 []，
由调用方静默回退纯风格注入，绝不影响回复。
不依赖 astrbot，便于单元测试。
"""

# kb_manager.retrieve() 返回结构（框架知识库）：
# {"context_text": ..., "results": [{"chunk_id", "content", "score", ...}, ...]}
# 若接入备选路径（自建向量库），返回结构统一在 main.py 转成以下两种之一：
#   成对 dict: {"user": ..., "assistant": ...}
#   交替行:    {"role": ..., "content": ...}

MAX_RESULTS = 20  # 单次最多接受的结果数

# v4.3.9（R8-D）：多样性重排默认参数
#   alpha = 相关度权重（1-alpha 给「与已选示例的相似度」惩罚）；0.7 ≈ 以相关为主、
#           只在明显撞车时换掉。
#   候选放大倍数：要在「候选池 → 最终 k」之间有东西可选，必须多取一些——
#   旧链路是 top_k_fusion=candidates / top_m_final=top_k，等于候选池直接被
#   截断到 k，我们就只剩「收或不收」，没有任何重排空间（R7-D 的 P2 结论）。
FETCH_MULTIPLIER = 3


def _bigrams(text: str) -> set[str]:
    s = "".join(str(text or "").split())
    if len(s) <= 1:
        return {s} if s else set()
    return {s[i: i + 2] for i in range(len(s) - 1)}


def content_similarity(a: str, b: str) -> float:
    """两条示例的内容相似度（字符二元组 Jaccard，0~1）。

    取二元组而非整句，是为了让「同一句式的不同内容」不被判成重复，而
    「只有人名/时间不同的同模板句」被判成高度相似——这正是需要去重的情形。
    """
    ba, bb = _bigrams(a), _bigrams(b)
    if not ba or not bb:
        return 0.0
    inter = len(ba & bb)
    if not inter:
        return 0.0
    return inter / len(ba | bb)


def dedupe_rows(rows: list[dict]) -> list[dict]:
    """按 content 精确去重（保序）。

    多库融合（kb_names 多个）或分片重叠时，同一 chunk 可能被返回两次；
    旧链路会把它渲染成两条一模一样的示例，白占 prompt 预算。
    """
    out: list[dict] = []
    seen: set[str] = set()
    for row in rows or []:
        if not isinstance(row, dict):
            continue
        content = str(row.get("content", "") or "")
        if not content:
            continue
        if content in seen:
            continue
        seen.add(content)
        out.append(row)
    return out


def diversify_rows(
    rows: list[dict],
    k: int,
    *,
    alpha: float = 0.7,
    recent_contents=(),
    cooldown_penalty: float = 0.65,
) -> list[dict]:
    """在候选池里选出 k 条既相关又互不雷同的示例（MMR + 跨轮冷却防复读）。

    - 相关度用**排名**代理（检索结果本身已按分数排序，我们的行不带分数）：
      ``rel(i) = 1 / (1 + i)``，第一名 1.0；
    - 轮内多样性惩罚：``(1 - alpha) * max_sim(已选)``；
    - 跨轮冷却惩罚（``recent_contents`` 非空时）：近期刚注入过的精确重复直接扣
      ``cooldown_penalty``，高度雷同（相似度 ≥ 0.65）按比例扣分；软降权而非硬删除，
      保证候选不足时仍优雅回退，绝不返回空结果。

    纯函数、无随机；候选不足 k 时返回全部，顺序即选择顺序。
    """
    pool = dedupe_rows(rows)
    if k <= 0 or not pool:
        return []
    if len(pool) <= k:
        return pool
    try:
        a = float(alpha)
    except (TypeError, ValueError):
        a = 0.7
    a = min(1.0, max(0.0, a))
    try:
        pen = max(0.0, float(cooldown_penalty))
    except (TypeError, ValueError):
        pen = 0.65
    recent_list = [
        str(x).strip() for x in (recent_contents or ()) if str(x or "").strip()
    ]
    recent_set = set(recent_list)
    remaining = list(range(len(pool)))
    chosen: list[int] = []
    while remaining and len(chosen) < k:
        best_idx = None
        best_score = None
        for idx in remaining:
            content = str(pool[idx].get("content", ""))
            rel = 1.0 / (1.0 + idx)
            if chosen:
                sim = max(
                    content_similarity(
                        content,
                        str(pool[j].get("content", "")),
                    )
                    for j in chosen
                )
            else:
                sim = 0.0
            cool = 0.0
            if recent_list and pen > 0:
                if content in recent_set:
                    cool = pen
                else:
                    rsim = max(content_similarity(content, r) for r in recent_list)
                    if rsim >= 0.65:
                        cool = pen * rsim
            score = a * rel - (1.0 - a) * sim - cool
            if best_score is None or score > best_score:
                best_score, best_idx = score, idx
        remaining.remove(best_idx)
        chosen.append(best_idx)
    return [pool[i] for i in chosen]


def _resolve_fetch_count(candidates, top_k: int, diversify: bool) -> int:
    """底层检索该取回多少条（diversify 关闭时与旧行为逐字一致）。"""
    try:
        k = max(1, int(top_k))
    except (TypeError, ValueError):
        k = 1
    if not diversify:
        return k
    try:
        c = int(candidates)
    except (TypeError, ValueError):
        c = k
    return max(k, min(c if c > 0 else k, k * FETCH_MULTIPLIER))


# ---------------------------------------------------------------------------
# v4.0 Phase 4：知识库命名/描述/结果扁平化的单一事实源（自 main.py 下沉）。
# 注意与下方 flatten_results 的区别：KB 检索结果按分数排序、无说话人语义，
# main 渲染注入段消费的是**不带 role** 的 {"content": ...} 行；
# flatten_results 的交替 user/assistant 形态是历史独立插件（human_style
# v1.x 自建向量库备选路径）的兼容读法，两者刻意不合并
# （tests/test_retrieve.py + test_style_kb_format 分别钉死各自契约）。
# ---------------------------------------------------------------------------

def sanitize_kb_name(style_name: str) -> str:
    """风格名 → 检索知识库名（非字母数字一律下划线，前缀 human_style_）。"""
    safe = "".join(c if c.isalnum() else "_" for c in style_name)
    return f"human_style_{safe}"


def build_kb_desc(style_name: str, rows: list[dict]) -> str:
    """检索知识库描述文案（内置/用户语料计数）；多处构建点共用单一事实源。"""
    builtin_cnt = sum(1 for r in rows if r.get("source") == "builtin")
    user_cnt = sum(1 for r in rows if r.get("source") == "user")
    return (
        f"人类对话风格 · 检索库 · 风格「{style_name}」"
        f" · 有效语料 内置 {builtin_cnt} + 用户 {user_cnt} = {len(rows)} 条"
        f" · 由 astrbot_plugin_wanna_be_human 自动创建，请勿手动删除；"
        f"关闭“自动创建检索知识库”或删除此库不影响风格档案"
    )


def flatten_content_rows(raw) -> list[dict]:
    """框架 kb_manager.retrieve() 返回 → 无角色 {"content"} 行列表。

    兼容 dict（{"results": [...]}）/直接 list/None；元素取
    content|chunk|text 首个非空，strip 后收录；任何异常结构 → 空列表
    （调用方静默回退纯风格注入，绝不影响回复）。
    """
    try:
        if raw is None:
            return []
        if isinstance(raw, dict):
            results = raw.get("results", [])
        elif isinstance(raw, list):
            results = raw
        else:
            return []
        rows = []
        for item in results:
            if not isinstance(item, dict):
                continue
            content = item.get("content") or item.get("chunk") or item.get("text")
            if content:
                rows.append({"content": str(content).strip()})
        return rows
    except Exception:  # noqa: BLE001
        return []


async def retrieve_section(
    kb_manager,
    *,
    kb_name: str,
    query: str,
    candidates: int,
    top_k: int,
    timeout: float,
    diversify: bool = False,
    alpha: float = 0.7,
    recent_contents=(),
    cooldown_penalty: float = 0.65,
    selected_out: list[str] | None = None,
) -> str:
    """单次底层检索 + 渲染（v4.0 Phase 4 自 main._kb_retrieve_section 下沉）。

    kb_manager 由调用方注入（duck-typed 协程 retrieve），保持本模块零
    astrbot 依赖、可用 fake 测试。语义逐字保留：
    - 正超时经 asyncio.wait_for 包裹（v3.4.5 事故同型防线：检索走
      embedding/rerank 供应商 HTTP，无超时挂起会卡死 on_llm_request 钩子）；
    - 结果经 flatten_content_rows 扁平化，空结果返回 ""；
    - 渲染委托 inject.build_example_section（延迟导入避免模块级依赖环）。
    - wait_for 超时/调用异常**不吞**，由调用方兜底（回退纯风格注入）。

    可选参数（默认值与旧行为完全一致，不改变既有调用方语义）：
    - ``diversify=True``：底层多取 ``k × FETCH_MULTIPLIER``（夹在 candidates
      以内）→ 精确去重 → ``diversify_rows`` 按 MMR + 跨轮冷却选回 k 条。
    - ``recent_contents``：当前会话近期已注入过的例句文本，命中或高度雷同时
      软降权避免连续多轮复读。
    - ``selected_out``：若传入列表，把最终选中的例句原文追加进去供调用方记冷却。
    """
    import asyncio

    from . import inject

    fetch = _resolve_fetch_count(candidates, top_k, diversify)
    result = await asyncio.wait_for(
        kb_manager.retrieve(
            query, kb_names=[kb_name], top_k_fusion=candidates, top_m_final=fetch
        ),
        timeout=timeout,
    )
    rows = dedupe_rows(flatten_content_rows(result))
    if not rows:
        return ""
    if diversify:
        rows = diversify_rows(
            rows,
            top_k,
            alpha=alpha,
            recent_contents=recent_contents,
            cooldown_penalty=cooldown_penalty,
        )
    else:
        rows = rows[: max(1, int(top_k))]
    if selected_out is not None:
        selected_out.extend(
            str(r.get("content", "")).strip()
            for r in rows
            if isinstance(r, dict) and str(r.get("content", "")).strip()
        )
    return inject.build_example_section(rows, top_k)


def extract_section_examples(section: str) -> list[str]:
    """从 build_example_section 渲染结果中提取实际注入的例句文本。

    用于检索缓存命中（未执行底层 retrieve_section）时，仍能把本轮实际注入的
    例句记入会话跨轮冷却表，防止同查询在缓存 TTL 内反复复读同一批示例。
    """
    if not section:
        return []
    out: list[str] = []
    for raw_line in str(section).splitlines():
        line = raw_line.strip()
        if line.startswith("- "):
            item = line[2:].strip()
            if item:
                out.append(item)
    return out


def flatten_results(raw) -> list[dict]:
    """把框架检索原始返回展平为语料池行列表。

    兼容：
    - {"results": [...]}（框架 kb_manager 结构）
    - [...]（直接列表）
    - None / 异常对象
    元素含 "content" 或 "chunk" 或 "text" 键则提取为行。
    """
    if raw is None:
        return []
    if isinstance(raw, dict):
        results = raw.get("results")
        if not isinstance(results, list):
            return []
        items = results
    elif isinstance(raw, list):
        items = raw
    else:
        return []
    rows = []
    for i, item in enumerate(items[:MAX_RESULTS]):
        if not isinstance(item, dict):
            continue
        content = item.get("content") or item.get("chunk") or item.get("text")
        if content:
            # 检索结果本身无说话人标记，交替标注 user/assistant 以成对展示
            role = "user" if i % 2 == 0 else "assistant"
            rows.append({"role": role, "content": str(content).strip()})
    return rows


def to_example_rows(rows: list[dict], top_k: int) -> list[dict]:
    """把展平行截断到 top_k（偶数对齐，保证 user/assistant 成对）。"""
    if not rows:
        return []
    rows = rows[: top_k * 2]
    return rows
