# -*- coding: utf-8 -*-
"""
Humanizer 插件页面（Plugin Pages）后端薄封装。

通过 AstrBot 的 register_web_api 机制注册一组端点，供
pages/humanizer-console/ 前端（Vue3+Vite 构建产物）调用。
复用 main.py 已有方法与纯函数（style_core/*、humanizer_core/*），
不引入新业务逻辑。

端点：
- 配置：GET /config、POST /config/save
- 状态：GET /status
- 风格：GET /styles、POST /styles/use、POST /styles/build、
         POST /styles/correct、POST /styles/import-colleague
- 语料：GET /corpus、POST /corpus/import
- 主动聊天：GET /proactive
- 模型：GET /models、POST /models/set-rewrite
- 记录：GET /sessions、GET /sessions/history
- 统计：GET /stats

版本守卫：register_web_api 是 v4.24.2 引入的 Plugin Pages API；在旧版本
（Humanizer 声明兼容 >=4.5.7）上静默跳过注册，页面不加载，插件其余功能不受影响。
"""

from __future__ import annotations

import math
import os
from typing import TYPE_CHECKING, Any

if TYPE_CHECKING:  # noqa: F401 —— 仅供类型标注
    from astrbot.api.star import Context  # noqa: F401

PLUGIN_NAME = "astrbot_plugin_wanna_be_human"
_PAGE_PREFIX = f"/{PLUGIN_NAME}"

# 主动消息历史写回时使用的合成用户消息（main._save_proactive_history 写入）。
# v4.1.9：回看解析按**完整合成句**判定，不再「以 [主动消息] 开头即算」——
# 否则用户自己发一条同前缀的普通消息也会被误标为插件主动消息。
_PROACTIVE_HISTORY_MARKER = "[主动消息] 请自然地延续对话。"


# v2.9.4：路由表改为「方法名」规格（模块级常量，可被测试直接校验完整性）。
# 曾发生的事故：方法以绑定形式写在函数局部列表里，某次编辑错位使类缺失
# get_stats 属性 → 注册循环 AttributeError 被吞 → 全部路由丢失、页面 404。
ROUTE_SPECS: tuple[tuple[str, str, list[str], str], ...] = (
    ("config", "get_config", ["GET"], "读取配置"),
    ("config/save", "save_config", ["POST"], "保存配置"),
    ("status", "get_status", ["GET"], "运行时状态"),
    ("styles", "list_styles", ["GET"], "风格档案列表"),
    ("styles/use", "use_style", ["POST"], "切换风格"),
    # v4.0.3：styles/build 前端零调用（控制台走 styles/generate 与
    # config/save），保留作兼容入口，勿再复制实现；
    # styles/import-colleague 已撤——与 generate_style 的 colleague 分支
    # 逐行重复，v2.9.4 的 await/解包三重修复被迫改两遍。
    ("styles/build", "build_style", ["POST"], "提炼风格（兼容入口）"),
    ("styles/generate", "generate_style", ["POST"], "生成风格档案"),
    ("styles/correct", "correct_style", ["POST"], "记录纠错"),
    ("corpus", "get_corpus", ["GET"], "语料统计"),
    ("corpus/import", "import_corpus", ["POST"], "导入语料文本"),
    ("corpus/upload", "upload_corpus", ["POST"], "上传语料文件"),
    ("proactive", "get_proactive", ["GET"], "主动聊天状态"),
    # R8-F 对账：models 是**前端零调用**的兼容端点（8 个视图里没有任何
    # apiGet('models')）。v4.1.0 移除 LLM 深度改写后唯一消费方已不存在，
    # 响应的 current 字段恒为空串（见 list_models）。保留仅为不破坏旧调用方，
    # 不要再给它加功能；下个 minor 可考虑移除。
    ("models", "list_models", ["GET"], "模型列表"),
    ("sessions", "list_sessions", ["GET"], "会话列表"),
    ("sessions/history", "get_session_history", ["GET"], "会话消息流"),
    ("stats", "get_stats", ["GET"], "统计"),
    ("stats/reset", "reset_stats", ["POST"], "重置统计计数"),
    ("dashboard", "get_dashboard", ["GET"], "总览仪表盘数据"),
    ("rules", "get_rules", ["GET"], "真人感规则列表"),
    ("rules/save", "post_rules", ["POST"], "规则增删改"),
    ("growth/state", "get_growth_state", ["GET"], "成长档案概览"),
    ("growth/events", "get_growth_events", ["GET"], "成长记录元数据"),
    ("growth/diary", "get_growth_diary", ["GET"], "成长日记（事实版）"),
)


def register_web_routes(context: "Context", plugin) -> None:
    """注册所有页面 API 路由（有 register_web_api 才注册，旧版本静默跳过）。"""
    if not hasattr(context, "register_web_api"):
        return
    api = HumanizerWebAPI(plugin)
    registered = 0
    for suffix, attr, methods, description in ROUTE_SPECS:
        handler = getattr(api, attr, None)
        if not callable(handler):
            # 类缺方法的编辑错位事故必须在此暴露，而不是静默丢掉整批路由
            _log_error(f"端点 {attr} 缺失于 HumanizerWebAPI，/…/{suffix} 未注册")
            continue
        try:
            context.register_web_api(
                f"{_PAGE_PREFIX}/{suffix}", handler, methods, description
            )
            registered += 1
        except Exception as e:  # noqa: BLE001
            _log_error(f"端点 {_PAGE_PREFIX}/{suffix} 注册失败: {e}")
    total = len(ROUTE_SPECS)
    if registered == total:
        _log_info(f"插件控制台 Web API 已注册 {registered}/{total} 个端点")
    else:
        _log_error(f"插件控制台 Web API 仅注册 {registered}/{total} 个端点（有缺失！）")


def _validate_config_value(item: dict, value: Any) -> str | None:
    """按 _conf_schema.json 的单键元信息校验一个待写入值（v4.7.0）。

    返回 None 表示通过，否则返回中文原因。校验类型/枚举，并对声明了
    ``min``/``max`` 的数值键做范围校验（v4.9.0 起 growth 组依赖它）。
    """
    if value is None:
        return "不允许为空值"
    schema_type = str((item or {}).get("type") or "").strip().lower()
    if schema_type == "bool":
        if not isinstance(value, bool):
            return "需要布尔值（true/false）"
    elif schema_type == "int":
        if isinstance(value, bool) or not isinstance(value, int):
            return "需要整数"
    elif schema_type == "float":
        if isinstance(value, bool) or not isinstance(value, (int, float)):
            return "需要数字"
        if not math.isfinite(float(value)):
            return "数字必须是有限值"
    elif schema_type == "file":
        # R8-F（v4.3.8 后）：``file`` 类型的语义是「文件路径」，AstrBot 官方配置面板把它
        # 解析成字符串，但本插件 style.custom_corpus_files 的默认值是**列表**
        # （_conf_schema.json:95-97）。旧实现把 file 归到 string 分支，于是同一个
        # 键在官方面板是列表、在控制台校验器是字符串，直接调用本接口保存列表
        # 必被判「需要字符串」。这里两种形态都接受，列表项必须是字符串。
        if isinstance(value, str):
            pass
        elif isinstance(value, list):
            if not all(isinstance(v, str) for v in value):
                return "文件路径列表项必须都是字符串"
        else:
            return "需要文件路径字符串或文件路径列表"
    elif schema_type in ("string", "text"):
        if not isinstance(value, str):
            return "需要字符串"
    elif schema_type == "list":
        if not isinstance(value, list):
            return "需要列表"
        if not all(isinstance(v, str) for v in value):
            return "列表项必须都是字符串"
    if schema_type in ("int", "float"):
        lower, upper = (item or {}).get("min"), (item or {}).get("max")
        if lower is not None and value < lower:
            return f"不得小于 {lower}"
        if upper is not None and value > upper:
            return f"不得大于 {upper}"
    options = (item or {}).get("options")
    if options:
        allowed = []
        for opt in options:
            if isinstance(opt, dict):
                allowed.append(opt.get("value"))
            else:
                allowed.append(opt)
        if value not in allowed:
            return "不在可选范围内"
    return None


