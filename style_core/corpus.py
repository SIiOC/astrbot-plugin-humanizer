# -*- coding: utf-8 -*-
"""多格式语料解析、去重、采样与语料池管理。

语料池文件格式（与 corpora/base.jsonl 一致）：每行一个 JSON 对象
{"role": "user"|"assistant", "content": "..."}，user/assistant 两行交替组成一个问答对。

支持导入格式（/style_import 自动识别）：
- txt  按行：每行一句
- jsonl：{"role":..., "content":...} 或 {"content":...}
- json 数组：["句1","句2"] 或 [{"content":...}] 或 [{"user":..., "assistant":...}]
- csv：含 content/text/query/response 列

不依赖 astrbot，便于单元测试。
"""

import csv
import hashlib
import io
import json
import os
import random

MIN_SENT_LEN = 2     # 导入语料的最短长度（字符）
MAX_SENT_LEN = 200   # 导入语料的最长长度（字符）


def _normalize_pair(user: str, assistant: str) -> tuple[str, str] | None:
    u = (user or "").strip()
    a = (assistant or "").strip()
    if not u or not a:
        return None
    if len(u) < MIN_SENT_LEN or len(u) > MAX_SENT_LEN:
        return None
    if len(a) < MIN_SENT_LEN or len(a) > MAX_SENT_LEN:
        return None
    return (u, a)


def parse_txt(text: str) -> list[tuple[str, str]]:
    """txt 按行：相邻两行组成问答对。"""
    lines = [ln.strip() for ln in text.splitlines() if ln.strip()]
    pairs = []
    i = 0
    while i + 1 < len(lines):
        p = _normalize_pair(lines[i], lines[i + 1])
        if p:
            pairs.append(p)
        i += 2
    return pairs


def parse_jsonl(text: str) -> list[tuple[str, str]]:
    """jsonl：逐行解析 dict。
    - {"role": "user"/"assistant", "content": "..."} 相邻交替成对
    - {"content": "..."} 相邻两行成对
    - {"user": "...", "assistant": "..."} 单行即一对
    """
    pairs = []
    # v4.3.2：三种形态各用独立缓冲，避免混排时滑窗错配产生伪对。
    role_pending: str | None = None   # role=user 待配对的内容
    content_prev: str | None = None   # 无 role 的相邻内容配对
    for line in text.splitlines():
        line = line.strip()
        if not line:
            continue
        try:
            obj = json.loads(line)
        except json.JSONDecodeError:
            continue
        if not isinstance(obj, dict):
            continue
        if "user" in obj and "assistant" in obj:
            p = _normalize_pair(obj.get("user", ""), obj.get("assistant", ""))
            if p:
                pairs.append(p)
            continue
        content = obj.get("content")
        if content is None:
            continue
        role = str(obj.get("role", "") or "")
        if role == "user":
            role_pending = content
        elif role == "assistant":
            if role_pending is not None:
                p = _normalize_pair(role_pending, content)
                if p:
                    pairs.append(p)
            role_pending = None
        elif not role:
            # 无 role 标记（仅 {"content": ...}）：相邻两行直接配对
            if content_prev is not None:
                p = _normalize_pair(content_prev, content)
                if p:
                    pairs.append(p)
                content_prev = None
            else:
                content_prev = content
        # 其它 role（system 等）忽略，不参与配对
    return pairs


def parse_json_array(text: str) -> list[tuple[str, str]]:
    """json 数组：
    - ["句1","句2",...] 相邻交替成对
    - [{"content": ...}] 相邻成对
    - [{"user":..., "assistant":...}] 单条成对
    """
    try:
        arr = json.loads(text)
    except json.JSONDecodeError:
        return []
    if not isinstance(arr, list):
        return []
    pairs = []
    prev = None
    for item in arr:
        if isinstance(item, str):
            if prev is None:
                prev = item
            else:
                p = _normalize_pair(prev, item)
                if p:
                    pairs.append(p)
                prev = None
        elif isinstance(item, dict):
            if "user" in item and "assistant" in item:
                p = _normalize_pair(item.get("user", ""), item.get("assistant", ""))
                if p:
                    pairs.append(p)
            elif "content" in item:
                content = str(item.get("content", "")).strip()
                if prev is None:
                    prev = content
                else:
                    p = _normalize_pair(prev, content)
                    if p:
                        pairs.append(p)
                    prev = None
    return pairs