def _validate_config_updates(plugin, updates: dict[str, dict]) -> tuple[dict[str, dict], dict[str, str], list[str]]:
    """校验控制台提交的配置更新（v4.7.0）。

    返回 (accepted, errors, ignored)：
    - accepted：通过校验且有实际变化的 {group: {key: value}}
    - errors：{group.key: 原因}，任一错误时调用方应整体拒绝保存
    - ignored：未知键（不在当前配置中）清单，仅报告不写入
    """
    schema = _load_config_schema()
    accepted: dict[str, dict] = {}
    errors: dict[str, str] = {}
    ignored: list[str] = []
    for group, values in updates.items():
        if not isinstance(values, dict):
            continue
        current = plugin.config.get(group)
        if not isinstance(current, dict):
            current = {}
        schema_items = ((schema.get(group) or {}).get("items")) or {}
        kept: dict[str, Any] = {}
        for key, value in values.items():
            if key not in current:
                ignored.append(f"{group}.{key}")
                continue
            old = current[key]
            # 未变化的值不校验也不写入：兼容历史配置里可能存在的旧类型，
            # 避免「只改 A 项却因为 B 项历史值不合规导致整次保存失败」。
            if type(value) is type(old) and value == old:
                continue
            reason = _validate_config_value(schema_items.get(key) or {}, value)
            if reason:
                errors[f"{group}.{key}"] = reason
            else:
                kept[key] = value
        if kept:
            accepted[group] = kept
    return accepted, errors, ignored


def _apply_config_updates(plugin, updates: dict[str, dict]) -> dict[str, dict]:
    """把控制台提交的配置合并进内存，返回回滚快照（v4.1.9）。

    只合并**已存在**的键（不接受任意新键，避免脏数据）；分组缺失时兜底创建。
    快照保存每个受影响分组的原键值副本，供落盘失败时整体回滚。
    """
    backup: dict[str, dict] = {}
    for group, values in updates.items():
        current = plugin.config.get(group)
        if not isinstance(current, dict):
            current = {}
            plugin.config[group] = current
        backup[group] = dict(current)
        for key, value in values.items():
            if key in current:
                current[key] = value
    return backup


def _rollback_config(plugin, backup: dict[str, dict]) -> None:
    """按快照就地复原内存配置（v4.1.9，保持 dict 引用不变）。"""
    for group, snapshot in backup.items():
        current = plugin.config.get(group)
        if isinstance(current, dict):
            current.clear()
            current.update(snapshot)
        else:
            plugin.config[group] = dict(snapshot)


# ----------------------------------------------------------------------
# 请求参数契约（R8-F（v4.3.8 后）：同一参数在命令侧/Web 侧、以及四条风格
# 写路由之间的校验口径必须一致——不一致会造成「控制台拦住、命令放行」或
# 「写盘成功但读取校验永远失败」）
# ----------------------------------------------------------------------
#: 风格档案名上限，与 `style_core.profiles.validate_profile` 的 1-32 对齐。
_STYLE_NAME_MAX = 32


def _style_name_error(name: str) -> str:
    """校验风格名；返回空串表示通过。

    超限名必须**在入口**拦住：``save_profile_file`` 不校验名字，落盘后
    ``load_profile_file`` 会 ``validate_profile`` 失败返回 None，档案对
    ``list_profiles`` 永久隐身（静默失踪，用户只看到「生成成功」）。
    """
    if not (1 <= len(name) <= _STYLE_NAME_MAX):
        return f"风格名需 1-{_STYLE_NAME_MAX} 个字符"
    return ""


def _parse_int_query(
    raw: Any, *, default: int, minimum: int, maximum: int
) -> tuple[int | None, str]:
    """解析整数型 query 参数，返回 ``(值, 错误文案)``。

    只接受字符串（框架 query 恒为 str）——直接调用接口传 JSON 数字一律拒绝，
    避免「类型宽松解析」掩盖前端回归。``default`` 仅在参数缺省时生效
    （缺省 = 空串）。
    """
    if raw is None or raw == "":
        return default, ""
    if not isinstance(raw, str):
        return None, "参数须为整数"
    try:
        value = int(raw.strip())
    except (TypeError, ValueError):
        return None, "参数须为整数"
    if not minimum <= value <= maximum:
        return None, f"须为 {minimum} 至 {maximum} 的整数"
    return value, ""


def _parse_growth_scope(query: Any, *, required: bool) -> tuple[str, str]:
    """成长档案 scope 参数契约（growth/state、growth/events、growth/diary 共用）。

    返回 ``(scope, 错误文案)``，错误文案非空即 400。三条路由**必须**用同一套
    规则，否则「同一个 scope 值在一条路由合法、在另一条非法」：

    - ``required=False``（growth/state）：空 scope 合法，语义是**跨会话概览**；
      响应里用 ``view`` 字段显式区分 ``overview`` / ``scope``，调用方不必再靠
      「参数有没有出现」猜语义。
    - ``required=True``（growth/events、growth/diary）：这批数据只能属于某个
      具体会话，空 scope 不得返回「看起来正常的空结果」。

    非空值必须是 64 位小写十六进制（sha256），原文（umo / 账号）永不入库。
    """
    from humanizer_core.growth_engine import is_scope_id

    try:
        raw = query.get("scope", "") or ""
    except Exception:  # noqa: BLE001 —— 宿主 query 对象异常按缺省处理
        raw = ""
    if not isinstance(raw, str):
        return "", "成长档案标识无效"
    scope = raw.strip()
    if not scope:
        if required:
            return "", "需要有效的成长档案标识"
        return "", ""
    if not is_scope_id(scope):
        return "", "成长档案标识无效"
    return scope, ""


def _growth_service_error(context: str, exc: Exception) -> Any:
    """成长路由异常 → 状态码分层（R8-F）。

    服务层 ``ValueError`` 表示**入参不合法**（例如 ``events()`` 的 limit 越界），
    此前被 ``except Exception`` 一并报成 503「服务不可用」，误导排障方向；现在
    400 与 503 分开。异常详情仍只进服务端日志，不进响应体。
    """
    from astrbot.api.web import json_response

    if isinstance(exc, ValueError):
        _log_warn(f"{context}: {exc}")
        return json_response(
            {"ok": False, "error": f"{context}：参数不合法"}, status_code=400
        )
    return _server_error(context, exc, status_code=503)


class HumanizerWebAPI:
    """页面数据接口。复用插件实例的配置与业务方法，不持有独立状态。"""

    def __init__(self, plugin) -> None:
        self.plugin = plugin

    # ------------------------------------------------------------------
    # 配置
    # ------------------------------------------------------------------
    async def get_config(self) -> Any:
        from astrbot.api.web import json_response

        # 分组清单以 _conf_schema.json 为单一事实源（v3.2.0 审查修复：
        # 旧硬编码四组缺 time/debounce，导致控制台「时间流动」「消息防抖」
        # 页签读不到配置、保存也被丢弃）。
        groups = _schema_group_names()
        # v2.8.1：包 try——config 文件损坏/加载失败时返回空配置而非 500。
        # v4.1.9：必须显式标记降级（degraded/error）。否则控制台把「读取失败」
        # 显示成「全部为空/未启用」，与真实状态无法区分（用户会误判配置丢了）。
        degraded = False
        error = ""
        try:
            config = self.plugin.config
            result = {
                g: (dict(config.get(g, {})) if isinstance(config.get(g), dict) else {})
                for g in groups
            }
        except Exception as e:  # noqa: BLE001
            result = {g: {} for g in groups}
            degraded = True
            # v4.3.1(S7)：异常详情只进日志，不进响应
            _log_warn(f"配置读取失败: {e}")
            error = "配置读取失败，请稍后重试（详情见服务端日志）"
        # v2.9：附带 _conf_schema.json 的 description/hint（前端用于中文 label 与提示）
        meta = _load_config_schema()
        # v2.9.4.1：动态选项枚举——控制台配置页据此渲染下拉
        #（嵌入提供商 / 模型列表 / 风格档案名）
        try:
            options = await _collect_dynamic_options(self.plugin)
        except Exception as e:  # noqa: BLE001
            options = {}
            degraded = True
            # v4.3.1(S7)：异常详情只进日志，不进响应
            _log_warn(f"配置选项枚举失败: {e}")
            error = error or "配置选项枚举失败，请稍后重试（详情见服务端日志）"
        payload: dict[str, Any] = {
            "ok": True,
            "config": result,
            "schema_meta": meta,
            "options": options,
        }
        if degraded:
            payload["degraded"] = True
            payload["error"] = error
        return json_response(payload)

    async def save_config(self) -> Any:
        from astrbot.api.web import json_response, request

        try:
            payload = await request.json() or {}
        except Exception:  # noqa: BLE001
            return json_response({"ok": False, "error": "请求体不是有效 JSON"}, status_code=400)
        # v4.3.2（P3）：truthy 非对象 JSON（数组/字符串/数字）此前在 payload.get
        # 抛未捕获 AttributeError→500；补守卫返回 400（对齐 post_rules）。
        if not isinstance(payload, dict):
            return json_response({"ok": False, "error": "请求体必须是 JSON 对象"}, status_code=400)
        groups = _schema_group_names()
        updates = {g: payload.get(g) for g in groups if isinstance(payload.get(g), dict)}
        if not updates:
            return json_response({"ok": False, "error": "没有可保存的配置分组"}, status_code=400)
        # v4.7.0：服务端按 _conf_schema.json 做类型/枚举校验，拒绝非法值。
        # 前端导入已经校验过一遍，这里防的是直接调用接口或前端回归。
        accepted, errors, ignored = _validate_config_updates(self.plugin, updates)
        if errors:
            return json_response(
                {
                    "ok": False,
                    "error": f"{len(errors)} 项配置类型不合法，未保存任何改动",
                    "errors": errors,
                    "ignored": ignored,
                },
                status_code=400,
            )
        if not accepted:
            return json_response({"ok": True, "saved": [], "ignored": ignored})
        # v4.1.9：先应用但保留回滚快照，落盘全部失败时复原内存，避免出现
        # 「控制台提示保存失败，但本进程内配置已生效、刷新又看到新值」的漂移。
        backup = _apply_config_updates(self.plugin, accepted)
        try:
            await self.plugin.config.save_config_async()
        except Exception:  # noqa: BLE001
            try:
                self.plugin.config.save_config()
            except Exception:  # noqa: BLE001
                _rollback_config(self.plugin, backup)
                return json_response(
                    {"ok": False, "error": "配置保存失败（内存修改已回滚）"},
                    status_code=500,
                )
        return json_response({"ok": True, "saved": list(accepted), "ignored": ignored})

    # ------------------------------------------------------------------
    # 状态
    # ------------------------------------------------------------------
    async def get_status(self) -> Any:
        from astrbot.api.web import json_response

        # v4.0 Phase 5：状态字段改由插件公开只读快照提供（v4.1.0 起为
        # web_status，接替随改写链下线的 web_read_model），不再直接读取
        # _h/_p/_cfg/_life/_next_trigger_ts 等私有成员。
        # 容错契约与旧实现一致：任何异常都降级为可用的 status（仍 ok:True），
        # 不把控制台状态页打成 500（旧实现的 _list_profiles 分支即此语义）。
        try:
            status = dict(self.plugin.web_status())
        except Exception as e:  # noqa: BLE001
            # v4.1.9：显式 degraded——前端据此显示错误条，而不是把失败渲染成
            # 「风格 0 个 / 主动关 / 生活关」等看似正常的空状态。
            # v4.3.1(S7)：异常详情只进日志，不进响应。
            _log_warn(f"状态读取失败: {e}")
            status = {"styles": [], "degraded": True}
            status["error"] = "状态读取失败，请稍后重试（详情见服务端日志）"
        else:
            # R8-F：`main.web_status()` 的降级分支把真实异常记在 **debug** 级别
            # （main.py 的 web_status 里 `except Exception: logger.debug(...)`），
            # 而落盘日志按 INFO 过滤——实测 live 日志 8.8MB / 14768 行里
            # [DEBUG] 行数为 0，用户按响应里的「详情见插件日志」去翻什么也看不到。
            # 这里在 Web 层补一条 warning，把「降级发生了」至少留一行，不依赖
            # 插件侧日志级别。
            if status.get("degraded"):
                _log_warn(
                    "状态快照降级（web_status 内部异常，详情需插件侧 warning）："
                    f"{status.get('error') or '未提供原因'}"
                )
        return json_response({"ok": True, "status": status})

    # ------------------------------------------------------------------
    # 风格管理
    # ------------------------------------------------------------------
    async def list_styles(self) -> Any:
        from astrbot.api.web import json_response

        try:
            profiles = _list_profiles(self.plugin)
            current = self.plugin.web_active_style()
        except Exception as e:  # noqa: BLE001
            return _server_error("风格读取失败", e)  # v4.3.1(S7)
        return json_response({"ok": True, "styles": profiles, "current": current})

    async def use_style(self) -> Any:
        from astrbot.api.web import json_response, request

        try:
            payload = await request.json() or {}
        except Exception:  # noqa: BLE001
            return json_response({"ok": False, "error": "请求体不是有效 JSON"}, status_code=400)
        # v4.3.2（P3）：truthy 非对象 JSON（数组/字符串/数字）此前在 payload.get
        # 抛未捕获 AttributeError→500；补守卫返回 400（对齐 post_rules）。
        if not isinstance(payload, dict):
            return json_response({"ok": False, "error": "请求体必须是 JSON 对象"}, status_code=400)
        name = str(payload.get("name") or "").strip()
        # 与档案校验（1-32 字）对齐——超限名会导致写盘成功但读取校验永远失败
        name_error = _style_name_error(name)
        if name_error:
            return json_response({"ok": False, "error": name_error}, status_code=400)
        try:
            from style_core.profiles import find_profile

            if find_profile(self.plugin.web_styles_dir(), name) is None:
                return json_response({"ok": False, "error": f"风格 {name!r} 不存在"}, status_code=404)
            self.plugin.web_set_active_style(name)
            await self.plugin.config.save_config_async()
        except Exception as e:  # noqa: BLE001
            return _server_error("切换失败", e)  # v4.3.1(S7)
        return json_response({"ok": True, "name": name})

    async def build_style(self) -> Any:
        """从有效语料提炼风格（LLM 调用，受 _building 单飞锁保护）。"""
        from astrbot.api.web import json_response, request

        try:
            payload = await request.json() or {}
        except Exception:  # noqa: BLE001
            return json_response({"ok": False, "error": "请求体不是有效 JSON"}, status_code=400)
        # v4.3.2（P3）：truthy 非对象 JSON（数组/字符串/数字）此前在 payload.get
        # 抛未捕获 AttributeError→500；补守卫返回 400（对齐 post_rules）。
        if not isinstance(payload, dict):
            return json_response({"ok": False, "error": "请求体必须是 JSON 对象"}, status_code=400)
        name = str(payload.get("name") or "").strip()
        # 与档案校验（1-32 字）对齐——超限名会导致写盘成功但读取校验永远失败
        name_error = _style_name_error(name)
        if name_error:
            return json_response({"ok": False, "error": name_error}, status_code=400)
        try:
            if self.plugin.web_building():
                return json_response({"ok": False, "error": "已有提炼任务进行中，请稍候"}, status_code=409)
            await self.plugin.web_build_profile(name, 50)
            # _build_profile 的失败路径（语料不足/LLM 失败等）不抛异常，
            # 必须校验产物确实生成，避免"假成功"
            from style_core.profiles import find_profile

            if find_profile(self.plugin.web_styles_dir(), name) is None:
                return json_response(
                    {"ok": False, "error": f"提炼未产出档案（常见原因：有效语料不足 4 句，或 LLM 调用失败），「{name}」未生成"},
                    status_code=500,
                )
        except Exception as e:  # noqa: BLE001
            return _server_error("提炼失败", e)  # v4.3.1(S7)
        return json_response({"ok": True, "name": name})

    async def correct_style(self) -> Any:
        """记录纠错（纯规则解析追加"TA 绝不会这样说"，无需 LLM）。"""
        from astrbot.api.web import json_response, request

        try:
            payload = await request.json() or {}
        except Exception:  # noqa: BLE001
            return json_response({"ok": False, "error": "请求体不是有效 JSON"}, status_code=400)
        # v4.3.2（P3）：truthy 非对象 JSON（数组/字符串/数字）此前在 payload.get
        # 抛未捕获 AttributeError→500；补守卫返回 400（对齐 post_rules）。
        if not isinstance(payload, dict):
            return json_response({"ok": False, "error": "请求体必须是 JSON 对象"}, status_code=400)
        name = str(payload.get("name") or "").strip()
        body = str(payload.get("body") or "").strip()
        name_error = _style_name_error(name)
        if name_error:
            return json_response({"ok": False, "error": name_error}, status_code=400)
        if not body:
            return json_response({"ok": False, "error": "缺少纠错内容"}, status_code=400)
        try:
            from style_core.profiles import add_correction, find_profile, save_profile_file

            profile = find_profile(self.plugin.web_styles_dir(), name)
            if profile is None:
                return json_response({"ok": False, "error": f"风格 {name!r} 不存在"}, status_code=404)
            # 解析 "场景：错误 → 正确"
            if "→" not in body and "->" not in body:
                return json_response({"ok": False, "error": "格式应为：场景：错误说法 → 正确说法"}, status_code=400)
            arrow = "→" if "→" in body else "->"
            scene_part, _, fix_part = body.partition(arrow)
            scene, _, wrong = scene_part.partition("：")
            # 半角冒号回退：仅当全角分隔未取到 wrong 时尝试（此前条件写反恒不生效）
            if not wrong and ":" in scene_part:
                scene, _, wrong = scene_part.partition(":")
            wrong = wrong.strip()
            correct = fix_part.strip()
            if not scene.strip() or not wrong or not correct:
                return json_response({"ok": False, "error": "场景/错误说法/正确说法不能为空"}, status_code=400)
            # v4.3.1(S1)：add_correction 恒返回 (profile, err) 元组，必须解包——
            # 此前直接把 tuple 传给 save_profile_file 导致控制台纠错恒 500。
            # err 非空（含「纠错已满」）返回 400 带原因；成功才落盘。
            new_profile, err = add_correction(profile, scene.strip(), wrong, correct)
            if err:
                return json_response({"ok": False, "error": err}, status_code=400)
            save_profile_file(self.plugin.web_styles_dir(), new_profile)
        except Exception as e:  # noqa: BLE001
            return _server_error("纠错失败", e)
        return json_response({"ok": True})

    async def generate_style(self) -> Any:
        """统一「生成风格档案」入口（v2.9）：数据来源二选一。

        - source=corpus：从有效语料池采样 + LLM 提炼（原「提炼新风格」）
        - source=colleague：解析 colleague 人格文本 + LLM 转换（原「导入 colleague 人格」）

        两分支共用同一 LLM 调用链（_call_llm_for_profile + 保存/启用/统计/schema 刷新）。
        """
        from astrbot.api.web import json_response, request

        try:
            payload = await request.json() or {}
        except Exception:  # noqa: BLE001
            return json_response({"ok": False, "error": "请求体不是有效 JSON"}, status_code=400)
        # v4.3.2（P3）：truthy 非对象 JSON（数组/字符串/数字）此前在 payload.get
        # 抛未捕获 AttributeError→500；补守卫返回 400（对齐 post_rules）。
        if not isinstance(payload, dict):
            return json_response({"ok": False, "error": "请求体必须是 JSON 对象"}, status_code=400)
        name = str(payload.get("name") or "").strip()
        source = str(payload.get("source") or "corpus").strip()
        body = str(payload.get("body") or "").strip()
        # R8-F：这条路由会**新建档案并落盘**，此前只校验非空、不校验长度，
        # 33 字以上的名字能写进 styles/ 却永远读不回来（list_profiles 静默跳过）。
        # 与 use_style / build_style 统一走同一校验函数。
        name_error = _style_name_error(name)
        if name_error:
            return json_response({"ok": False, "error": name_error}, status_code=400)
        if source not in ("corpus", "colleague"):
            return json_response({"ok": False, "error": f"未知数据来源: {source}"}, status_code=400)
        try:
            if self.plugin.web_building():
                return json_response({"ok": False, "error": "已有生成任务进行中，请稍候"}, status_code=409)

            from style_core.profiles import normalize_profile, save_profile_file

            if source == "corpus":
                # 语料池提炼：采样有效语料 → build_extract_prompt → LLM
                from style_core.corpus import read_pool, sample_merged
                from style_core.extract_prompt import build_extract_prompt

                base = read_pool(os.path.join(self.plugin.web_corpora_dir(), "base.jsonl"))
                user = read_pool(self.plugin.web_user_corpus_path())
                sampled = sample_merged(base, user, 100)
                sentences = [r.get("content", "") for r in sampled if r.get("content", "").strip()]
                if len(sentences) < 4:
                    return json_response(
                        {"ok": False, "error": "有效语料太少了（不足 4 句），请先在「语料」页导入一些对话。"},
                        status_code=400,
                    )
                prompt = build_extract_prompt(sentences)
            else:
                # colleague 人格导入：解析输入 → build_colleague_import_prompt → LLM
                if not body:
                    return json_response(
                        {"ok": False, "error": "colleague 来源需要粘贴 persona.md/meta.json 文本或填写路径"},
                        status_code=400,
                    )
                from style_core.colleague_import import build_colleague_import_prompt, parse_colleague_meta

                # v2.9.4 审查修复：await + 正确解包顺序 (persona_text, meta_text)
                persona_text, meta_text = await self.plugin._load_colleague_input(body)
                if not persona_text and not meta_text:
                    return json_response(
                        {"ok": False, "error": "未能读取到有效输入（需 persona.md/meta.json 文本或路径）"},
                        status_code=400,
                    )
                prompt = build_colleague_import_prompt(parse_colleague_meta(meta_text), persona_text)

            result = await self.plugin._call_llm_for_profile(prompt, reply_to=None)
            if not result:
                return json_response({"ok": False, "error": "LLM 生成无结果"}, status_code=500)
            # _call_llm_for_profile 返回的已是解析+校验过的 dict（两个分支同型）
            profile = result
            profile = normalize_profile(profile)
            profile["name"] = name
            save_profile_file(self.plugin.web_styles_dir(), profile)
            self.plugin.web_bump_stat("style_built")
            self.plugin.web_set_active_style(name)
            await self.plugin.config.save_config_async()
            self.plugin.web_refresh_schema_options()
        except Exception as e:  # noqa: BLE001
            return _server_error("生成失败", e)  # v4.3.1(S7)
        return json_response({"ok": True, "name": name, "source": source})

    # ------------------------------------------------------------------
    # 语料
    # ------------------------------------------------------------------
    async def get_corpus(self) -> Any:
        from astrbot.api.web import json_response

        try:
            from style_core.corpus import pool_stats, read_pool

            user = pool_stats(self.plugin.web_user_corpus_path())
            # _corpora_dir 是 str（os.path.join 结果），不能用 / 拼接
            builtin = pool_stats(
                str(os.path.join(self.plugin.web_corpora_dir(), "base.jsonl"))
            )
            effective = self.plugin.web_effective_corpus_rows()
            # 行数÷2 才是问答对数（user/assistant 各一行），与 pool_stats 口径一致
            eff_pairs = sum(1 for r in effective if r.get("content", "").strip()) // 2
        except Exception as e:  # noqa: BLE001
            return _server_error("语料读取失败", e)  # v4.3.1(S7)
        return json_response(
            {
                "ok": True,
                "user": user,
                "builtin": builtin,
                "effective": {"pairs": eff_pairs, "rows": len(effective)},
                # v3.4.3：不再返回服务器文件路径（减少信息暴露面）
            }
        )

    async def import_corpus(self) -> Any:
        from astrbot.api.web import json_response, request

        try:
            payload = await request.json() or {}
        except Exception:  # noqa: BLE001
            return json_response({"ok": False, "error": "请求体不是有效 JSON"}, status_code=400)
        # v4.3.2（P3）：truthy 非对象 JSON（数组/字符串/数字）此前在 payload.get
        # 抛未捕获 AttributeError→500；补守卫返回 400（对齐 post_rules）。
        if not isinstance(payload, dict):
            return json_response({"ok": False, "error": "请求体必须是 JSON 对象"}, status_code=400)
        text = str(payload.get("text") or "").strip()
        if not text:
            return json_response({"ok": False, "error": "没有可导入的语料"}, status_code=400)
        # v3.4.3：文本与上传通道同上限，防超大 body 放大
        if len(text) > 10 * 1024 * 1024:
            return json_response({"ok": False, "error": "语料文本超过 10MB 上限"}, status_code=413)
        try:
            from style_core.corpus import append_pairs_to_pool, parse_corpus_text

            pairs = parse_corpus_text(text, filename="page-import")
            if not pairs:
                return json_response({"ok": False, "error": "未能从文本解析出任何语料"}, status_code=400)
            inserted = append_pairs_to_pool(self.plugin.web_user_corpus_path(), pairs)
        except Exception as e:  # noqa: BLE001
            return _server_error("导入失败", e)  # v4.3.1(S7)
        return json_response({"ok": True, "inserted": inserted})

    async def upload_corpus(self) -> Any:
        """上传语料文件导入（v2.9.4）。桥固定字段名 file；支持 txt/json/jsonl/csv。

        文件字节按 UTF-8 解码后走 parse_corpus_text（与粘贴文本同一解析链），
        大小上限 10MB（桥上传通道 60s 超时内绰绰有余）。
        """
        from astrbot.api.web import json_response, request

        try:
            files = await request.files()
        except Exception:  # noqa: BLE001
            return json_response({"ok": False, "error": "读取上传内容失败"}, status_code=400)
        upload_file = None
        try:
            upload_file = files.get("file")
        except Exception:  # noqa: BLE001
            upload_file = None
        if upload_file is None:
            # 兜底：字段名不符时取第一个文件
            try:
                for value in files.values():
                    upload_file = value
                    break
            except Exception:  # noqa: BLE001
                pass
        if upload_file is None:
            return json_response(
                {"ok": False, "error": "没有接收到文件（上传字段名须为 file）"}, status_code=400
            )
        filename = str(getattr(upload_file, "filename", "") or "")
        suffix_ok = filename.lower().endswith((".txt", ".json", ".jsonl", ".csv"))
        if not suffix_ok:
            return json_response(
                {"ok": False, "error": "仅支持 txt / json / jsonl / csv 语料文件"}, status_code=400
            )
        # v3.4.3：分块读取并累计校验——超限立即拒绝，不再先整体读入内存
        _MAX_UPLOAD = 10 * 1024 * 1024
        _chunks = []
        _total = 0
        try:
            while True:
                _chunk = await upload_file.read(1024 * 1024)
                if not _chunk:
                    break
                _total += len(_chunk)
                if _total > _MAX_UPLOAD:
                    return json_response({"ok": False, "error": "文件超过 10MB 上限"}, status_code=413)
                _chunks.append(_chunk)
        except Exception as e:  # noqa: BLE001
            return _server_error("读取文件失败", e, status_code=400)  # v4.3.1(S7)
        data = b"".join(_chunks)
        if not data.strip():
            return json_response({"ok": False, "error": "文件内容为空"}, status_code=400)
        try:
            from style_core.corpus import append_pairs_to_pool, parse_corpus_text

            text = data.decode("utf-8", errors="replace")
            pairs = parse_corpus_text(text, filename=filename or "upload.txt")
            if not pairs:
                return json_response({"ok": False, "error": "未能从文件解析出任何语料"}, status_code=400)
            inserted = append_pairs_to_pool(self.plugin.web_user_corpus_path(), pairs)
        except Exception as e:  # noqa: BLE001
            return _server_error("导入失败", e)  # v4.3.1(S7)
        return json_response({"ok": True, "inserted": inserted, "filename": filename})

    # ------------------------------------------------------------------
    # 主动聊天状态
    # ------------------------------------------------------------------
    async def get_proactive(self) -> Any:
        from astrbot.api.web import json_response

        import datetime as _dt
        import time as _time

        # v4.0 Phase 5：配置与状态经插件只读快照 web_proactive_view()，
        # 不再直读 _p/_p_int/_next_trigger_ts/_proactive_unanswered/_last_user_ts。
        now = _time.time()
        try:
            view = self.plugin.web_proactive_view()
        except Exception as e:  # noqa: BLE001
            return _server_error("状态读取失败", e)  # v4.3.1(S7)
        quiet = view.get("quiet_hours", "")
        active = view.get("active_hours", "")
        allowlist = list(view.get("session_allowlist") or [])
        try:
            max_unanswered = int(view.get("max_unanswered", 6) or 0)
        except (TypeError, ValueError):
            max_unanswered = 6
        triggers = view.get("triggers", {}) or {}
        unanswered = view.get("unanswered", {}) or {}
        last_user_ts = view.get("last_user_ts", {}) or {}
        # v4.1.9：勿扰/活跃窗口判定只算一次，状态与暂停原因共用同一口径
        now_dt = _dt.datetime.now()
        try:
            from humanizer_core.proactive import in_active_window, in_quiet

            quiet_now = in_quiet(now_dt, quiet)
            active_now = in_active_window(now_dt, active)
        except Exception:  # noqa: BLE001
            quiet_now = False
            active_now = True
        rows = []
        try:
            for umo, ts in sorted(triggers.items()):
                next_trigger = ts
                if quiet_now:
                    status = "勿扰中"
                elif not active_now:
                    status = "非活跃时段"
                else:
                    status = "静默中" if now < next_trigger else "已到期"
                unanswered_n = int(unanswered.get(umo, 0) or 0)
                # v4.1.9：调度闸门顺序的可读原因（控制台据此解释「为什么没发」）
                if allowlist and umo not in allowlist:
                    paused_reason = "不在会话白名单"
                elif quiet_now:
                    paused_reason = "勿扰时段"
                elif not active_now:
                    paused_reason = "非活跃时段"
                elif max_unanswered > 0 and unanswered_n >= max_unanswered:
                    paused_reason = f"连续未回复达上限 {max_unanswered}"
                else:
                    paused_reason = ""
                last_ts = last_user_ts.get(umo, 0)
                silence_hours = max(round((now - last_ts) / 3600), 0) if last_ts else 0
                rows.append(
                    {
                        "umo": umo,
                        "status": status,
                        "paused_reason": paused_reason,
                        "next_trigger": (
                            _dt.datetime.fromtimestamp(next_trigger).strftime("%m-%d %H:%M")
                            if next_trigger else "-"
                        ),
                        "unanswered": unanswered_n,
                        "silence_hours": silence_hours,
                    }
                )
        except Exception as e:  # noqa: BLE001
            return _server_error("状态读取失败", e)  # v4.3.1(S7)
        return json_response(
            {
                "ok": True,
                "enabled": view.get("enabled", False),
                "silence_after_minutes": view.get("silence_after_minutes", 45),
                "silence_fluctuation_minutes": view.get("silence_fluctuation_minutes", 15),
                "quiet_hours": quiet,
                "quiet_grace_minutes": view.get("quiet_grace_minutes", 5),
                "active_hours": active,
                "pout_on_unanswered": view.get("pout_on_unanswered", False),
                # v4.1.9：补齐此前缺失的调度闸门字段（白名单/未回复上限/自适应缩放）
                "session_allowlist": allowlist,
                "max_unanswered": max_unanswered,
                "silence_scale_enable": view.get("silence_scale_enable", True),
                "silence_scale_step": view.get("silence_scale_step", 0.3),
                "silence_scale_cap_minutes": view.get("silence_scale_cap_minutes", 240),
                "sessions": rows,
            }
        )

    # ------------------------------------------------------------------
    # 模型
    # ------------------------------------------------------------------
    async def list_models(self) -> Any:
        from astrbot.api.web import json_response

        try:
            from humanizer_core.llm_target import collect_models

            rows = await collect_models(self.plugin.context, self.plugin.web_model_cache())
        except Exception as e:  # noqa: BLE001
            return _server_error("模型列表读取失败", e)  # v4.3.1(S7)
        return json_response(
            {
                "ok": True,
                "models": [{"provider": pid, "type": ptype, "models": models} for pid, ptype, models in rows],
                # v4.1.0：LLM 深度改写已移除，保留空 current 兼容旧前端字段读取。
                "current": "",
            }
        )

    # ------------------------------------------------------------------
    # 成长档案（只读元数据）
    # ------------------------------------------------------------------
    async def get_growth_state(self) -> Any:
        """成长档案概览 / 单会话状态（R8-F：两语义用 ``view`` 显式区分）。

        - 不带 scope → ``view="overview"``：跨会话概览（scope 列表 + 聚合计数）
        - 带 scope   → ``view="scope"``  ：单个会话的派生状态

        两条 growth 兄弟路由（events / diary）都强制 scope 必填，这里允许缺省
        是**有意**的：概览页需要一次拿到全部会话列表。契约写在响应里，调用方
        不必再靠「参数有没有出现」猜当前是哪一种视图。
        """
        from astrbot.api.web import json_response, request

        scope, scope_error = _parse_growth_scope(request.query, required=False)
        if scope_error:
            return json_response({"ok": False, "error": scope_error}, status_code=400)
        try:
            import asyncio
            state = await asyncio.to_thread(self.plugin.web_growth_state, scope)
        except Exception as exc:  # noqa: BLE001
            return _growth_service_error("成长档案读取失败", exc)
        return json_response(
            {
                "ok": True,
                "view": "scope" if scope else "overview",
                "scope_id": scope,
                "state": state,
            }
        )

    async def get_growth_events(self) -> Any:
        from astrbot.api.web import json_response, request

        # Events are always scoped to one explicit conversation hash; an
        # empty scope must not look like a valid empty result.
        scope, scope_error = _parse_growth_scope(request.query, required=True)
        if scope_error:
            return json_response({"ok": False, "error": scope_error}, status_code=400)
        limit, limit_error = _parse_int_query(
            request.query.get("limit", "50"), default=50, minimum=1, maximum=100
        )
        if limit_error:
            return json_response(
                {"ok": False, "error": f"limit {limit_error}"}, status_code=400
            )
        try:
            import asyncio
            rows = await asyncio.to_thread(self.plugin.web_growth_events, scope, limit)
        except Exception as exc:  # noqa: BLE001
            return _growth_service_error("成长记录读取失败", exc)
        return json_response({"ok": True, "scope_id": scope, "events": rows})

    async def get_growth_diary(self) -> Any:
        """只读成长日记（事实版）：按天/小时聚合已有元数据，不保存正文。"""
        from astrbot.api.web import json_response, request

        scope, scope_error = _parse_growth_scope(request.query, required=True)
        if scope_error:
            return json_response({"ok": False, "error": scope_error}, status_code=400)
        days, days_error = _parse_int_query(
            request.query.get("days", "7"), default=7, minimum=1, maximum=30
        )
        if days_error:
            return json_response(
                {"ok": False, "error": f"days {days_error}"}, status_code=400
            )
        tz_offset, tz_error = _parse_int_query(
            request.query.get("tz_offset_minutes", "0"),
            default=0,
            minimum=-840,
            maximum=840,
        )
        if tz_error:
            return json_response(
                {"ok": False, "error": f"tz_offset_minutes {tz_error}"},
                status_code=400,
            )
        try:
            import asyncio
            diary = await asyncio.to_thread(
                self.plugin.web_growth_diary, scope, days, tz_offset
            )
        except Exception as exc:  # noqa: BLE001
            return _growth_service_error("成长日记读取失败", exc)
        return json_response({"ok": True, "scope_id": scope, "diary": diary})

    # ------------------------------------------------------------------
    # 会话历史（记录回看）
    # ------------------------------------------------------------------

    async def list_sessions(self) -> Any:
        from astrbot.api.web import json_response

        try:
            sessions = await self._enumerate_sessions()
        except Exception as e:  # noqa: BLE001
            return _server_error("会话枚举失败", e)  # v4.3.1(S7)
        return json_response({"ok": True, "sessions": sessions})

    async def get_session_history(self) -> Any:
        from astrbot.api.web import json_response, request

        try:
            umo = str(request.query.get("umo", "") or "")
        except Exception:  # noqa: BLE001
            umo = ""
        if not umo:
            return json_response({"ok": False, "error": "缺少 umo 参数"}, status_code=400)
        try:
            messages = await self._read_session_history(umo)
        except Exception as e:  # noqa: BLE001
            return _server_error("会话读取失败", e)  # v4.3.1(S7)
        return json_response({"ok": True, "umo": umo, "messages": messages})

    async def _enumerate_sessions(self) -> list[dict[str, Any]]:
        """列出有会话历史的会话（v2.9.4 修复：真实调用框架异步 API）。

        数据源两路合并：
        - conversation_manager.get_conversations()（真实存在的全量异步接口）
        - 主动聊天跟踪过的会话（_next_trigger_ts）
        """
        sessions: list[dict[str, Any]] = []
        seen: set[str] = set()

        def _push(umo: str) -> None:
            if umo and umo not in seen:
                seen.add(umo)
                sessions.append({"umo": umo, "label": umo, "has_history": True})

        # 框架全量会话列表（async，必须 await）
        try:
            mgr = self.plugin.context.conversation_manager
            if mgr is not None and hasattr(mgr, "get_conversations"):
                rows = await mgr.get_conversations()
                for row in rows or []:
                    _push(str(getattr(row, "unified_msg_origin", "") or ""))
        except Exception as e:  # noqa: BLE001
            _log_warn(f"枚举框架会话失败: {e}")
        # 主动聊天跟踪的会话补充
        for umo in list(getattr(self.plugin, "_next_trigger_ts", {}) or {}):
            _push(str(umo))
        return sorted(sessions, key=lambda s: s["umo"])

    async def _read_session_history(self, umo: str) -> list[dict[str, Any]]:
        """读取单会话历史为消息列表（v2.9.4 修复：get_curr_conversation_id /
        get_conversation 都是 async，必须 await——此前漏写导致永远拿不到历史）。

        返回 [{role, text, thinking(可选), proactive(bool)}]；
        思考过程从消息的 think parts 提取（AstrBot 框架已持久化）。
        失败抛异常由 handler 转 error 响应（不再静默吞掉）。
        """
        mgr = self.plugin.context.conversation_manager
        cid = await mgr.get_curr_conversation_id(umo)
        if not cid:
            return []
        conv = await mgr.get_conversation(umo, cid)
        if conv is None or not getattr(conv, "history", None):
            return []
        return _parse_conversation_history(conv.history)

    async def get_rules(self) -> Any:
        """真人感规则列表（v3.5.2）。"""
        from astrbot.api.web import json_response

        return json_response({"ok": True, "rules": self.plugin.web_rules_list()})

    async def post_rules(self) -> Any:
        """规则增删改（v3.5.2）：action=add/delete/enable/disable。"""
        from astrbot.api.web import json_response, request

        try:
            payload = await request.json() or {}
        except Exception:  # noqa: BLE001
            return json_response({"ok": False, "error": "请求体不是有效 JSON"}, status_code=400)
        # v4.3.2（P3）：truthy 非对象 JSON（数组/字符串/数字）此前在 payload.get
        # 抛未捕获 AttributeError→500；补守卫返回 400（对齐 post_rules）。
        if not isinstance(payload, dict):
            return json_response({"ok": False, "error": "请求体必须是 JSON 对象"}, status_code=400)
        ok, err = self.plugin.web_rules_apply(str(payload.get("action", "")), payload)
        result = {"ok": ok, "rules": self.plugin.web_rules_list()}
        if err:
            result["error"] = err
        return json_response(result, status_code=200 if ok else 400)

    async def get_stats(self) -> Any:
        """统计计数器（v2.9.4 注意：必须保持在类体内——曾因编辑错位被吞进
        模块级辅助函数体内，导致整个路由注册批失败、页面全 404）。

        v4.0 Phase 5：改经插件公开快照 web_stats()（返回副本），不再直读 _stats。
        """
        from astrbot.api.web import json_response

        return json_response({"ok": True, "stats": self.plugin.web_stats()})

    async def reset_stats(self) -> Any:
        """清零持久化统计计数（v4.7.0，控制台「重置计数」）。"""
        from astrbot.api.web import json_response

        try:
            stats = self.plugin.reset_stats()
        except Exception as e:  # noqa: BLE001
            return _server_error("重置统计失败", e)  # v4.3.1(S7)
        return json_response({"ok": True, "stats": stats})

    async def get_dashboard(self) -> Any:
        """总览仪表盘聚合数据（经 main.web_dashboard 公开只读出口）。"""
        from astrbot.api.web import json_response

        return json_response({"ok": True, **self.plugin.web_dashboard()})