def parse_csv(text: str) -> list[tuple[str, str]]:
    """csv：取 query/response 或 user/assistant 或 content/text 列。

    v4.3.1(F2)：表头按小写匹配、按**原始大小写键**取值——
    {lower: original} 映射。此前用小写列名去查 DictReader 的原始键，
    大写表头（如 Excel 导出的 "Query,Response"）全部取 None，静默导入为空。
    """
    reader = csv.DictReader(io.StringIO(text))
    if not reader.fieldnames:
        return []
    col_by_lower = {f.strip().lower(): f for f in reader.fieldnames}
    q_col = next((col_by_lower[c] for c in ("query", "user", "q") if c in col_by_lower), None)
    r_col = next((col_by_lower[c] for c in ("response", "assistant", "answer", "a") if c in col_by_lower), None)
    if q_col is None or r_col is None:
        # 退化为 content/text 列相邻成对
        c_col = next((col_by_lower[c] for c in ("content", "text") if c in col_by_lower), None)
        if c_col is None:
            return []
        rows = [row.get(c_col, "") for row in reader]
        pairs = []
        i = 0
        while i + 1 < len(rows):
            p = _normalize_pair(rows[i], rows[i + 1])
            if p:
                pairs.append(p)
            i += 2
        return pairs
    pairs = []
    for row in reader:
        p = _normalize_pair(row.get(q_col, ""), row.get(r_col, ""))
        if p:
            pairs.append(p)
    return pairs


def parse_corpus_text(text: str, filename: str = "") -> list[tuple[str, str]]:
    """按内容自动识别格式并解析。filename 可辅助判断扩展名。

    返回问答对列表 [(user, assistant), ...]。
    """
    name = (filename or "").lower()
    stripped = text.strip()
    if not stripped:
        return []
    if name.endswith(".csv"):
        return parse_csv(text)
    if name.endswith(".jsonl"):
        return parse_jsonl(text)
    if name.endswith(".json"):
        return parse_json_array(stripped)
    if name.endswith(".txt"):
        return parse_txt(text)
    # 无扩展名：启发式
    if stripped.startswith("["):
        arr = parse_json_array(stripped)
        if arr:
            return arr
    if "\t" in stripped or "," in stripped:
        csv_pairs = parse_csv(text)
        if csv_pairs:
            return csv_pairs
    jsonl_pairs = parse_jsonl(text)
    if jsonl_pairs:
        return jsonl_pairs
    return parse_txt(text)


# ---------------------------------------------------------------- 语料池管理 --

def pair_key(user: str, assistant: str) -> str:
    return hashlib.md5((user + "\u0001" + assistant).encode("utf-8")).hexdigest()