def _log_warn(msg: str) -> None:
    try:
        from astrbot.api import logger

        logger.warning(f"[Humanizer] {msg}")
    except Exception:  # noqa: BLE001
        pass


def _log_error(msg: str) -> None:
    try:
        from astrbot.api import logger

        logger.error(f"[Humanizer] {msg}（请在 WebUI 重载本插件或重启 AstrBot 恢复页面功能）")
    except Exception:  # noqa: BLE001
        pass


def _log_info(msg: str) -> None:
    try:
        from astrbot.api import logger

        logger.info(f"[Humanizer] {msg}")
    except Exception:  # noqa: BLE001
        pass


def _server_error(context: str, exc: Exception, status_code: int = 500) -> Any:
    """v4.3.1(S7)：异常详情只进服务端日志，客户端返回通用文案。

    此前各 except 分支把 f"…{e}" 直返客户端，可能泄露内部路径/实现细节；
    现统一为「上下文 + 重试提示」，原始异常经 _log_warn 记录供排障。
    有意的 400 参数校验文案（静态字符串）不经过本函数。
    """
    from astrbot.api.web import json_response

    _log_warn(f"{context}: {exc}")
    return json_response(
        {"ok": False, "error": f"{context}，请稍后重试（详情见服务端日志）"},
        status_code=status_code,
    )


async def _collect_dynamic_options(plugin) -> dict[str, Any]:
    """枚举配置页各下拉的动态选项（v2.9.4.1）。

    返回 {"<分组>/<键>": [候选值, ...]}：
    - style/embedding_provider_id：已配置的 embedding provider 实例 id
      （复用 main.py 的 _embedding_provider_id 取 id 逻辑，与 WebUI 配置表单同源）
    - style/extract_model、time/life_extract_model 等：全部已配置 provider 的
      "provider/model" 复合串
    - style/active_style：风格档案名列表

    各路独立容错：一路失败不影响其他下拉。
    """
    opts: dict[str, Any] = {}

    # 1) embedding provider 列表
    try:
        ids: list[str] = []
        for p in plugin.context.get_all_embedding_providers():
            try:
                pid = plugin.web_provider_id(p)
            except Exception:  # noqa: BLE001
                pid = ""
            if pid:
                ids.append(pid)
        if ids:
            opts["style/embedding_provider_id"] = ids
    except Exception as e:  # noqa: BLE001
        _log_warn(f"枚举 embedding provider 失败: {e}")

    # 2) chat 模型列表（深度改写 / 提炼 / 时间线 / 承诺复核 / 复读判定 下拉）
    try:
        from humanizer_core.llm_target import collect_models

        models: list[str] = []
        rows = await collect_models(plugin.context, plugin.web_model_cache())
        for pid, _ptype, model_names in rows:
            for m in model_names or []:
                models.append(f"{pid}/{m}")
        if models:
            # v4.0.3：原先的 opts["life/extract_model"] 是 v3.9.0 分组合并前的
            # 死键——life 组已并入 time（键名改为 life_extract_model），前端按
            # time/life_extract_model 查表永远查不到，控制台「时间线生成模型」
            # 因此退化成纯文本框，而安装说明承诺它是下拉。
            # 顺带补齐承诺复核模型与应声虫判定模型，让 5 个模型字段口径一致。
            # （rerank_provider_id 不在此列——_inject_schema_options 已往
            #   config.schema 注入 options，由下方第 4 步统一读取。）
            for key in (
                "style/extract_model",
                "time/life_extract_model",
            ):
                opts[key] = models
    except Exception as e:  # noqa: BLE001
        _log_warn(f"枚举模型列表失败: {e}")

    # 3) 风格档案名
    try:
        names = [
            p.get("name") for p in _list_profiles(plugin) if p.get("name")
        ]
        if names:
            opts["style/active_style"] = names
    except Exception as e:  # noqa: BLE001
        _log_warn(f"枚举风格名失败: {e}")

    # 4) 配置 schema 里的静态 options（如 time/gap_granularity）也渲染成下拉。
    # 只补尚未被上方动态枚举覆盖的键，避免动态候选被静态列表顶掉。
    try:
        schema = plugin.config.schema
        if isinstance(schema, dict):
            for gname, group in schema.items():
                if not isinstance(group, dict):
                    continue
                items = group.get("items")
                if not isinstance(items, dict):
                    continue
                for key, meta in items.items():
                    if f"{gname}/{key}" in opts:
                        continue
                    cand = meta.get("options")
                    if isinstance(cand, list) and cand:
                        opts[f"{gname}/{key}"] = [str(c) for c in cand]
    except Exception as e:  # noqa: BLE001
        _log_warn(f"枚举 schema 静态选项失败: {e}")

    return opts