def read_pool(path: str) -> list[dict]:
    """读取语料池文件（role/content 交替行）。文件不存在/损坏/被锁返回空列表。

    v2.8.1：open() 与逐行迭代包 try——Windows 杀毒/云同步短暂锁文件抛
    PermissionError、非原子写崩溃残留半文件抛 UnicodeDecodeError 时，
    当作空池返回（读取失败不抛，避免页面"语料读取失败"）。损坏文件保留
    原位不删除（避免误删用户数据）。
    """
    rows = []
    if not os.path.exists(path):
        return rows
    try:
        with open(path, "r", encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if not line:
                    continue
                try:
                    obj = json.loads(line)
                except json.JSONDecodeError:
                    continue
                if isinstance(obj, dict) and "content" in obj:
                    rows.append(obj)
    except (OSError, UnicodeDecodeError):
        return []
    return rows


def write_pool(path: str, rows: list[dict]) -> None:
    """把语料池行写回文件（v2.8.1 改原子写：temp + os.replace）。

    与 proactive_state/stats 的原子写同模式——避免崩溃/杀毒扫描时留下
    半截文件，导致下次 read_pool 读到损坏内容。
    """
    os.makedirs(os.path.dirname(path), exist_ok=True)
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        for row in rows:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
    os.replace(tmp, path)


def append_pairs_to_pool(path: str, pairs: list[tuple[str, str]]) -> int:
    """把新问答对追加进语料池，按内容哈希去重。

    返回实际新增的问答对数。
    """
    existing = read_pool(path)
    seen = set()
    for row in existing:
        u = row.get("content", "") if row.get("role") == "user" else ""
        # 用相邻配对重建 key 太绕，直接对 content 去重（user/assistant 各自去重）
        seen.add(hashlib.md5(row.get("content", "").encode("utf-8")).hexdigest())
    added = 0
    new_rows = []
    for u, a in pairs:
        ku = hashlib.md5(u.encode("utf-8")).hexdigest()
        ka = hashlib.md5(a.encode("utf-8")).hexdigest()
        if ku in seen and ka in seen:
            continue
        new_rows.append({"role": "user", "content": u})
        new_rows.append({"role": "assistant", "content": a})
        seen.add(ku)
        seen.add(ka)
        added += 1
    if added:
        write_pool(path, existing + new_rows)
    return added


def append_learned_pairs(path: str, pairs: list[tuple[str, str]]) -> int:
    """追加「从聊天记录学到的」问答对：按**用户文本**去重，避免重学。

    与 append_pairs_to_pool 的区别：后者要求 user/assistant 都重复才跳过；
    学习场景里助手回复可能不同，但用户这句话已经存在时不应重复入池。
    """
    existing = read_pool(path)
    seen_user = set()
    for row in existing:
        if row.get("role") == "user":
            content = str(row.get("content", "") or "")
            if content:
                seen_user.add(hashlib.md5(content.encode("utf-8")).hexdigest())
    added = 0
    new_rows: list[dict] = []
    for user, assistant in pairs:
        key = hashlib.md5(user.encode("utf-8")).hexdigest()
        if key in seen_user:
            continue
        new_rows.append({"role": "user", "content": user})
        new_rows.append({"role": "assistant", "content": assistant})
        seen_user.add(key)
        added += 1
    if added:
        write_pool(path, existing + new_rows)
    return added


def sample_pool(rows: list[dict], n: int, seed: int = 42) -> list[dict]:
    """从语料池行中采样 n 行（按内容随机抽样）。rows 为空返回空列表。"""
    if not rows:
        return []
    rng = random.Random(seed)
    n = min(n, len(rows))
    return rng.sample(rows, n)


def merge_pool_rows(*row_lists) -> list[dict]:
    """合并多个语料池行列表，按 content 哈希跨池去重（先到者保留）。

    用于把内置 base 池与用户导入池合并成「有效语料」。
    None/空列表视为无内容。
    """
    seen = set()
    merged = []
    for rows in row_lists:
        if not rows:
            continue
        for row in rows:
            if not isinstance(row, dict):
                continue
            content = str(row.get("content", "") or "")
            if not content:
                continue
            key = hashlib.md5(content.encode("utf-8")).hexdigest()
            if key in seen:
                continue
            seen.add(key)
            merged.append(row)
    return merged


def _user_side_rows(rows) -> list[dict]:
    """只保留「用户侧」语料行（role 缺失/空视为用户侧，兼容纯 content 池）。

    v4.3.9（R8-D）：风格提炼学的是**这个人怎么说话**，助手台词不属于被模仿
    对象。实测 live 池 user_corpus.jsonl 2210 行 = 1105 user + 1105 assistant，
    `sample_merged(base, user, 100)` 采出 51 user + 49 assistant——将近一半
    提炼样本不是用户本人说的，正是档案里混入"助手腔"句式的来源之一。
    """
    out: list[dict] = []
    for row in rows or []:
        if not isinstance(row, dict):
            continue
        role = str(row.get("role", "") or "").strip().lower()
        if not role or role in ("user", "human"):
            out.append(row)
    return out


def sample_merged(base_rows: list[dict], user_rows: list[dict], n_lines: int,
                  seed: int = 42) -> list[dict]:
    """从「有效语料」（base + 用户导入）采样，用户语料优先。

    规则：
    - 用户语料够 n_lines 则全部从用户语料采样
    - 不够则用户语料全采，不足部分从 base 补足
    n_lines 为行数（自动取偶数，保证 user/assistant 成对）。

    v4.3.9（R8-D）：采样前先过滤到用户侧行（见 ``_user_side_rows``）。调用方
    按「1 行 = 1 句」把 content 送进提炼提示词，因此过滤后行数不变、句子数
    不变，只是把助手台词换成了同等数量的用户原话——提炼对象与被模仿对象
    对齐。某一路池子全是助手行时保留原样（宁可用也别空转）。
    """
    if n_lines <= 0:
        return []
    n_lines = n_lines if n_lines % 2 == 0 else n_lines - 1
    if n_lines <= 0:
        return []
    rng = random.Random(seed)
    user_rows = _user_side_rows(user_rows) or list(user_rows or [])
    base_rows = _user_side_rows(base_rows) or list(base_rows or [])
    rng.shuffle(user_rows)
    picked = user_rows[:n_lines]
    need = n_lines - len(picked)
    if need > 0 and base_rows:
        base_rows = list(base_rows)
        rng.shuffle(base_rows)
        picked.extend(base_rows[:need])
    return picked


def pool_stats(path: str) -> dict:
    """语料池统计：总行数、问答对数、空池判定。"""
    rows = read_pool(path)
    return {
        "lines": len(rows),
        "pairs": len(rows) // 2,
        "empty": len(rows) == 0,
    }


def new_files(files: list, imported: list) -> list[str]:
    """返回配置中尚未导入过的文件（相对路径）列表。

    用于检测用户在配置界面新上传的语料文件：只有新增的文件才触发导入/提炼。
    """
    imported_set = set(imported or [])
    result = []
    for f in files or []:
        if isinstance(f, str) and f not in imported_set:
            result.append(f)
    return result