def _schema_group_names() -> tuple[str, ...]:
    """配置分组名清单（读取失败回落历史四组，保证端点不空转）。"""
    try:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_conf_schema.json")
        import json

        with open(path, encoding="utf-8") as f:
            schema = json.load(f)
        names = tuple(g for g, v in schema.items() if isinstance(v, dict))
        if names:
            return names
    except Exception:  # noqa: BLE001
        pass
    return ("persona", "style", "humanize", "time", "emotion", "proactive", "typing", "growth")


def _load_config_schema() -> dict[str, Any]:
    """读取插件 _conf_schema.json 的分组/键元信息（description/hint/type）。

    v2.9：供前端渲染中文表单 label 与提示。读取失败返回空 dict（前端回落键名）。
    """
    try:
        path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "_conf_schema.json")
        import json

        with open(path, encoding="utf-8") as f:
            schema = json.load(f)
        meta: dict[str, Any] = {}
        for group, ginfo in schema.items():
            if not isinstance(ginfo, dict):
                continue
            items = ginfo.get("items") if isinstance(ginfo.get("items"), dict) else {}
            meta[group] = {
                "description": ginfo.get("description", ""),
                "hint": ginfo.get("hint", ""),
                "items": {
                    k: {
                        "description": v.get("description", ""),
                        "hint": v.get("hint", ""),
                        "type": v.get("type", ""),
                        "min": v.get("min"),
                        "max": v.get("max"),
                    }
                    for k, v in items.items()
                    if isinstance(v, dict)
                },
            }
            # v3.3.1：透传 schema 静态 options（如 time/gap_granularity），
            # 前端据此渲染下拉——此前静态枚举只在 AstrBot 官方配置弹窗可见。
            for k, v in items.items():
                if isinstance(v, dict) and v.get("options"):
                    meta[group]["items"][k]["options"] = list(v["options"])
        return meta
    except Exception:  # noqa: BLE001
        return {}


def _list_profiles(plugin) -> list[dict[str, Any]]:
    """复用 main.py 的风格档案读取（避免重复实现）。"""
    from style_core.profiles import list_profiles

    try:
        return list_profiles(plugin.web_styles_dir())
    except Exception:  # noqa: BLE001
        return []


def _parse_conversation_history(history_raw) -> list[dict[str, Any]]:
    """解析会话历史（JSON 字符串或 list）为消息列表。

    兼容 AstrBot 的两种存储格式：
    - 旧版：{"role": "user"/"assistant", "content": "文本"}
    - 新版（ThinkPart）：content 为 [{type, text|think}, ...]
    主动消息（本插件写入的固定合成句）标记 proactive=True。
    """
    import json

    if isinstance(history_raw, str):
        try:
            history = json.loads(history_raw)
        except (ValueError, TypeError):
            return []
    else:
        history = history_raw
    if not isinstance(history, list):
        return []
    messages: list[dict[str, Any]] = []
    for msg in history:
        if not isinstance(msg, dict):
            continue
        role = str(msg.get("role") or "")
        content = msg.get("content")
        text_parts: list[str] = []
        thinking_parts: list[str] = []
        if isinstance(content, str):
            text_parts.append(content)
        elif isinstance(content, list):
            for part in content:
                if not isinstance(part, dict):
                    continue
                ptype = str(part.get("type") or "")
                if ptype == "think":
                    thinking_parts.append(str(part.get("think") or ""))
                else:
                    txt = part.get("text")
                    if txt is not None:
                        text_parts.append(str(txt))
        elif isinstance(content, dict):
            # 部分版本 content 是 {"text": ...} / {"think": ...}
            if content.get("think"):
                thinking_parts.append(str(content.get("think")))
            if content.get("text") is not None:
                text_parts.append(str(content.get("text")))
        text = "".join(text_parts).strip()
        if not text and not thinking_parts:
            continue
        item: dict[str, Any] = {"role": role}
        if text:
            item["text"] = text
        if thinking_parts:
            item["thinking"] = "\n".join(p for p in thinking_parts if p).strip()
        if role == "user" and text.startswith(_PROACTIVE_HISTORY_MARKER):
            item["proactive"] = True
        messages.append(item)
    return messages


__all__ = ["register_web_routes", "HumanizerWebAPI"]
