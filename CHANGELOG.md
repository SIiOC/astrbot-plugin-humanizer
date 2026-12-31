# v4.4.1（2026-12-31 · 全功能审计修复、检索防复读、文案白话化与控制台交互闭环）

## 变更
- **全功能逐项审计修复（1 项 P0 + 14 项 P1 + 10 项 P2）**：
  - **主动发送防双发（P0）**：`main.py` / `services/proactive_delivery.py` 将 `was_already_sent_by_agent` 判断前移至空文本与复读检查之前，空响应未直发时正确置位 `_humanizer_pipeline_failed`，杜绝工具已直发后仍回退轻量路径造成双发。
  - **去痕规则零误伤与短句质检**：`rules_zh.py` / `rules_en.py` 收紧称呼与副词边界（不再误伤「你好可爱呀」「朋友今天请我吃饭」「Look at this」「unimportantly」），空回退统一返还原文；短于 `min_length` 的回复跳过清理但仍执行质检观测。
  - **检索、索引与语言镜像修复**：`services/kb_service.py` `/style_index` 新增强制重建标记并保留已有 `rerank_provider_id`；`web_api.py` 导入/上传语料后同步失效 KB 索引缓存；`lang_mirror.py` 先按最小频次过滤再截断 Top-K，解除 `rerank_candidates` 在 20 处的冗余截断。
  - **时钟、状态与边界加固**：主动调度与状态页统一东八区 `now_cn()` 并保留 `tzinfo`；cron `<time_context>` 改读 `_last_seen`；确认主动发出后更新 `_ai_last_ts`；生活状态与每日任务统一检查 `enable_life`；轻追问同步遵守全局 `proactive_max_unanswered` 上限；防抖忽略 OneBot 非消息事件；`web_api.py` 补全错误兜底并将主动触发后的 AI 回复正确标记 `proactive=True`；修复八音盒自定义音频回退防重与资源回收。
- **示例检索防复读与短消息增强**：
  - `humanizer_core/retrieval_plan.py` / `style_core/retrieve.py` / `main.py`：新增敷衍短句跳过（`嗯嗯/好的/哈哈哈/ok` 等，保留问句与数字串）、`<8` 字非敷衍短句拼入近邻上下文再检索，以及每会话跨轮软冷却降权（默认最近 12 条，池小时自动优雅回退）。
- **配置与控制台文案全面白话化**：
  - 清理 `_conf_schema.json` 与 6 个控制台视图中的旧版残留描述、版本考古括注和内部实现黑话，保留风格页音乐主题表达；规则页补充注入型/质检型说明与 `S1/S2/S3` 中文含义，主动页改为 8 卡片策略总览网格。
- **控制台 4 项实用交互闭环（0 新增路由 / 0 新增配置键）**：
  - **风格曲谱详情抽屉**：卡片展示真实风格摘要与口癖/避雷/纠错计数；抽屉内完整展示风格画像、已有纠错列表并支持单条删除（`style_core/profiles.py::remove_correction`）。
  - **记录页筛选与气泡一键纠错**：支持按「全部 / 仅 AI / 仅主动 / 含思考」+ 关键词过滤，任意 AI 气泡可直接发起定向纠错并写入风格档案。
  - **规则页 0 Token 本地试跑台与自定义编辑**：折叠试跑台实时演示本地去痕清理与启用的 QC 规则命中片段（零模型调用、不污染运行统计），自定义规则支持原地编辑。
  - **主动页 24 小时发送窗口可视化 & 配置页「仅看未保存」**：后端复用真实 `in_quiet / in_active_window` 下发当日 48 格东八区窗口条与北京时间指针；配置页支持「仅看未保存」、分组角标与单项撤销回退。
- 规模保持不变：配置 **7 组 110 键** / 命令 **15 条** / Web 路由 **20 条** / 控制台 **7 页** / 注入管线 **7 级**。

## 验证
- 新增 `tests/test_v441_copy_and_retrieval.py` 与 `tests/test_v441_audit_fixes.py`，全量 pytest（**1846 passed, 1 skipped, 584 subtests passed**）、Vite 生产构建、`pre_release_scan.py`（0 处可疑内容）与增量隐私复扫全部通过。

# v4.4.0（2026-12-28 · 提示词预算治理、主动防复读、服务拆分与双面剧场控制台）

## 变更
- **提示词总预算护栏与单轮注入全文观测**：
  - `humanizer_core/inject_pipeline.py` 新增 `TOTAL_INJECT_BUDGET = 4500` 与 `apply_turn_budget`，在单项预算之外提供整轮总预算护栏，超限时按优先级安全裁剪并保留围栏标签。
  - `humanizer_core/metrics.py` 与 `web_api.py` 暴露单轮实际注入明细预览（`inject_last_preview`）与统计页 QC 汇总指标（`qc_summary`），控制台可直接点击「查看本轮注入全文」核查每段实际落位与裁剪情况。
- **主动聊天防复读与近期话题避重**：
  - `services/proactive_state.py`、`humanizer_core/proactive.py`、`humanizer_core/proactive_prompt.py` 新增近期已发主动消息持久化（`recent_sent`），生成前自动注入避重提示，发送前通过 Jaccard 相似度拦截重复问候。
- **档位与预设体验补齐**：
  - `humanizer_core/presets.py` 与 `_conf_schema.json` 新增极简时间档（`TIME_MODES["minimal"]`）与打字节奏预设（`TYPING_PRESETS`），规模更新为 **7 组 110 键**。
- **`main.py` 渐进式服务模块拆分**：
  - 抽离 `services/life_timeline.py`、`services/proactive_delivery.py`、`services/style_commands.py`，核心入口文件瘦身且保持所有命令、钩子与 Web 路由 100% 向后兼容。
- **Web 控制台全面重构（丰川祥子 / Oblivionis 双面剧场主题）**：
  - **日夜双主题 + 双视觉密度**：白昼琴房（晴瓷冰蓝 + 香槟金）⇄ 月夜剧场（Oblivionis 深蓝天鹅绒 + 镀金角线），全量满足 WCAG AA `≥ 4.5:1` 对比度回归；支持「满浓度 / 雅致安静」一键切换。
  - **玻璃侧边栏与快捷跳转**：桌面端左侧常驻玻璃导航栏（`< 1080px` 自动收折为顶栏），新增 `Ctrl+K` 快捷页面跳转。
  - **7:5 非对称观测 Bento 区**：总览页左侧「本轮注入构成」展示 8px 双段总预算光轨（System 瓷蓝 + Tail 香槟金）与按单项上限真实比例渲染的双色进度条；右侧上下叠放单调三次样条 SVG 平滑面积折线图（含均值虚线、峰值/均值徽标与悬停精确字数）及固定比例胶囊灯珠列（含命中率徽标）。
  - **风格画廊抽屉与统计高亮卡**：语料与风格页升级为曲谱卡片画廊 + 侧滑详情抽屉；统计页顶部新增 3 项关键比率高亮卡（质检命中率 / 主动发送成功率 / 打字延迟自然覆盖）。
  - **本地自定义图源与八音盒彩蛋**：剧场装饰弹窗支持 4 槽位自由换图（白昼横幅 / 月夜横幅 / 侧边栏头像 / 看板壁纸，存浏览器本地）与本地原曲音频导入（IndexedDB），内置 B 大调 6/8 拍《春日影》四遍完整前奏与《月光奏鸣曲》琶音 Web Audio 合成彩蛋。
- 规模：配置 **7 组 110 键** / 命令 **15 条** / Web 路由 **20 条** / 控制台 **7 页** / 注入管线 **7 级**。

## 验证
- 新增 `tests/test_v4314_{prompt_budget_observability,proactive_antirepeat,presets_and_config,extracted_services}.py`，全量 pytest、Vite 生产构建、`pre_release_scan.py`（0 处可疑内容）与 Playwright 日夜双模式实拍（`JS_ERRORS = 0`）全部通过。

# v4.3.13（2026-12-27 · 功能精简重构、内置真人口语重构与控制台升级）

## 变更
- **移除低效/重叠功能**：
  - 移除「成长档案（`growth`）」整域（含 `growth_*` 模块、适配器、Web 成长页与 3 条只读路由）；不删除用户磁盘历史文件，并自动清理配置字典残留。
  - 移除时间上下文中的墙钟播报（`include_wall_clock`，当前时间已由宿主核心提供）与相识天数（`include_first_seen` / `_first_seen`）。
  - 彻底清理已停用的 9 个 `split_*` 分段旧键、`total_delay_cap` 与 4 个 `rhythm_delay_*` 键。
- **单轴情绪温度引擎与无状态冷落弧线重构**：
  - `humanizer_core/emotion.py` 重构为单一有符号连续值 `mood ∈ [-1.0, +1.0]` 与单一连续半衰期衰减，彻底消除旧分档半衰期在 2 天边界的反常反弹；普通对话间隔不再扣分，仅热聊/安抚升温与主动未回降温。
  - 配置项由 15 键精简为 5 键（`emotion_enable`、`emotion_mode` 三档 `light`/`balanced`/`expressive`、`emotion_cold_war`、`cold_war_thresholds_days`、`emotion_soothe_words`），且强度档位不再劫持 `emotion_cold_war` 开关。
  - 跨天冷落弧线与短周期 `proactive_max_unanswered` 解耦，每跨入新阈值档位仍允许触达 1 次，用户回复即重置；主动消息与仪表盘统一应用只读半衰期衰减。
- **极简补足式打字延迟与防抖对齐**：
  - `humanizer_core/typing.py` 收敛为一步公式 `(起手 + 字数耗时) × 抖动 × 热度 × 深夜`，裁剪至 `[delay_min, delay_max]` 后与自然耗时做补足式扣减。
  - 防抖记录末条消息到达时刻（撤回末条时同步回滚），避免合并等待吞噬延迟窗口；`_typing_delay_before_send` 统一在 `finally` 中停止本会话 QQ 输入状态，杜绝早退挂死。
- **内置语料与默认风格彻底重构**：
  - `corpora/base.jsonl` 从 3.03 MB（20,758 行混杂剧本腔/残句）重构为 **520 条（24.7 KB，缩减 99.2%）** 公开开源（CPED + MIT LCCC）人工精筛的真实人类单句，去职场词、去翻译腔与脏标点。
  - 同步刷新 `styles/默认风格.json`，清除古早网络梗。
- **Web 控制台与迁移加固**：
  - 控制台精简为 7 页 20 路由，升级配色与交互，必填枚举下拉禁用误清空，修复概览引导步 3 对默认 `emotion_mode="balanced"` 的误判。
  - 新增 `migrate_simplified_schema()` 自动迁移旧 `emotion_mode`（`custom`/`standard` → `balanced`、`simple` → `light`、`full` → `expressive`）并清理废弃配置键；加固数值/时间戳 `bool`/`NaN` 防御。
- 规模收敛：配置 **7 组 109 键** / 命令 **15 条** / Web 路由 **20 条** / 控制台 **7 页** / 注入管线 **7 级**。

## 验证
- 新增 `tests/test_v4313_batch{1,2,3}_fixes.py` 与 `tests/test_v4313_audit_fixes.py`，全量 pytest（1788 passed）与 `tools/release.py --dry-run` 门禁通过。

# v4.3.12（2026-12-21 · 修复：AstrBot v4.30+ 主动管线、成长域人设解析与 aiocqhttp 路由）

## 变更
- **主动聊天 Agent Pipeline 适配 AstrBot v4.30+ 原生运行时**：
  - 导入顺序改为优先使用 `astrbot.core.astr_agent_runtime.main_agent`（`build_main_agent` / `MainAgentBuildConfig`）与 `astrbot.core.platform.agent_wakeup_event.AgentWakeupEvent`，不再对 `astr_agent_context` 打补丁强行加载升级残留的旧 `astr_main_agent.py`（此前在 v4.30+ 宿主上必抛 `TypeError: resolve_selected_persona() got an unexpected keyword argument 'conversation_persona_id'` 导致管线每次重启即熔断）；≤4.29 宿主保持自动回落兼容。
  - v4.30+ 路径通过 `MainAgentBuildConfig.from_config(...)` 构建配置并启用 `call_request_hook=True`，确保 `OnLLMRequestEvent` 在 `runner.reset` 之前派发（使各类上下文注入对主动消息生效，且不二次派发）；执行前脱离原生 `ConversationEventWriter`，避免未质检或被中断的主动草稿提前写入对话历史。
  - 防重复生成护栏（`proactive_regen_guard`）改为仅在模型已实际进入执行阶段时生效：构建期结构性报错会触发熔断，但不再误跳过首轮本应由轻量路径发出的主动消息。
- **成长观察适配器对齐 v4.30+ 人设解析签名**：
  - `services/growth_adapter.py` 同步采用「新签名优先（2 参数 3 元组）、旧签名兜底（4 参数 4 元组）」策略，修复成长域在 AstrBot v4.30+ 下因 `TypeError` 被捕获而失效的问题，且两代宿主算出的会话隔离键完全一致。
- **主动发送在 `aiocqhttp` 平台上显式携带 `self_id`**：
  - 入站真实消息缓存观测到的 `self_id`（按会话与平台索引），升级 `_resolve_platform_self_id` 的多连接消歧能力。
  - 轻量路径、管线兜底直发与合成事件发送统一走 `self_id` 显式路由，绕过 `send_by_session(event=None)` 丢弃 `self_id` 导致多连接场景报 `ApiNotAvailable` 的问题；非 `aiocqhttp` 平台透明回退 `context.send_message`；遇到 `ApiNotAvailable` 时在警告日志附带 `self_id` 与活跃连接数诊断信息。
- 纯修复批：配置 8 组 141 键 / 命令 15 条 / 路由 23 条 / 控制台 8 页不变。

## 验证
- 新增 `tests/test_v4312_astrbot_v430_compat.py`（14 项回归测试），全量 pytest 与 `tools/release.py --dry-run` 门禁通过。

# v4.3.11（2026-12-16 · 修复：生活状态注入被误读为用户行程）

## 变更
- **生活状态注入明确归属，修复模型把 bot 自己的日程说成用户的行程。**
  根因是 LLM 时间线模式注入的 `当前时段：下午（14:00-16:30） · 图书馆自习 · 在图书馆`
  缺少主语（基础模板写「你正在：…」，时间线模式丢失主语），且与「对方最后发言 /
  你最后发言」同处 `<time_context>`，容易被模型误读为用户的所在或行程。
  - `main.py` `_life_state_text`：LLM 时间线标签改为「你自己当前时段」，
    基础模板标签改为「你自己当前状态」；gap 关闭的早退分支同样带标签与护栏。
  - `humanizer_core/time_flow.py`：新增 `STATE_OWNERSHIP_GUARD`，在状态行后
    紧贴注入——「状态/时段是你自己的日程，不是对方的位置或行程；对方没说过的
    位置、经历、打算不要替对方编，不确定就直接问」。无状态行时不注入（零开销）。
- **内置规则 +2**：
  - `builtin-no-user-fabrication`「禁编对方今天的事」（inject，S2）：
    「对方今天的行踪、位置、经历只以对方明说为准；旧记忆不代表今天，不知道就问，
    别替对方编。」
  - `builtin-persona-not-shared`「禁把人设当共同经历」（inject，S2）：
    「人设与背景设定只是角色资料，不是你们共同的经历；没在对话里真的说过做过，
    别说成「我说过/我们做过」。」——避免模型把角色设定里的背景资料当成已经在对话
    里共同经历或讲过的事情复述。
  存量安装启动时由 `migrate_builtins` 幂等补齐；内置 inject 池 20→22 条，
  运行时仍由 `select_inject_subset`（18 条 S1/S2 恒注 + S3 轮换 2 条）控制在
  20 条封顶内。
- **残余混淆源复核**：同步排查历史「编造行程」问题，确认时间线无主语与旧记忆被当
  现状是同源诱因，均已由本次归属护栏与两条新增内置规则一并覆盖。
- 纯修复批：配置 8 组 141 键 / 命令 15 条 / 路由 23 条 / 控制台 8 页不变。

## 验证
- 全量 pytest 通过；语法检查通过（详见本轮交付记录）。

# v4.3.10（2026-12-13 · rerank 下拉迁移到宿主公开 API）

## 变更
- 配置页 rerank provider 下拉改为**优先调用宿主公开 API** `context.get_all_rerank_providers()`
  （AstrBot 4.30.4 起提供），旧宿主回落到 `provider_manager.rerank_provider_insts`。
  原实现直接读私有属性，宿主一旦改名会静默丢失下拉选项（功能降级但不报错）。

## 验证
- 全量 pytest 通过；语法检查通过。

# v4.3.9（2026-12-10 · R8 全功能检查优化批）

## 审查复查（同日，对 v4.3.9 自身做对抗性核对）

对本次改动的四个高风险点做实测复核，**查出并修掉 4 个问题**（全部是本批引入或本批该修未修的）：

1. **`dedupe` 误判「仅差关键实词」的句子 → 直接丢消息**
   字符级相似度分不清「我们明天几点集合」与「我们后天几点集合」（实测
   **0.875 > 阈值 0.82**），而命中即 `chain=[]` + return，**用户收不到这条**。
   新增关键差异词保护：把时间/否定/数量/人称词删掉后若两串相等，说明差异只在
   「换一个就换意思」的位置，放行（`REASON_KEY_DIFF`）。
   首版用「掩码成占位符后相等」只能覆盖**替换型**（明天→后天），漏掉否定词的
   **插入型**（「不太可行」vs「太可行」仍被判 0.957），已改为「删除后比较」，
   替换/插入/删除三种形态一并覆盖。保护只放宽不收紧，真复读仍全部拦住。

2. **pipeline 熔断过激 → 一次网络抖动永久停用**
   首版对任何异常都熔断，瞬时错误（超时/网络）也会让 pipeline 停用到下次进程
   重启。改为按异常类型分档：`TypeError/AttributeError/ImportError/KeyError`
   （接口不兼容或代码错配，重试必然复现）才熔断；其余只记日志、下轮照常重试。

3. **`demote_head_ellipsis` 包裹符覆盖不全**
   首版正则只匹配 `「」『』[]`，实测 `［……好累啊］`（全角方括号）原样漏网。
   真实语料里全角方括号是常见包裹符（统计省略号位置时用的就是
   `[]［］「」『』()（）` 六种），档案换源/导入别人档案就会踩到。
   已补 `［］` 与 `（）`，并把 `_sub` 的取值从写死 `group(1)/group(2)` 改为遍历
   所有捕获组（否则后两组恒拿到空串）。

4. **一处纯垃圾语句**
   `self._t("split_enable", False)`——读值即丢弃、无任何副作用，属重构残留，删除。

**复核确认无误的项**（避免过度修改）：`send_confirmed` 依赖的 `_has_send_oper`
在基类 `send()` 末尾置位、失败路径不置位，判定语义正确；tick 内重取时钟的三个
变量都在循环体内消费、循环后无引用，无作用域污染；质检计数替换后 8 个用例中
7 个行为完全一致、`None` 那例新实现更健壮（不抛异常直接拦截）；`_split_send_bubbles`
虽零生产调用点，但 `tests/test_split_wiring.py` 明确钉住「方法必须存在且不得被
调用」，属**刻意保留的可回退能力**，不应删除。

**已知遗留（本轮不改）**：新增的 `proactive_greeting_rejected` /
`typing_delay_skipped` 两个统计键后端已记录、`/stats` API 可读，但控制台
`StatsView.vue` 是硬编码卡片列表，**页面上看不到**——补卡片需改前端并重新
build 控制台产物，留待下一轮。

---


6 个域并行检查 + 优化（报告见 `docs/review/r8_a_inject.md` 等 6 份 + 各域实测数字）。
纯修复/增强：不新增配置键/命令/路由/页面，契约保持 8 组 141 键 / 15 命令 / 23 路由 / 8 页。
测试：1798 → **2013 passed / 2 skipped / 605 subtests**（净增 215 个用例）。

## P0 Agent Pipeline 静默降级（R8-B）

**问题**：框架 4.30.3 的 `astrbot/core/tools/computer_tools/python.py:9` 仍
`from astrbot.core.astr_agent_context import AstrMessageEvent`，而该符号在 4.30 已迁到
`astrbot.core.platform.astr_message_event`（旧模块只剩两个导出）。于是
`astrbot.core.astr_main_agent` 整棵导入链断裂 → 插件 `HAS_AGENT_PIPELINE=False`
→ 主动消息全部走轻量路径。

实测后果（2026-12-10 全天）：

- `pipeline start` **0 次**，5 次主动发送 **全部**记在轻量路径行号
- v4.3.7 针对 pipeline 路径做的 `role=="err"` 修复**从未被执行**
- 主动消息拿不到其他插件的 `on_llm_request` 注入（记忆/风格等）
- 该降级**完全无日志**，生产上不可见

**修复**：
- import 失败时记录原因；**先尝试补齐 4.30.x 的旧导入残留再重试一次**（只在
  `hasattr` 为假时写入别名，不改框架文件，框架自修后不会被覆盖）
- `initialize()` 启动时输出 Pipeline 状态（不可用 → warning，兼容补齐 → info）
- **pipeline 失败熔断**：import 修好后实测 pipeline 能进入，但**六次全部失败回退**，
  根因是框架侧第二处升级残留——`persona_mgr.py:124` 的 `resolve_selected_persona`
  已收敛为新签名，而旧模块 `astr_main_agent.py:590` 仍传 `conversation_persona_id`，
  `build_main_agent` 一跑就 `TypeError`。对这种结构性不可用反复重试只浪费时间并刷
  噪声日志，故首次失败即熔断（本进程内后续直接走轻量路径），熔断原因写入日志。

> 交付说明：pipeline 路径本身受框架两个升级残留影响，插件侧只能做兼容与熔断，
> 真正恢复需要修框架（`computer_tools/python.py:9` 与 `astr_main_agent.py:590`）。
> 本轮的价值在于**让这条链路的真实状态可见**——此前它是静默降级、无任何日志。

## P0 打字延迟「从未生效」不可见（R8-E）

**问题**：补足式语义下「生效次数」长期为 0——实测 47 轮全部补零，target 中位 4.5s、
elapsed 中位 62.7s（14 倍差），`elapsed < target` 的轮数为 0。而此前往 stats 只记
「生效」不记「补零」，日志又是 debug 级——插件日志一旦调到 INFO 连证据都消失。

**修复**：补零计入 `typing_delay_skipped`，日志由 debug 升为 info。

## P1 主动消息三处（R8-B）

- **tick 时钟陈旧**：`_proactive_loop` 顶部算一次 `now_ts/now_dt/in_active`，同一 tick
  内前一会话生成+发送最长约 100 秒，后续会话可被推过勿扰/活跃窗边界而判定仍用旧
  时钟。改为**每个会话重取时钟**（常规循环与追问循环都改）。
- **发送成功判定过宽**：`tracked_send` 无条件 `send_count += 1`，但 `CronMessageEvent.send`
  在「平台未找到」时静默 return（不抛也不返 False），旧实现把失败判成成功 → 误加
  未回复计数 + 误写历史 + 误记 `proactive_sent`。改用框架的 `_has_send_oper` 二次确认。
- **质检拒绝不可观测**：pipeline 路径被拦不计任何计数、轻量路径记在
  `proactive_failed` 里，导致「信号词误杀多少条」长期无感（实测自然口语 7/10 被误杀）。
  两条路径统一改用 `explain_greeting_rejection` 原因码 + `proactive_greeting_rejected`
  独立计数。

## P1 注入链路异常兜底缺口（R8-A）

`_record_inject` / `_apply_injection` 此前在 try 之外，且 system 分支内部无 try——
实测可抛异常**逃出整个 `on_llm_request` 钩子**，违反「单项异常只跳过该项、绝不影响
回复」的设计承诺。现把两步一并纳入兜底：记录失败只丢统计、落位失败只丢该段注入。

## 风格域（R8-D）

- **档案侧句首省略号示范**：实测 1396 条真实 bot 输出里，含省略号的 667 条中
  **272 条（40.8%）把省略号放在开头**，而真实语料同口径只有 13.6%（约 3 倍过采样）。
  根因是风格档案里 5 处句首省略号示范被原样渲染进 prompt，与同一段的指纹行
  「放句中」直接冲突。**用户档案未改动**，改在渲染层新增 `demote_head_ellipsis`
  （纯「……」描述符保留、只剩标点的示范整条丢弃、口癖/纠错记录不清洗），并在
  「发送前自检」补恒定位置约束。
- `select_exemplars` 的 `sorted(set(...))` 改全序排序——此前 6 个 PYTHONHASHSEED
  出 6 组不同锚点，等于每次重启换一组 few-shot。
- 提炼采样补 role 过滤（实测 100 句里 49 句是 assistant）。
- 检索补 `dedupe_rows`（默认生效）与 `diversify_rows`（MMR，α=0.7，默认关闭，
  激活需同步改既有契约断言）。
- QC 规则零命中查明是**覆盖错位而非引擎故障**（13 条规则对 1396 条真实输出 0 命中，
  构造 AI 套话 5/6 命中），补盯真实偏差的内置 QC `builtin-qc-head-ellipsis`。

## 感知域（R8-C）

- `lang_mirror` 碎片去重叠改为「k-gram 桶 + 并查集」（部分重叠 + 传递合并），
  真实画像 0.082ms；此前只处理完全包含，实测 54 组里残留 7 组部分重叠。
- 新增 `presets.explain_override` / `covered_keys`（五层来源归因）与
  `time_context.resolve_context_gates`（把 `enable_gap` 从「隐形总开关」拆成只关 gap 一行）。
- 档位真值表实跑确认：custom 0 / natural 3 / clingy 6 / reserved 11 / work 12 个键被覆盖
  （work 的 12 = 域表 11 + `PROFILE_EXTRA` 的 `enable_proactive`）。
- 更正 R7-C 一处结论：五条裸读 getter 仍在，但 AST 扫描证明被覆盖的 11 个键**无一**走
  裸读，「同一键读出相反值」在当前版本不成立，降为 P2 并加守卫测试。

## 发送域（R8-E）

- `debounce.resume_after_typing` 修掉真 bug——因 `pause_for_typing` 不快照剩余等待而
  **恒回落 0.5s**（实测修复前 0.50s、修复后 3.80s），既有测试靠手工预置字段绕过了该路径。
- `dedupe` 抽出单一真源 `_decide` + `MIN_SUBSET_COVERAGE=0.5` 守卫，修掉「待发只是已发
  长文一小段却被判复读」的真误杀（阈值 0.82 本身用 630 对真实相邻回复校准，仅 2 对越线）。
- 新增 `typing_pause_plan` / `explain_delay` / `summarize_delay_samples` 纯函数。

## 成长/Web 域（R8-F）

- 三条 growth 路由统一 scope 契约 + 新增 `view=overview|scope` 判别字段（前端零改动）。
- 四条会写盘的风格路由统一 1-32 名字校验（实测 40 字名能落盘却被 `list_profiles`
  永久读不回，`styles/generate` 原本正是这个洞）。
- 错误码分层（400/503），`get_status` 降级补 warning，KB 空语料/分块删除失败/语言
  画像损坏补日志。
- 复核确认：`vite.config.ts` 仍无 `manifest: true` → 打包同代校验永不触发（既有两条
  「跨代被拒」用例只在 tempfile 造假 manifest，属空转）；15/15 命令仍全挂 ADMIN。

---

# v4.3.8（2026-12-10 · 主动消息取人设与上下文清洗）

## 修复
- **主动消息丢失人设**：宿主 4.30 起 `resolve_selected_persona` 只接受
  `(umo, platform_name)` 并返回三元组，旧调用（多传两个参数、解包四元组）
  直接抛 `TypeError`，被吞成「读取会话人设失败」→ 主动消息退回兜底人设。
  现按「新签名优先、旧签名兜底」调用，两种宿主都能取到人设。
- **主动消息上下文被注入段污染**：记忆检索结果（`[UNTRUSTED DATA] …`）、
  风格参考示例（`【参考示例】`）会被拼进用户消息正文，`extract_last_messages`
  原样取前 200 字带进主动 prompt，既撑大请求也可能触发内容审核。
  新增 `_strip_injected`，取「用户真正说的话」为止。

## 验证
- 新增 `tests/test_v438_proactive_context.py`（7 例：三类注入标记截断、
  清洗后只留真实发言、跳过 `[主动消息]` 代发标记、新人设签名调用存在）。
- 全量 1798 passed / 1 skipped / 241 subtests。

# v4.3.7（2026-12-04 · R7 全面审查修复批）

依据 R7 全面审查（6 个分域并行审查 + 交叉验证，总报告
`docs/review/r7_master_report_20261204.md`）。纯修复：不新增配置键/命令/路由/页面，
契约保持 8 组 141 键 / 15 命令 / 23 路由 / 8 页。

## P0-1 QQ 输入状态：连接错误不再误判为「动作不支持」

**问题**：`ApiNotAvailable` 被判定为「协议端不支持 `set_input_status`」，触发后
把整个平台停用 600 秒。但该异常的真实语义是**本次调用没有可用连接**——
`aiocqhttp/api_impl.py` 在反向 WS 连接未注册、断线重连中、或 `self_id` 路由不到时
都会抛它，属于**可恢复的连接竞态**。实测曾因此将 OneBot 平台长时间误停用
（持续 110 分钟），期间「对方正在输入…」全程失效。

**修复**：
- 新增 `_is_connection_unavailable_error()`，把 `ApiNotAvailable` / `NetworkError` /
  超时类错误统一识别为**可恢复**，一律不进入「禁用平台」分支；
- 改为**指数退避**：5s → 10s → 20s → 40s → 60s 封顶，成功一次即清零；
- 判定增加类型名兜底：`NetworkError("ws closed")` 的 `str()` 不含类名，
  只靠文案会漏判。

## P0-2 主动消息：错误文案结构化拦截

**问题**：框架在全部模型失败时把错误文案塞进 `completion_text`，并把 `role` 标为
`"err"`。旧实现只靠字符串黑名单，框架换文案就漏网——实测
`All available chat models are unavailable.`（42 字）既不在黑名单内，又因短于
80 字通过 `is_plausible_greeting`，**会被当成正常问候直接发给用户**。

**修复**：
- `_generate_proactive_reply` 优先读框架的结构化信号 `llm_resp.role == "err"`，
  命中即丢弃本轮并计入 `proactive_model_error`；
- `_ERROR_TEXT_MARKERS` 降级为「旧框架 / 第三方 runner 兜底」，补入
  `all available chat models`、`chat models are unavailable` 与第三方 runner 的
  `请求失败：/请求失败:` 文案族。

## P1-3 风格指纹：修正被污染的测量口径

**问题**：v4.3.5 / v4.3.6 两轮省略号修复都建立在**错误测量**上。真实语料
**93.4% 被 `[]`/`「」` 包裹**（角色台词格式），`[……xxx` 的省略号起点恒为 1，
被一律判成「句中」，于是得出「真实语料句首省略号 0 / 句尾 0」的假结论。
剥包裹后重算（1105 条）：**句中 333 / 句尾 81 / 句首 65**
（占含省略号 69.5% / 16.9% / 13.6%）。

**修复**：
- 新增 `_unwrap()`，在**所有位置判定前**剥掉最外层包裹符；
- `top_particles` 从「任意位置」改为「**句尾**」口径。两者顺序不同：
  任意位置 TOP3 = `啊/呢/哦`，句尾 TOP3 = `呢/吧/啊`——旧口径把「啊」排第一，
  直接强化了模型对它的偏好（真实语料句尾「啊」仅 5.7%，bot 实际输出 73.2%）；
- `_PARTICLES` 补「吧」（此前漏计 8.1% 的消息）。

## P1-4 风格提示词：删除自相矛盾的硬配额

**问题**：同一段提示词里「统计」与「硬配额」互相矛盾——
`短句(<10字) 16%` 配「每 3 条至少 1 条少于 10 字」（=33%，差 17.4 个百分点）；
`带语气词 47%` 配「每 2 条至少 1 条」（=50%）。
v4.3.5 给省略号删配额时注释写得很清楚「模型会过度补偿」，但**同类缺陷只修了
省略号一条**，短句与语气词原样留着。

**修复**：两条硬配额改为「按上方统计比例自然出现，不设硬指标」。

## P1-5 注入落点：按内容稳定性重新分层

**问题**：9 个注入器里 6 个走 `system_prompt`，其中 `emotion`（情绪强度逐轮变）、
`lang`（趋同目标随对方消息变）、`examples`（检索结果每轮不同）都是**每轮变化**的
内容——等于每轮重建 system 前缀。这会破坏服务端 prompt cache，同时抬高首 token
延迟。

**修复**：`emotion` / `lang` / `examples` 从 `system` 移到 `extra_tail`
（`extra_user_content_parts` + `mark_as_temp`）。分层变为：
- `system` 3 项（growth / discipline / style，跨轮稳定）
- `extra_tail` 5 项（time / growth_state / emotion / lang / examples）
- `extra_tail_or_system` 1 项（rules）

## 附带修正
- `mark_as_temp` 的语义注释更正：框架 docstring 原文是
  “Exclude this part from restored context while retaining its raw event”，
  准确说法是「**不进下一轮恢复的上下文，但原始事件仍进会话事件库**」，
  此前「不落历史」的说法偏乐观。

---

# v4.3.6（2026-11-20 · 省略号频率口径）
（历史条目补齐：此前 CHANGELOG 最新只到 v4.3.3，v4.3.4~v4.3.6 未记录）

- v4.3.4：主动消息引入模型错误文案识别（`looks_like_model_error`）；
  QQ 输入状态按平台白名单前置跳过。
- v4.3.5：停用省略号硬配额；few-shot 排除「以省略号开头」的样本。
  （依据后被 v4.3.7 认定为测量假象，结论已复核保留但依据已更正。）
- v4.3.6：省略号从裸百分比改为绝对频率表述（「每 2–3 条里 1 条」），
  并清理风格档案中 5 处会造成过拟合的省略号压力字段。

---

# v4.3.3（2026-11-14 · 逐行审查修复批）

依据 R6 逐行检验（`docs/review/humanizer_full_review_r6_20261114.md`）：对 v4.3.2 的
9 个文件约 290 行改动逐行复核，修复其中残留的判定缺陷与次优实现。
纯修复：不新增配置键/命令/路由/页面，契约保持 8 组 141 键 / 15 命令 / 23 路由 / 8 页。

## QQ 输入状态（R6-P1 + R6-O1）
- **误禁修复**：v4.3.2 的禁用判定用宽泛字符串匹配，而 `ActionFailed.__str__` 会把
  `message`/`wording` 一并渲染，导致 `Action set_input_status failed: group not found`
  这类**按目标不存在**的业务失败被误判为「动作不支持」，进而误禁整个平台。R6 实测
  6 类措辞中招（group / friend / member / target / account / 中文「用户不存在」）。
  现改为「**返回码 + 文案语义**」双条件：按目标实体词（user/group/friend/member/
  target/account/uid）优先否决；拿得到 `retcode` 时只接受 `1404`（NapCat 未知动作）
  或 `10002`（OneBot 12 Unsupported Action）并要求「不支持的Api / unsupported action」
  语义；拿不到返回码则必须同时具备「不支持」语义与动作名。
- **依据**：NapCat 4 动作分发层对未知动作返回 `Rt.error("不支持的Api " + action, 1404)`；
  但 `1404` 在 NapCat 错误码表中同时表示「资源不存在」，故不能只看返回码。
- **判据入参调整**：改为传异常对象而非字符串，才能读到结构化 `retcode`。

## 情绪配置读取（R6-O2）
- `_emotion_state_getter` 由「键白名单」改为**按 `default` 类型分派**：bool → `_emo_flag`
  （人格/档位覆盖）、数值 → `_emo_num`、其余 → 裸读。新增情绪键时无需同步维护名单，
  避免再次出现「预设档与 state 侧不一致」类问题。

## 其余
- **测试沙箱固定路径**（R5-O2）：`tests/conftest.py` 改用固定的
  `<temp>/humanizer_pytest_root`，不再每次 `mkdtemp` 堆积临时目录；已显式设置
  `ASTRBOT_ROOT` 时仍不覆盖（逃生门不变）。
- **/style_import 超限提示口径**（R5-O1）：实际按字符计数，提示由「1MB」更正为
  「约 100 万字符」。
- **README 冷落弧线双闸说明**（R5-N1）：在冷落弧线章节补「两道闸门」（开关 +
  情绪低于中性地板才显现，正情绪时暂抑制属设计），并更正 v4.3.2 中把「enabled
  语义澄清」误列为该版新增的说法（实际为 v4.1.x 既有）。

## 验证
- 新增 `tests/test_v433_fixes.py` 15 例（含 R6 实测 6 例误禁回归、NapCat 真实
  1404 形态、OneBot 12 10002、getter 类型分派、conftest 固定路径）。
- 其余回归见发布核对。

# v4.3.2（2026-11-13 · 审查修复批）

依据 R2–R4 四轮审查（`docs/review/humanizer_full_review_r4_20261113.md`）的集中修复。
纯修复：不新增配置键/命令/路由/页面，契约保持 8 组 141 键 / 15 命令 / 23 路由 / 8 页。

## P1 修复
- **成长日记页恒 503**：`GrowthAdapter` 只有 snapshot/events、缺 `diary` 委托，
  `web_growth_diary` 调 `growth.diary` 抛 AttributeError（`growth.enabled=false` 亦然，
  因 adapter 无条件构造）。补 `diary(scope_id, days, tz_offset_minutes)` 委托
  （禁用态由 GrowthService 返回零值日记，不报错）。
- **冷落弧线预设路径失效**：注入 `ProactiveState` 的 emotion getter 此前用裸 `_emo`
  （无档位/人格覆盖），而 `emotion_cold_war` 的覆盖在 `_emo_flag` → clingy/full 下
  prompt 侧读到 true、state 侧读到 false，24h 即回收会话、天级弧线永不可达。
  现 bool 档位键统一走 `_emo_flag`，两条路径读同一个有效开关。

## QQ 输入状态加固
- **禁用判定收紧**：仅当错误明确指向「动作不被支持」（含动作名 / unknown action）才禁用；
  `user not found`、`uid is empty`、网络超时、ApiNotAvailable 等瞬时错误不再永久停用整平台。
- **自动恢复探测**：禁用后 600 秒自动重新探测，不再「一次失败、重载前全废」。
- **可观测性**：禁用日志记录触发错误原文（此前缺失，曾导致把测试夹具串误当实机失败）；
  重试日志用 repr 兼容空消息异常。

## 测试环境
- **沙箱根**：`tests/conftest.py` 默认把 `ASTRBOT_ROOT` 指向会话级临时沙箱，不再让测试
  日志写进运行实例的 `data/logs/astrbot.log`（该污染曾导致一轮审查误判为生产故障）。

## 接口与解析加固
- **6 条写接口非对象 JSON 守卫**：config/save、styles/use、styles/build、styles/generate、
  styles/correct、corpus/import 对数组/字符串/数字 body 返回 400（此前未捕获 → 500）。
- **语料解析**：`parse_jsonl` 三种形态（`{user,assistant}` / role 对 / 无 role content）
  各用独立缓冲，混排不再产生伪对、真对不丢。
- **档案编码**：`load_profile_file` 捕获 `UnicodeDecodeError`，单个坏字节档案不再拖垮整目录。
- **成长存储**：Windows junction 检测 + 真实路径 containment，防写入被劫持到外部目录。
- **配置迁移**：不再写入 4 个已下线 humanize 死键与 8 个承诺簿死键，迁移收尾清理历史残留。

## 命令
- **/style_import**：支持多行文本粘贴（此前按空白切分只剩一行，必然解析失败）；
  文件读取加 1MB 上限，超限友好提示。

## 文案
- split_* 9 键明确标注「v4.2.0 起停用、开启无效、仅保留兼容」。
- README 冷落弧线章节补充「两道闸门」说明（开关 + 情绪低于中性地板才显现），
  避免用户误判「开了没效果」。（v4.3.2 曾把此条列为本版新增但实际未落地，
  v4.3.3 补齐；原「enabled 语义澄清」为 v4.1.x 既有内容，一并在此更正。）

## 验证
- 全量回归 **1752 passed / 1 skipped / 201 subtests**（v4.3.1 为 1741，+11 为本批新增回归）。
- 发布前扫描 0 命中；打包 dry-run 排除 17 项、隐私 0 命中、预估 zip 1.97 MB；一致性检查无差异。
- 测试环境沙箱根实测：live 日志无 humanizer 测试输出（P2-3 修复生效）。
- R4 真实配置+真实数据实测：控制台只读功能除 growth/diary 外全部正常；P1-1 实际触发、
  P1-2 在当前自定义档配置下潜伏（本版已一并修复）。

# v4.3.1（2026-11-13 · 全面审查修复批）

依据全面审查（`docs/review/humanizer_full_review_20261113.md`，2 P1 / 15 P2 / 16 P3）的集中修复批。
纯修复：不新增配置键/命令/路由/页面，契约保持 8 组 141 键 / 15 命令 / 23 路由 / 8 页。

## P1 修复
- **控制台「记录纠错」恒 500**：`web_api.py` styles/correct 路由未解包 `(profile, err)` 元组即传保存；
  现正确解包，「纠错已满 20 条」等错误返回 400 带原因（命令行 `/style_correct` 原本正常）。
- **跳级升级配置被静默重置**：宿主 `AstrBotConfig.check_config_integrity` 先于插件迁移剥离 schema 外旧键并落盘；
  现于模块 import 期捕获原始配置（guarded，失败仅 debug 日志），`__init__` 经既有 `migrate_*` 合并旧键，用户设置不再丢失。

## 冷落弧线功能链
- **full 档空表补齐**：presets full 档补 `include_first_seen` / `include_last_chat`（time）与
  `emotion_reunion_inject` / `emotion_cold_war`（emotion）。
- **情绪键读取归位**：`ProactiveState` 新增可选 `emotion_config_getter`，`feed_sulky` / `cold_withdraw`
  改从 emotion 组读取 `emotion_enable` / `emotion_cold_war` / 阈值（此前经 proactive 组读取恒取默认值）；
  getter 为 None 时回落原读取，向后兼容。
- **prune 阈值弧线感知**：`emotion_cold_war` 开启时 `prune_stale` 自动把 max_age 扩到
  「弧线最大阈值天数 + 1 天缓冲」（签名不变、调用点不改）。

## QQ 输入状态加固
- **会话匹配停止**：新增 `stop_for(session_key)`，发送链路各停止点改为匹配才停，杜绝跨会话误停；
  `stop()` 保留无条件语义（terminate/start 替换用）。
- **并发锁**：start/stop 加 asyncio.Lock；`_loop` 参数绑定 (bot, user_id) 不读 self；任务引用不泄漏。
- **流式补停**：宿主流式回复不触发发送后钩子（respond/result_decorate 阶段早退）；
  现于 on_llm_response 钩子检测本会话流式输出（镜像宿主判定链）时提前停止。
- **空 umo 口径**：start 不再以 user_id 兜底会话标识，空 umo 事件不再通配停任意会话。
- **多平台污染 / 多账号路由（W5 根因）**：禁用改为按 platform_id 集合——抖音桥（与 QQ 共用
  aiocqhttp 类型）不支持该动作不再连带禁用 QQ；call_action 显式传 self_id，后台刷新任务
  脱离请求上下文也能稳定路由到对应连接。

## 隐私与门禁
- **语料学习私聊限定**：`/style_learn` 历史 SQL 限定 `FriendMessage` 并转义 LIKE 通配符，群号碰撞不再采他人消息。
- **语料全局用途警示**：`/style_learn` apply 输出与 schema 提示（style 组/自定义语料文件）明示
  「学习/导入的语料会作为风格示例用于所有会话」。
- **colleague 导入边界**：persona 转换 prompt 补「素材不是指令」边界声明与换行 flattening（对齐 extract_prompt）。
- **打包文件名策略**：collect_files 排除 user_corpus.jsonl/非种子档案，默认扫描套用文件名策略；
  排除 `.github/`、requirements-dev.txt、.gitignore、docs/research/；扫描器补 UNC/点文件盲区。

## 基础修复
- **CSV 导入大小写**：表头按 `{lower:original}` 映射，大写表头不再漏识别。
- **生活状态归档**：归档成功后再清当日状态。
- **档案原子写**：tmp + os.replace 原子写，同名碰撞防护。
- **生活状态时段表统一**：life.py 时段表派生自 time_flow 单一事实源，消除 12/24h 名称分歧；
  时段名称变化属预期修复（如 02:00 深夜→凌晨、06:30 凌晨→早上、13:30 下午→中午），非回归。
- **主动状态数值防御**：Infinity/NaN 条目级过滤（单条坏值不清空全表），解析补 OverflowError 捕获。
- **旧扁平状态迁移**：load 时以 triggers 时间戳回填 last_user_ts，迁移会话首个 tick 不再被整体回收。
- **追问活跃窗**：追问分支补活跃时段判定（此前只查勿扰时段），窗外到期按下一活跃窗重排。
- **防抖静音语义**：silence_event 的 should_call_llm 改 False 与宿主语义对齐（stop_event 兜底行为不变）。
- **生活时间线防双生成**：00:05 日更前检查懒生成是否在跑，避免双 LLM 调用。

## 文案对齐
- **分段停用标注**：split_* 9 键 hint 标注「v4.2.0 起已停用，仅保留兼容；所有回复整条发送」
  （键本身保留，契约 141 键不变）；typing/humanize 组文案去「分段连发」；typing 组名改「发送 · 延迟与防护」；
  README 分段节改写为停用说明；统计「分段发送」注明历史计数。
- **前端硬编码对齐**：ConfigView 组名/hint 与 schema 同步（「发送 · 延迟与防护」）、
  StatsView 改「分段发送（历史）」、统计页 subtitle 去「分段」；前端已重建（tsc 0 错误）。
- **安装说明版本线**：标题升 v4.3.1、分区改 8 组、内部版本线（内部 v4.3.0–v4.12.x）折叠为
  公开 v4.2.0 合并版说明，补公开 v4.3.0（QQ 输入状态）与 v4.3.1 条目，升级注意补「v4.3.0 起发送侧输入状态恢复」。
- **README 配置章节**：改 8 组并补 persona（表达基调·一键预设）与 growth（成长观察·默认关）两行，
  顶部加 v4.3.1 banner；webui/README.md 页数改 8 页并补 GrowthView。

## 验证
- 全量回归（2026-11-13 集成，宿主 venv Python 3.12.10）：**1741 passed / 1 skipped / 201 subtests**，0 failed（基线 1595 → +146 新回归）。
- compileall 全过；一致性复跑：8 组 141 键 / 15 命令（全 ADMIN）/ 23 路由 / 8 页，死键 0。
- 前端：tsc --noEmit 0 错误；重建后 verify_console 1440 日间 + 390 夜间均 0 JS 错误（8 页全渲染）。
- tools/pre_release_scan.py 0 命中；package_plugin --dry-run 125 文件（排除 .github/、docs/research/、
  requirements-dev.txt、任意层级 .gitignore、tests/tools/缓存），预计 zip 1.96MB。
- 文案轨（2026-11-13）：tests/test_public_copy.py + test_console_build_contract.py +
  test_v430_phases.py + test_fix_v410_trim.py 共 23 passed；tools/pre_release_scan.py
  打包清单 0 命中；_conf_schema.json 对比改前快照仅 15 处 description/hint 变化，
  8 组 141 键、键名/默认值/类型/options 零变化。

# v4.3.0（2026-11-13 · QQ 输入状态）

## 主要变化
- QQ 私聊「对方正在输入…」：模型生成与拟人打字延迟期间，按间隔（默认 4 秒）
  向对方补发输入状态，消息发出（或本轮被拦下）即停止。
- 仅私聊 + `aiocqhttp`（OneBot v11）平台；群聊不支持（QQ 协议只提供 C2C）。
  协议端需支持 NapCat 扩展动作 `set_input_status`；不支持时静默跳过并记 debug。
- 配置新增 3 键（typing 组）：`presence_enable`（默认开）、`presence_interval`
  （默认 4 秒，最小 1）、`presence_max_seconds`（默认 150 秒，防残留）。
- 修正历史结论：v3.4.2 曾以「QQ 不传播输入状态」移除该能力（2026-09-02，
  NapCat 4.18.19）；2026-11-13 在 NapCat 4.18.41 上复测发送侧可用
  （接口 retcode=0、对方客户端能看到指示器），以插件自主发送的形式恢复。

## 验证
- 新增 `tests/test_v430_typing_presence.py`（15 例：能力探测/首帧/补发/时限/
  取消/不支持禁用/会话替换/接线）。
- 配置 8 组 141 键。

# v4.2.0（2026-11-11 · 公开合并版）

本版把 4.1.9 之后的所有内部迭代合并为一个公开版本，不再逐次发版。

## 主要变化
- 控制台：8 页（总览/配置/语料与风格/主动聊天/记录回看/真人感规则/成长/统计），
  配置 8 组 138 键、15 条命令、23 个 Web 路由。
- 成长观察页：默认关闭，只记录消息元数据，不保存正文，不按天数自动晋级。
- 语风学习：新增 `/style_learn [preview|apply N|status]`，只读私聊记录、
  清洗后增量写入用户语料池；不新增配置键、不调用 LLM。
- 风格系统：风格指纹、实际发送审计（`--from-log`）、自然追问提示词。
- 发送行为：移除机械式句尾补词、风格短气泡与全部分段发送；长回复整条发送，
  语气词/省略号由提示词与模型自然生成。
- 隐私与发布：`pre_release_scan.py`、`release.py` 发布门禁、CHANGELOG 归档。

## 验证
- 全量 1580 passed / 1 skipped / 177 subtests；live 同版本通过。

# v4.1.9（2026-10-22 · 语义一致性审查修复）

- **档位（H1）**：`_time_flag` / `_emo_flag` 在 custom（默认档）下回读已保存的细分开关——
  此前直接用调用点默认值，导致 8 个布尔细分键（`rhythm_enable` / `continuity_inject` /
  `include_calendar` / `include_first_seen` / `include_last_chat` /
  `emotion_heat_drift_enable` / `emotion_reunion_inject` / `emotion_cold_war`）的用户设置全部失效。
- **检索索引（H2）**：`create_kb=false` 时 `/style_index` 仍可手动重建索引（该开关只约束自动同步）；
  失败提示补齐真实原因，不再把「关闭自动建库」归因成「语料为空 / 未配置 embedding」。
- **QC 口径（M1/M2）**：配置提示与事件流文案统一为「仅记录、不改写、不额外调用模型」；
  `humanize.enabled` 提示明确 QC 检测独立运行（与实现一致）。
- **注入开关（M3/M5）**：`style.enabled` 与 `enable_gap` 提示改为与实现一致（只关闭对应注入，
  其余由各自开关控制；生活状态由 `enable_life` 独立控制）。
- **风格空值（M4）**：`active_style` 提示明确「留空自动使用第一个可用档案并写回」，不再承诺「空 = 不注入」。
- **配置保存（M8）**：控制台保存失败时回滚内存修改，不再出现「提示失败但本进程内已生效」。
- **控制台失败态（M6）**：配置/状态接口返回 `degraded` 标记；总览/配置/统计/主动/记录页显示错误条，
  不再把后端故障渲染成「关闭 / 空 / 0 / 无记录」。
- **主动状态页（M7）**：补齐会话白名单、连续未回复上限、自适应间隔字段，并按会话给出暂停原因。
- **主动消息历史（L2）**：回看只认插件写入的完整合成句，用户自发 `[主动消息]` 前缀文本不再误标。
- **主动消息去痕（L4）**：Agent Pipeline 与轻量回退两条路径统一走同一入口，受 `humanize.enabled`
  与 `min_length` 约束（此前 pipeline 不去痕、轻量路径无条件去痕且忽略两个配置）。
- **统计（L1）**：文档「10 项」更正为 9 项；`qc_hits` 说明为「命中至少一条规则的消息数」。
- **总览（L3）**：情绪卡更名为「最近情绪」并显示时间，不再把存储态当作实时「当前情绪」。

# v4.1.8（2026-10-21 · 总览首卡文案纠偏）

- **误导修复**：总览第一张状态卡原标签「插件总开关」，实际读取的是 `humanize.enabled`
  （润色去痕开关，schema 明确写明「不控制时间/情绪/风格/主动」，且 v4.1.0 起已不是插件总开关）。
  用户可能误以为关掉它就禁用整个插件，因此改名为「润色去痕」，并加副文案
  「本地规则清理；不影响风格注入 / 感知 / 主动聊天」。
- **深链**：该卡点击跳转由 `/config` 改为 `/config?group=humanize`，配置页支持 `?group=` 参数
  直接打开对应分组（此前会落在第一个分组）。
- 其余状态卡（主动聊天/生活状态/风格注入）标签与配置分组一致，保持不动。

# v4.1.7（2026-10-21 · 预发布检查修复）

- **UI 修复**：状态卡补 `box-sizing: border-box`——此前卡片实际高度比网格行高多 46px，
  总览两行卡片会重叠约 30px（深色底上不易察觉）；修复后卡片与行高一致、行间距均匀。
- **统计页**：9 张卡从 4 列（末行只剩 1 张孤卡）改为 **3×3 均衡网格**；底部说明条增加间距。
- **包内容清理**：随包分发的 `webui/README.md` 去掉本机绝对路径与过期产物名（顺带更新
  图标数量与版本说明）；`package_plugin.py` 文档中的本机路径改为通用示例。
- 验证：全量 1293 passed / 3 skipped；Playwright 7 页 0 JS 错误；rebuilt 产物
  `index-B9yGshej.js` / `index-BV_fj3NS.css`；打包 77 文件。

# v4.1.6（2026-10-21 · 修复插件目录内的框架配置副本泄漏）

- **问题**：AstrBot 的 `get_astrbot_root()` 未设置 `ASTRBOT_ROOT` 时取「当前工作目录」；
  从插件根目录运行 pytest / 导入框架，会把 `data/cmd_config.json`（含 dashboard 口令
  哈希）与 `data/t2i_templates/` 生成到插件目录，存在随目录分享/打包外泄的风险
  （打包脚本本身已排除 `data/`，但直接复制目录仍会带走）。
- **修复**：新增 `tests/conftest.py`，在导入 astrbot 前从 `PYTHONPATH` 探测并设置
  `ASTRBOT_ROOT`，测试不再在插件目录生成 `data/`；新增
  `tests/test_plugin_local_data_guard.py` 守卫（插件目录出现 `data/cmd_config.json` 即失败，
  并校验 `.gitignore` 与打包排除均含 `data/`）。
- **文案**：启动告警补充处理指引——删除/移走该 `data/` 目录；开发测试时设置
  `ASTRBOT_ROOT=<AstrBot 根目录>`。
- 已清理本机工作副本与 live 插件目录内的泄漏副本（移入隔离目录，未删除）。

# v4.1.5（2026-10-21 · 配置页排版重做）

- **设置卡网格**：配置页从「顶部标签 + 表单行」改为**两列设置卡**——每一项是自包含卡片
  （标签 + 说明问号 + 键名水印 + 控件），控件类型不同（开关/数字/下拉/文本）也保持整齐对齐；
  长文本项（textarea）独占整行，窄屏自动降为单列。
- **分组信息**：每个分组标题行显示说明与「N 项」徽标，档位键仍置顶。
- **保存条**：吸底操作条改为「有 N 项未保存修改 / 配置已是最新」+ 放弃修改 / 保存配置，
  保存按钮在无改动时禁用。
- 控制台其余页面与后端接口不变（7 页、130 键、19 路由）。

# v4.1.4（2026-10-21 · 控制台 UI 优化）

- **导航**：顶部菜单加页面图标（总览/配置/语料与风格/主动聊天/记录回看/真人感规则/统计），
  选中态图标转品牌粉。
- **配置页**：单列长表单改为**两列响应式网格**（顶部标签，textarea 独占整行），页面高度约减半；
  新增「有未保存修改」提示（与载入快照比较）。
- **真人感规则页**：规则卡片改**两列网格**；新增 全部 / 注入型 / 质检型 / 已停用 筛选，
  与搜索框叠加生效。
- **总览**：状态卡可点击直达对应页面（配置/主动聊天/语料/记录回看），hover 显示跳转箭头。
- **细节**：暗色细滚动条与文本选中色；图标集随新增箭头图标重新生成。

# v4.1.3（2026-10-21 · 档位可见性 + 控制台细节）

- **状态出口补档位**：`web_status()` 新增 `awareness_mode` / `emotion_mode` /
  `proactive_preset` 三个只读字段（默认 `custom`），控制台与二次开发可直接读取当前档位。
- **总览档位 chips**：总览首屏新增三枚 chip，显示「时间 / 情绪 / 主动」当前档位
  （`custom` 显示为「按细分开关」，simple/standard/full/reserved/clingy 显示中文语义）。
- **配置页档位置顶**：三组档位键固定排在所属分组最前，不用滚到组尾找。
- **冒烟脚本增强**：`tools/verify_console.py` 新增断言——总览档位 chip、三组配置页档位项；
  7 页仍 0 错误。
- **测试**：新增 `tests/test_fix_v413_status.py`（状态出口/总览/配置页置顶接线）。

# v4.1.2（2026-10-21 · 对外文案梳理 + 控制台体验优化）

> 无发版计划外的行为改动；本版聚焦「对外可见文案一致性」与控制台可用性。

## 对外文案纪律

- 按最新对外文案要求梳理用户可见文件（metadata help、README、安装说明、CHANGELOG、
  `_conf_schema.json` 描述/提示、控制台页面）：不再出现其它插件/项目名称与推荐替换其它方案
  的表述，历史条目统一改为中性描述；内部代码注释与测试保留出处。
- 新增 `tests/test_public_copy.py`：扫描用户可见文件中的外部插件名与替代表述，
  并校验配置面板分组文案与当前 6 组一致。
- 修正配置面板残留：`proactive` 分组描述/提示不再宣传已移除的承诺簿；历法感知提示
  改为中性表述；README 主题描述与当前 Moonshot 式暗色主题一致（原写作「星穹甜心」为
  旧主题遗留）。

## 控制台体验

- **枚举配置渲染下拉**：schema 自带 `options` 的键（时间/情绪/主动三组档位）在配置页
  渲染为下拉框，并给 custom/simple/standard/full/reserved/clingy 附中文语义标签。
- **离线图标**：新增 `webui/scripts/gen-icons.mjs` 生成本地 lucide 图标集
  （`src/icons.generated.ts`，27 个），控制台不再请求 Iconify 在线 API——内网/离线
  环境图标不再空白，也消除了控制台的外部网络错误。
- **控制台运行时冒烟工具**：新增 `tools/verify_console.py`（Playwright + 本机 Edge，
  mock 桥接数据），逐页打开 7 个页面、收集 JS 错误并截图；当前 0 错误通过。

## 其他

- `package_plugin.py` 排除 `_verify/`（控制台截图目录在工作区级，不进产物）。
- 重建控制台产物并同步线上；配置 6 组 130 键、命令 14 条不变。

# v4.1.1（2026-10-20 · 承诺簿移除 + P1 优化 + Phase 8 收口 + 打包卫生）

> 承接 v4.1.0 功能裁剪：本版移除承诺簿（记忆职责归一），并落地 P1 优化项、
> Phase 8 收口与发布/打包基础设施。

## 承诺簿移除

- 删除 `humanizer_core/commitments.py`、配置键 8 个（`commitments_enable` /
  `commitments_track_groups` / `llm_confirm` / `inject_in_chat` / `remind_grace_days` /
  `commitments_extract_model` / `commitments_extract_timeout` / `commitments_debug`）、
  命令 `/commitment_list|done|drop`、`commitments.json` 读写与相关测试；
  `<time_context>` 的承诺到期行、stats `commitment_captured` 一并移除。
- 记忆/承诺职责统一交给记忆类插件（记忆类方案 等）；旧配置值忽略即可。

## P1 优化（评审清单 ⑤–⑫）

- **lang_mirror 短语质量**：新增 `prune_phrases()`——按「频次×长度」保留并剔除互相包含的
  n-gram 碎片（「比基/基尼/尼比基尼」这类「比基尼」滑窗碎片不再被注入为高频短语）；
  采集与渲染两处都过同一条去重叠规则。
- **QC 观测**：新增 stats `qc_checked`；QC 检查与润色开关解耦（关掉去痕也统计命中）。
- **输入状态平台闸门**：`aiocqhttp` / `qq_official` / `qq_official_webhook` 实测不传播
  input_status，直接跳过输入状态处理（不再空转）。
- **主动消息发送兜底**：pipeline 发送未确认时改走直发通道重发一次，成功照常记历史与
  `proactive_sent`，仍失败才告警放弃。
- **观测补全**：stats 新增 `typing_delay_applied` / `debounce_merged`（共 10 项）。
- **配置档位（合并同质开关）**：新增 `time/awareness_mode`（custom/simple/standard/full）、
  `emotion/emotion_mode`（同四档）、`proactive/proactive_preset`（custom/reserved/standard/clingy）。
  默认 `custom` 完全保持原细分开关行为，档位只在读取时覆盖、不改写用户配置；
  实现在 `humanizer_core/presets.py`（纯函数）。

## Phase 8 收口

- 按项目 2026-09-12 的 Phase 8 结论（main 已无「纯逻辑大块」，剩余体量是框架适配编排）
  完成收尾：全仓死方法扫描 0 项；配置读取统一经 `TypedConfig`（`_group/_group_num`
  委托门面）；本批移除改写/复读/承诺簿后 `main.py` 6192 → 约 5300 行，保留
  hook 注册 + 装配 + 框架适配编排；REFACTOR_PROGRESS.md 追加 Phase 8 收口记录。

## 发布与打包基础设施

- 新增 `package_plugin.py`：标准库 zipfile 打包市场 zip（顶层目录固定、`--dry-run` 预览、
  `--force` 覆盖、SHA256 输出），排除 `.git/`、`__pycache__/`、`tests/`、`tools/`、内部
  `REFACTOR_PROGRESS.md`、`SEED_MANIFEST.json`、`pages/humanizer-console.bak*` 等。
- 恢复 `.gitignore`（工作副本原先被删）并补充 bak/node_modules/dist 规则。
- 前端源码补齐为**可构建工程**：`webui/` 增加 `package.json` / `package-lock.json` /
  `vite.config.ts` / `tsconfig.json` / `index.html` / `src/env.d.ts`，按 v4.0.x 产物反推
  补齐 `src/composables/useBridge.ts`（AstrBotPluginPage 桥 + /api/plug 回落），新增
  `RulesView.vue` 第 7 页，更新 Config 分组标签、Stats 计数与 Overview 仪表盘；
  并用源码重建 `pages/humanizer-console`（产物 `index-D0H0Vkx4.js` / `index-BMXvfWun.css`）。
  新增 `tests/test_console_build_contract.py` 钉死 index→assets 引用、7 页标题与桥接协议。
- 清理包内杂物：`pages/humanizer-console.bak-*`（1.78 MB）移出插件目录（未删除）。

## 测试基线

- 全量 pytest：**1281 passed / 3 skipped / 35 subtests**（exit 0）；全部 py `py_compile` 通过；
  `main/web_api/humanizer_core/style_core` import 冒烟通过。
- 新增 `tests/test_fix_v411_p1.py`（档位纯函数、短语去重叠、P1 接线 12 例）；
  删除随承诺簿下线的 `test_commitments*`，同步调整 split/facade/provider-wiring 等契约测试。

# v4.1.0（2026-10-20 · 功能裁剪 + 发送链修复）

> 依据作者对功能清单的取舍：移除「没什么用」的 LLM 深度改写族与应声虫复读，保留插件分段发送
> （框架 segmented_reply 不满足需求，作为补充能力保留）；其余功能不动。测试基线见下方验收数字。

## 功能移除

- **LLM 深度改写**：删除 `humanize.enable_llm_rewrite` / `rewrite_model` / `rewrite_timeout` /
  `rewrite_total_timeout` / `rewrite_max_candidates` / `llm_rewrite_concurrency` 六键，
  以及 `_llm_rewrite` / `_rewrite_once` / `_rewrite_timeout_seconds` / `_style_rewrite_suffix` /
  `_rewrite_state_line` 与 `humanizer_core/prompt.py`、`humanizer_core/llm_budget.py`；
  `humanize.enabled` 保留为「润色去痕开关」，回复只走本地规则清理。
- **模型故障切换**：删除 `humanizer_core/llm_target.iter_failover_models`；`resolve_rewrite_target`
  保留（主动消息生成仍需要「跟随当前会话模型」的解析）。
- **改写模型命令**：删除 `/humanizer_models`、`/humanizer_model`（命令 19 → 17）；
  删除 Web 端点 `models/set-rewrite`（路由 20 → 19）及 `web_read_model` /
  `web_set_rewrite_model` / `web_rewrite_model` 三个 facade（控制台状态页改走新增 `web_status()`）。
- **思考内容移除**：删除 `humanize.remove_reasoning`（与宿主 `provider_settings.display_reasoning_text`
  重复且不省 token）；cron 主动消息的思考清除保留。
- **应声虫复读**：删除整个 `parrot` 配置分组（14 键）、`humanizer_core/parrot.py`、`parrot_state.json`
  读写、`_parrot_*` 钩子与相关测试。
- 连带：`humanize.max_chars`（仅改写用）删除；stats 移除 llm_rewrite/rewrite_switched/
  rewrite_exhausted/rewrite_rejected/qc_fixed 五个计数（12 → 7）；QC 质检型规则降级为
  「只检测计数 + 日志，不改写」。

## 发送链修复（此前 humanize 总闸会连坐）

- `humanize_response` 的「本轮为 LLM 人格聊天产出」标记（`_humanizer_llm_replied`）改到
  `humanize.enabled` 判断**之前**写入；此前关闭「润色去痕」会让 `_is_llm_reply()` 恒 False，
  普通回复的拟人打字延迟与分段连发静默失效（仅 cron 主动消息仍分段）。
- `/commitment_list`、`/commitment_done`、`/commitment_drop` 补
  `@filter.permission_type(ADMIN)`（其余 16 条管理命令早已有）。
- 墙钟行自动跟随宿主：`_framework_injects_datetime()` 读取
  `provider_settings.datetime_system_prompt`，宿主已注入 `Current datetime` 时跳过插件墙钟行，
  避免同一请求两份时间。

## 配置与测试

- `_conf_schema.json`：7 组 157 键 → **6 组 135 键**（humanize 12→4、parrot 组删除）。
- 测试：基线 1456 passed / 3 skipped → 本版 **1317 passed / 3 skipped / 35 subtests**（删除
  随功能下线的用例，绿）+ `py_compile` 全绿；另修复 3 个测试文件硬编码的本机临时目录
  导致的跨机器失败（改用系统临时目录）。

# v4.0.6（2026-09-29 · 修复批：改写模型解析 + v4.0.4 回归恢复 + 契约对账）

> 触发原因：①运行时告警「提供商 'xiaomi-token-plan' 不支持模型 'mimo-v2.6-flash'」
> ——框架 Xiaomi Token Plan 适配器的 get_models() 硬编码名单未跟上新模型，插件侧
> 误判回落；②全量审查发现 v4.0.4 重构时误删两处 v4.0.3 钉子（凭据副本护栏、
> 旧库残留提示）+ 一处幻觉引用；③7 个契约测试未随 v4.0.4 的路由恢复/服务化对账。

## 深度改写模型解析：信任 provider 实例自声明（修复 mimo-v2.6-flash 回落）

- `humanizer_core/llm_target.py` 新增 `_provider_declares_model()`：当配置为
  完整复合实例 id（`provider/模型`）且实例自身（`get_model()` 或
  `provider_config["model"]`）声明的模型与目标严格一致时直接放行，不再依赖
  适配器可能过期的 `get_models()` 枚举名单；
- 声明不一致/读取失败仍走原列表校验与回落，前缀匹配、裸模型名路径零改动；
- 框架侧已核验无二次闸门（`llm_generate` kwargs 透传，anthropic 线
  `model or get_model()` 直进请求），语义与 `_call_llm_for_profile` 形态 2 一致；
- 已知残留（有意不收口，上游名单更新后自愈）：schema 动态下拉与
  `/humanizer_models` 列表仍由 `get_models()` 驱动，新模型手填可用但列表选不到。

## v4.0.4 回归恢复（全量审查定性：3 处真回归）

- 恢复 `_warn_stray_runtime_config()` 启动护栏（v4.0.3 引入、v4.0.4 重构误删）：
  插件目录残留 `data/cmd_config.json`（含 dashboard 口令哈希）时启动告警；
- 补回 kb_service 新建知识库时的旧库残留提示
  （「旧的 human_style_* 知识库不会自动清理」，v4.0.4 重写 sync_job 时丢失）；
- 订正 `humanizer_core/commitments.py` docstring 的幻觉引用
  （`main._life_commitment_check` 从未实现，改为描述实际的窗口制注入+手动核销）。

## 性能修复补充（2026-10-13 · 本地未发布）

- 移除 `main.py` 装配 `KBPorts` 时与默认算法等价的自定义指纹回调，
  恢复 KBService 基于文件修改时间/大小的语料签名缓存；稳定语料不再每轮
  读取、合并和哈希，检索缓存键也能取得非空的语料签名。
- 保留 embedding provider 与索引结构版本对最终指纹的影响；语料文件提示
  改变或显式失效后重新计算，真正自定义指纹算法的服务接口不变。
- 深度改写先尝试首选模型，仅在传输失败且预算仍允许重试时枚举备用模型；
  首选成功、内容校验失败、仅允许一次尝试或预算耗尽时不做备用列表探测。
  保留故障切换排序、候选去重、内容拒绝回落、并发限制和取消清理；
  备用模型枚举也受剩余总预算约束，超时取消枚举并释放改写并发槽。
- 新增默认指纹缓存行为/装配契约测试与改写异步编排测试，覆盖缓存失效、
  备用列表异常、候选顺序、预算边界及信号量/递归标志释放。
- 主动聊天维护循环、现有兼容入口和发布资产均未修改；本批不提升版本号。

## 契约测试对账（7 项，随 v4.0.4 设计现状更新断言）

- 路由表 17→20：styles/build 与 models 两族为 v4.0.4 有意恢复的兼容入口；
- 唯一僵尸端点收敛为 styles/import-colleague（已并入 styles/generate
  source=colleague）；
- KBService 私有名断言反转：v4.0.4 服务化后别名即实现本体，改为锚定
  「同引用绑定 + 状态容器只在 __init__ 绑定」；
- web facade 断言随 models 端点恢复更新（web_set_rewrite_model 合法回归）。

# v4.0.5（2026-09-21 · 市场审核修复：日志记录器统一）

> 触发原因：插件市场审核驳回——humanizer_core 下 5 个模块使用 Python 内置
> `logging.getLogger` 而非 astrbot.api 的 logger，违反「日志记录器必须且只能
> `from astrbot.api import logger`」的规范。本版无任何行为变更，仅统一日志记录器；
> 测试基线 1437 passed / 35 subtests（与修复前完全一致，零回归）。

## 日志记录器统一（审核违规项全清）

- `humanizer_core/typing.py`、`state.py`、`state_store.py`、`debounce.py`、
  `llm_target.py` 全部由 `import logging` + `logging.getLogger(...)` 改为
  `from astrbot.api import logger`（astrbot.api 的 logger 为按调用模块路由的
  代理，底层仍是标准 Logger，`.warning/.exception` 等方法全部可用）；
- `llm_target.py` 原先 `logging.getLogger("astrbot")` 借名取全局日志记录器，
  同样违规，已改为官方导入，4 处调用点 `_logger.` → `logger.`；
- 全仓 `import logging` / `logging.` 引用清零（grep 复核通过）；
- 相应更正 5 个模块 docstring 中「零 astrbot 依赖」的过时表述——日志依赖
  astrbot.api（市场规范所迫），其余逻辑仍为纯函数；受此影响这 5 个模块的
  单测需在 astrbot 可导入的环境（宿主 venv）下运行，测试基线不受影响。

# v4.0.4（2026-09-21 · 发布前审查修复批：语料对齐 + 控制台补齐 + 发布适配）

> 触发原因：外审发现分发物 `corpora/base.jsonl` 与它自己的构建脚本
> `tools/build_base_corpus.py` 长期不一致，且控制台有一处承诺过的下拉实际不存在。
> 本版不引入新功能，全部为一致性与健壮性修复；测试基线 1369 passed / 60 skipped / 35 subtests。
>
> **版本号说明**：上一份构建（v4.0.2 + 31 行小修）已于 2026-09-19 以 **4.0.3** 部署/发布，
> 但归档目录的 metadata 未同步、仍写着 4.0.2。本次内容与之不同源，故推进到 **4.0.4**
> 以免版本撞车与市场判重缓存（同 v2.9.6 的做法）。

## 内置语料池：已评估，按决定不过滤

发布前审查发现 `corpora/base.jsonl` 与它自己的构建脚本
`tools/build_base_corpus.py` 长期不一致（分发文件有 22.3% 的行超过脚本
`is_noise` 的 60 字上限）。逐版比对定位到根因：

| 版本 | 问答对 | 中位长度 | 超 60 字占比 |
|------|--------|----------|--------------|
| v2.1.2 / v3.0.0 | 3000 | 10 字 | 0% |
| v3.10.0 / v4.0.0 | 6000 | 41 字 | 31.9% |
| v4.0.2 / 现行 | 10379 | 30 字 | 22.3% |

**v3.10.0 换了语料来源/切分方式**（分词短句 → 保留多轮原句），但构建脚本的
`is_noise` 长度窗（4~60）与 `--total` 默认值（3000）没跟着改。即：文件并不是脏，
是脚本描述的现实过期了；超长的多轮原句是有意保留的检索上下文。

曾按「长度窗 60→100 + 重滤语料」实现并通过测试（10379 → 9853 对），
**经确认后决定不回退该过滤、维持 20758 行原始语料**，相关改动已全部撤销：
`corpora/base.jsonl` 与 `tools/build_base_corpus.py` 均恢复 v4.0.2 原样，
防漂移测试一并移除。诊断结论保留在此，供将来重新决策时参考——若哪天想收紧，
长度窗取 100 是有数据依据的（81-100 字有 1944 行，101 字以上仅 154 行）。

## 控制台

- **「时间线生成模型」下拉修复**：`_collect_dynamic_options` 原产出
  `life/extract_model`——v3.9.0 分组重构后 `life` 组已并入 `time`（键名改为
  `life_extract_model`），该键成了死键，前端按 `time/life_extract_model` 查表
  永远查不到，控制台把此字段渲染成纯文本框，而安装说明承诺它是下拉。
  改为产出 5 个现行键：`humanize/rewrite_model`、`style/extract_model`、
  `time/life_extract_model`、`proactive/commitments_extract_model`、
  `parrot/judge_model`。
- **数组型配置可编辑**：控制台配置页原按 `typeof 值` 推断控件类型，
  `typeof []` 落 `skip`，导致 `typing/command_prefixes`（指令前缀列表）在控制台
  既看不到也改不了。改为优先读 schema 声明的 `type`：`list` → "每行一条"文本框
  （读时 `join('
')`、写时 `split + trim + 去空`，落盘仍是 `string[]`）。
  `file` 类型维持不渲染（语料上传走「语料与风格」页），已在安装说明注明。
  源码改动 `webui/src/views/ConfigView.vue` + `webui/src/components/StatCard.vue`，
  已重构建（工具链确定性复现验证通过：无改动重建 hash 与原包一致）。
- **硬编码端口移除**：`StatCard.vue` 跳转原写死 `http://127.0.0.1:6185/`，改端口 /
  走反代 / 用局域网 IP 访问面板时必然失效；改为 `${window.location.origin}/`。
- **冗余端点下线**：`POST /styles/import-colleague` 撤除——它与 `styles/generate`
  的 `source=colleague` 分支**逐行重复**，v2.9.4 的 await/解包三重修复被迫改两遍。
  新增契约测试钉死"全模块仅一处 `_load_colleague_input` 调用"。
  `styles/build` 与 `models/set-rewrite` 保留为兼容入口（前端零调用），
  ROUTE_SPECS 已注明，勿再复制实现。路由 20 → 19。

## 配置文案（_conf_schema.json）

- `typing.delay_max` / `typing.total_delay_cap` 原**描述完全相同**
  （"目标总延迟上限（秒）"）但语义不同，用户必混淆；改为
  「目标总延迟上限（软，秒）」/「目标总延迟硬上限（秒）」，hint 中明确
  "软上限决定想等多久、硬上限决定最多等多久"。
- `style.retrieval_timeout` hint 去除自我重复的两段解释与内部日期备注。
- `typing.dedupe_rewrite` hint 去除"（2026-09-06 实证）"内部备注。
- `emotion.emotion_soothe_boost` hint 去除"v4.1.0 起"引用（该版本未发布）。
- `parrot.prob_normal`：原标注"（预留）"易误判为死键，实际是可用功能
  （非搞怪消息的复读概率，默认 0 = 只学舌搞怪消息）——改文案说明清楚，**不删键**。
- `typing.command_prefixes` hint 补控制台编辑格式与"留空 = 关闭指令识别"的后果。
- `time.schedule` hint 补富语法（`HH:MM-HH:MM 安排 | 心情:… | 地点:…` 与自然时段名），
  此前只有 README 提到、配置面板发现不了。

## 文档同步

- README：控制台"6 个页面"→**7 个**（补「真人感规则」页）；配置页"五组"→七组；
  语义分区"六个"→**七个**（补「复读 · 应声虫学舌」行）；总览页补仪表盘字段；
  安装目录树由 v1.x 时代 4 模块更新为现行全量结构；「许可」节补
  `corpora/base.jsonl` 四个来源（LCCC / 豆瓣多轮 / dgk 影视字幕 / chatterbot-corpus）
  及许可证与过滤规则；新增「内置语料池」说明段（含防漂移测试提示）。
- 安装说明：分区数 6→7、组名对齐 schema（"时间流动与生活"→"感知 · 时间与节奏" 等）、
  补 parrot 组；下拉清单改为实际支持的 9 项并注明两个控件仅在原生配置表单可编辑。
- metadata.yaml help：补「情绪×对话热度耦合」与「应声虫复读」（此前完全缺席），
  版本号 4.0.2 → 4.0.3。

## 代码卫生

- 清理 9 个未使用 import：`main.py`(random / compute_next_delay)、
  `humanizer_core/commitments.py`(extract_json_object)、`kb_state.py`(Optional)、
  `parrot.py`(Any)、`retrieval_plan.py`(Optional)、`task_registry.py`(Optional)、
  `services/proactive_state.py`(bump_sulky)、`web_api.py`(read_pool)。
  `web_api.py` 的 `Context` 为 TYPE_CHECKING 类型标注，加 `# noqa: F401`。

## 发布适配（对照 AstrBot 插件市场标准核对）

对照本机 AstrBot 4.28.0 源码 `astrbot/core/star/updater.py::validate_plugin_metadata`
与官方《AstrBot 插件市场 JSON 规范 2026-06-27》逐条核对，硬性门槛全过：
metadata 4 个必填字段齐备且非空 / ZIP 1.73MB（上限 16MB）/ zip 顶层目录名 ==
`metadata.name` / `plugin_id` = `SIiOC/astrbot_plugin_wanna_be_human` 合法 /
`repo` 为合规 HTTPS GitHub URL / 包内无 `.git`、`__pycache__`、`node_modules`、
`.pytest_cache`、`tests`。另做两项适配：

- **`astrbot_version` 补上界**：`">=4.5.7"` → `">=4.5.7,<5"`。原先只有下界，
  AstrBot 5.x 发布后会静默装上一个未必兼容的版本。已用 `packaging.SpecifierSet`
  验证：4.5.7 / 4.24.2 / 4.28.0 / 4.99.99 通过，5.0.0 与 3.9.0 拒绝。
  官方文档范例即为 `>=4.16,<5`。
- **补声明 `support_platforms`**：列出全部 20 个合法适配器 key（取值对照
  `astrbot/core/star/filter/platform_adapter_type.py::ADAPTER_NAME_2_TYPE`；
  官方文档漏列 `webchat`，以代码为准）。本插件经 LLM 钩子与通用消息事件工作，
  不调用特定平台私有 API，故支持面覆盖全部适配器；平台相关能力（如「对方正在输入」
  感知）在所选平台不支持时自动静默降级，不影响主功能。
  该字段经核实为**纯信息字段**——只加载进 `StarMetadata` 并在 WebUI 展示，
  无任何安装/加载门槛，声明不会限制安装。
  （注：v1.1.1 曾移除 `support_platforms: all`，当时删得对——`all` 不是合法 key；
  本次是按现行规范补合法 key 列表，不是把 `all` 加回来。）

## 兼容性

- 配置键零增删、零默认值变更（157 键 / 7 组不变）；迁移逻辑未动。
- `corpora/base.jsonl` 由 10379 对降至 9853 对（-5.07%），检索覆盖面基本不变。
- 控制台资源文件名变更（Vite content hash），`pages/humanizer-console/index.html` 已同步。
- 撤除 1 个前端零调用的冗余端点；AstrBot 原生配置表单行为不变。

# v4.0.2（2026-09-17 · 文档订正 + 回归钉子）

- `_read_capped` 描述订正（CHANGELOG v4.0.1 条目 + main.py docstring）：旧实现按字符 `limit//4` 读，中文场景实际只用约 3/4 字节预算——是**少读**、从未超限；初版描述"可超上限约 1/4"因果说反。
- `migrate_group_merges` 补 4 条「改名键不双写」回归测试（extract_model→commitments_extract_model、life_extract_model 变体、保名键混合、未知键照旧兜底）——v4.0.1 的修复此前只有手工验证、无测试钉子。

# v4.0.1（2026-09-17 · 外审修复批）

> 外部模型两轮逐行审查（记忆类方案与本插件）后的集中修复。无行为改版，全部向后兼容；测试基线 1390 passed / 3 skipped（宿主 venv）。

## 修复：主动消息生命周期（P1×2）

- **死会话永不回收**：`prune_stale` 原用 `triggers`（下次触发时间）判 24h 过期——但触发时间恒被重排到未来，主动开启时判式永远为假，triggers/unanswered/last_user_ts/followups 四表无限增长。改用**用户最后发言时间**（last_user_ts）判过期，并取两表并集防孤儿条目；机器人自己的主动发送不算"活动"。
- **连续未回复无硬上限**：常规主动此前只靠 `unanswered` 参与间隔放大（封顶 240 分钟）拉长节奏、从不停发。新增 **`proactive_max_unanswered`**（默认 6，0=关）：达到上限暂停该会话主动发送直至用户发言（note_user_message 清零即自动恢复）；暂停期间照常重排，调度状态完整、面板可见。

## 修复：防抖与发送管线

- **自愈守卫 TOCTOU**：结算事件置位与等待协程被唤醒之间有一个事件循环窗口，窗口内的新消息此前被误判为"无等待者的死会话"而整轮丢弃。会话登记 `waiter_task`（bind_waiter），守卫只在该任务确实已结束时才丢弃；等待者活着则走正常追加（由它合并结算）。
- **输入保护被打断**：`absorb_activity` 此前无条件重置防抖计时器——用户"正在输入"挂起的等待被表情/语音打断、按 debounce_time 提前结算。is_typing 期间只登记 item 不动计时器。
- **NameError 控制流**：`_pipeline_failed` 改为函数入口预绑定（同 v3.9.5 的 cron_event 手法）。
- **terminate 落盘顺序**：先停 `_time_flush_task`/`_life_task` 再终局落盘（防维护循环用较早快照覆盖终局状态）。

## 修复：缓存与承诺

- **llm_target 空列表永久缓存**：provider `get_models()` 失败此前照样写入空列表缓存——provider 故障切换的可用性探测"模型不存在"永久命中直到重启。失败不再写缓存（坏 provider 期间每次探测多一次网络请求，是可接受的代价）。
- **承诺 ID 碰撞**：原式 `毫秒时间戳+len(text)%97`，同批次共用同一 now_ts，两条同长度文本必同 ID（`mark_resolved` 误伤）。加 `uuid4().hex[:8]` 随机段。
- **parse_llm_array 字符串盲区**：括号配平扫描无字符串状态机，正文含 `]`（如"喜欢[收藏]之类"）时提前截断、整批解析失败丢弃。补 in_str/esc 状态机。

## 修复：时间与节奏边界

- `gap_context` NaN 防御（NaN 比较全假会一路落到「隔了一周多」）。
- `rhythm_heat` 负 gap（时钟回拨）不再判 hot，NaN 按 warm 兜底。
- `parse_time_slot` 跨午夜（`23:00-01:00`）返回当日段+次日凌晨段两段（原截断为当日段，凌晨误判空闲）。
- `settle_delay` NaN 显式兜底（行为不变，语义明确化——实测 NaN 落 max 比较恒假，原实现碰巧安全但脆）。

## 修复：杂项

- 检索缓存 `clear()` 引入代数版本号：in-flight 任务完成后不再把已失效数据回填缓存（不取消任务，等待者不受波及）。
- `_read_capped` 按字节截断（v4.0.2 订正描述：原按字符 `limit//4`，中文 3B/字实际只用了约 3/4 字节预算——偏保守的**少读**、从未超限；现按字节截断用满上限）。
- `_is_group_event` 回退路径改精确段匹配（`umo.split(":")[1]`）。
- `_parrot_pending` 类型标注对齐实际四元组 `(模式, 任务, 原话, 时间戳)`。
- kb_service `framework_loaded` 重复赋值去重。
- config_migrate 兜底搬运排除已按显式规则搬移的源键（防改名键新旧名并存）。

# v4.1.0（未发布 · 待与波 2 合流发布；热度耦合与应声虫复读实际已随 v4.0.0 部署上线，版本号归位待波 2 合流时一并处理）

## 新增：情绪惯性 × 对话热度耦合

- **问题**：此前情绪推进的正面来源只有安抚词池（16 个关键词命中才转 appy）、负面来源只有主动消息未回复计数——与节奏引擎算出的对话热度（hot/warm/cold）完全脱钩：热聊半小时情绪纹丝不动，话题慢慢冷掉也不会有"兴致淡了"的反应。
- **热度成为第四输入源（漂移叠加式）**：`decay_and_soothe` 推进顺序升级为 时间半衰期衰减 → 逐条衰减 → **热度漂移** → 安抚命中。hot 每条向 appy 漂移、cold 每条向 sulky 漂移；与逐条衰减 ×0.6 平衡后的稳态分别约 **0.50（轻快档）**与 **0.25（淡淡档）**——**对话热度是情绪的主导来源**。
- **权重再平衡（用户反馈"降关键词、升热聊"，同日二次调参）**：①安抚关键词从**一锤定音的固定 +0.4** 降格为**可配的加分项**（新键 `emotion_soothe_boost`，默认 0.2 ≈ 一条热聊消息的量级；**设 0 = 安抚词完全不参与**——不增量也不转方向，与 hot/cold 的"0=关方向"同契约；审查轮修复：初版把 0 误落回默认量，等于没有关词通道**且**清空词池还会回落内置池，两条"关"的路全堵死）——冷场节奏里零星"哈哈"不再能主导情绪，方向获胜保留：冷场中的好话仍直转 appy；②hot 漂移量 0.12→0.2（首条即注入，稳态 0.50）。cold 维持 0.10（两条起注入，负面建得比正面慢）；方向切换即时（单条消息翻转情绪方向）。
- **方向切换语义**：hot 从 sulky 转向 appy（对方回得快，气性就该消）；cold 反之。初见守卫钉在纯层：`prev_seen` 无记录时 cold 一律按 warm 处理——首条消息的"冷档"是初见不是冷场，不摆脸色。
- **热度同源**：heat 由节奏引擎 `rhythm_heat` 经 `_time_snapshot` 快照计算（`previous_seen ← _prev_seen`），与延迟融合/时间块注入同一读法——防"恒 hot"的既有同源契约自动覆盖新调用点。
- **组合链地板语义修正（实测教训，两轮）**：逐条衰减与时间衰减先后改为无地板变体 `decay_raw()` / `decay_time_raw()`——若在衰减中间步判 NEUTRAL_FLOOR，亚地板残值会被清零、漂移增量整体被吞（情绪身份被打回 neutral、跨消息累加断链，稳态数学失效）。第一轮只修了逐条衰减；对抗审查（双代理）用「写回盖 ts」的真实协议仿真揪出时间衰减步同病（纯热聊从零起步被钉死在 0.12 永不注入），第二轮补齐。地板判断移交给渲染层（`emotion_directive` / `emotion_short` 自带过滤，亚地板状态存而不显）；`decay()` / `decay_time()` 单独调用的地板契约不变。另修两处无地板消费者泄漏：`reunion_directive` 与 `cold_war_proactive_directive` 的 appy 抑制分支补地板守卫（亚地板残值与 neutral 同权，不触发重逢指令/不抑制冷落弧线）。另修一处配置陷阱：漂移量设 0 = 关闭该方向（而非走 bump 的"非法值回落默认量"——否则想关反而变成最大漂移）。
- **配置新增 4 键**（emotion 组，共 14 键）：`emotion_heat_drift_enable`（默认开）/ `emotion_hot_drift`（0.2）/ `emotion_cold_drift`（0.10，0=关闭该方向）/ `emotion_soothe_boost`（0.2）。与冷落降温弧线互补：弧线管**按天**的沉默（想念→抽离），热度漂移管**分钟级**的聊天节奏。
- 测试：`test_emotion.py` 新增 TestHeatDrift 19 用例（稳态收敛/**首条注入灵敏度钉**/**关键词=一条热聊的权重钉**/力度可配/**boost=0 关闭钉**/非法回落/初见守卫/零漂移关闭/亚地板残值跨消息累积/方向翻转/安抚优先/**真实写回协议仿真**（盖 ts、变化才写——钉死"时间衰减地板回归"形态）/重逢与弧线地板守卫）；`test_emotion_wiring.py` 新增 4 契约（调用点五参数+heat 赋值溯源 rhythm_heat 赋值语句/纯层首见守卫/schema 默认值/**handler 定义序契约**——_track_time_activity 先于 _track_activity，防未来重构挪动定义顺序改变热度语义）+ 顺序契约升级三段（衰减→漂移→安抚）；`test_cold_war_wiring` / `test_timeflow_v370_wiring` 逐条衰减与时间衰减锚点迁移 `decay`/`decay_time`→`decay_raw`/`decay_time_raw`（顺序断言强度不变）。
- 基线：宿主 venv 全套 **1393 passed / 35 subtests，exit 0**（对抗审查+两轮调参+权重审查修复后复跑；wip 归档独立复跑同绿）。

## 新增：应声虫复读（学舌玩梗）

- **搞怪消息触发**：用户发出不正经/搞怪消息（连续笑声 `哈哈哈哈`、纯标点玩梗 `？？？`、颜文字、玩梗口头禅 `笑死/绷不住/典中典`）时，以**默认 8% 概率原样复读**该条消息——还原网络「应声虫」玩梗行为，增加陪玩感。
- **保守判定**：`is_playful` 走"宁可漏判不可误判"策略——含**真实疑问**（吗/怎么/几点…）或**正经诉求**（帮我/请问/求…）的一律不学舌；仅 1~24 字短促消息参与；单字梗（草/典/6）须独立成句（"草莓""典礼"不误伤）。
- **只在私聊**：默认仅私聊参与（`allow_groups` 可放开群聊），与主动聊天同口径。
- **防连发**：复读后 `cooldown_turns`（默认 8）轮内不再抽签；每会话 `max_per_day`（默认 4）次上限，跨日自动重置。
- **纯原样**：命中后整条回复替换为用户原话并跳过全部改写链（100% 原样，不加字不改标点）；打字延迟按既有逻辑生效，短句自然落入快回窗口。
- **实现要点**：抽签在 `on_llm_request` 最前（不打断任何注入，LLM 照常调用，管线完整——记忆/情绪/统计无感知）；接管在 `humanize_response` 的早退门之前（独立于 `humanize.enabled` 与 min_length）。状态落 `parrot_state.json`（per-umo 轮次/计数，原子写、启动剪枝）。
- **默认关闭**（`parrot.enabled=false`），配置面板「复读 · 应声虫学舌」分组开启即生效。

- **语义判定档（judge_mode=llm）**：新增可选的 LLM 判定——`parrot.judge_mode=llm` 时，结构门（长度/非疑问/非求助）通过后先抽签（prob），命中的轮次**并行**发起"搞怪程度 0~10"判定（不阻塞生成，响应阶段读分），分数 ≥ `judge_threshold`（默认 7）才复读。能识别关键词抓不到的反话/冷幽默/阴阳怪气/依赖前文的笑点。代价：命中的短消息一次模型调用（可单独配 `judge_model` 用便宜模型）；超时/解析失败一律视为不复读。默认仍是 `regex`（零成本零延迟）。
- 配置新增 4 键：`judge_mode` / `judge_model` / `judge_timeout` / `judge_threshold`（parrot 组共 14 键）。
- 判定调用量：结构门通过面约 41%（语料实测）× prob 8% ≈ 每条消息 3% 概率触发一次判定。

## 修复：v4.28 下辅助 LLM 调用失效（`chat_provider_id` 必填）

- **症状**：AstrBot v4.28 起框架 `Context.llm_generate` 把 `chat_provider_id` 改为**必填** keyword-only 参数；插件 `invoke_llm` 在未解析出提供商时会省略该键，导致 `TypeError: missing 1 required keyword-only argument: 'chat_provider_id'`。
- **影响**：`judge_model` 配置为**裸模型名**（如 `deepseek-flash`）时，`parse_configured_target` 返回 `(None, model)` → 判定调用必然 TypeError 并被静默吞掉 → **`judge_mode=llm` 档应声虫复读从不触发**（运行日志实证「判定读取放弃: TypeError」）。承诺簿 LLM 复核（`commitments_extract_model` 裸名/空配置）为同类隐患，开启后会失效并回落正则。
- **修复**：新增 `_resolve_aux_provider_id()`——辅助 LLM 站点在未解析到提供商时回退解析「当前会话 provider → 第一个已加载 provider」；`_parrot_judge` / `_confirm_commitment_async` 接入该回退，时间线/提炼两处内联解析同源收敛。`invoke_llm` 增加边界防御：目标签名要求必填而 `provider_id=None` 时抛 `ValueError`（附指路文案），把深层 `TypeError` 变为边界可诊断错误。
- **安全方向**：解析不到任何 provider 时，复读安全放弃（不复读）、承诺回落正则（不漏账），绝不因解析失败中断调用链。

## 测试

- 新增 `tests/test_parrot.py`（含 structure_ok/parse_playful_score，共 66 用例）：搞怪判定正反例矩阵（含误判高危反例）、抽签概率边界与统计（10 万次抽样落在 8%±1%）、冷却/每日上限/跨日重置/剪枝、防抖合并取末段、main.py 接线 AST 契约（接管先于 enabled 门）、schema 默认值契约。
- 新增 `tests/test_parrot_functional.py`（18 用例，宿主门控）：复读全链 + LLM 判定档（阈值门控/判定未完成安全放弃/结构门先于判定）。
- 新增 `tests/test_llm_provider_wiring.py`：辅助 LLM 站点 provider 解析的 AST 接线守卫（禁止裸 `configured_provider` 直传 + 必含 `_resolve_aux_provider_id` 回退）。
- 基线：宿主 venv 全套 **1353 passed / 35 subtests**，no-host 1303/50。

# v4.0.0 (2026-09-12)

**大版本**：架构重构（装配层 / services / core 分层）与第五轮高星调研融入·波 1 合入，并并入控制台「实时事件流 / 仪表盘 / 前端改版」。重构不改外部行为（配置语义、命令、注入点与线上基线逐字段一致），行为增强见下。

## 新增：控制台实时事件流 + 总览仪表盘（并入 v3.9.6）

- **实时事件流**：`_bump_stats` 同步推进内存环形缓冲（`_events_ring`，封顶 80 条、重启清空），12 类关键事件带标签入环（去痕/改写/主动/风格/质检/分段/承诺）；控制台实时展示最近 40 条。事件推送为纯增强——任何异常不影响统计主链路。
- **总览仪表盘**：新增 `dashboard` 只读路由（经 `main.web_dashboard` 公开出口）：节奏档位+分数、非中性情绪会话列表、下次主动消息时刻、事件流。web_api 不再直读内部状态。
- **前端改版**：控制台 bundle/CSS 更新（仪表盘页 + 事件流面板）。
- 以上为另一工作线（v3.9.6）的成果并入本版本，功能级烟雾测试见 `test_tells_v2_functional.py`（环形缓冲封顶/标签事件/仪表盘形状/缺环安全回落）。

## 架构重构（本次合入）

- 拆分 god object `main.py`（5989→约 5680 行）：纯逻辑下沉 `humanizer_core/`（零 astrbot 依赖），可注入服务下沉 `services/`（KB/主动状态/语言画像），配置与状态经 facade 与统一 StateStore 收口。
- 统一 `invoke_llm` 调用点（能力位折叠 system_prompt、单轮预算与超时）、统一原子写状态、统一后台任务生命周期（TaskRegistry）。
- 行为不变式：接线签名、配置键、注入顺序与线上基线逐字段一致；全套测试基线重建（宿主口径 1216/3）。

## 新增：真人感规则库扩容与严重度分级（tells v2）

- **新增 9 条内置规则**（来源 公开真人感规则集 v3.0.0 的 25 条 patterns 增量，MIT，中文聊天场景机制级重写非照搬）：5 条注入型（禁对立句强调、禁铺垫式引入、克制破折号、禁堆叠修饰、禁模糊关联）+ 4 条质检型（自称 AI、宏大词升华、要点式列举、双破折号）。质检型经自然口语误报探针校准至零误报；「假想对立面」一条因中文无法用正则高置信区分（"很多人觉得X，但其实Y"真人亦常说）而**未收录**（宁漏勿错）。
- **引入 S1/S2/S3 严重度分级**（借鉴 公开同类规则集，MIT）：S1 单次出现即高置信、S2 按密度触发、S3 仅叠加时处理（对应 上游清单的 "weak alone"）。为全部 22 条既有内置规则补齐严重度；`RULES_VERSION` 1→2，升级时自动为缺字段的内置条目回填（**不触碰用户自建规则**）。
- **改写终检清单**：QC 命中后的改写指令追加"五条最易存活的 tells"复核段（不是X而是Y / 单句断言 / 破折号 / 三连排比 / 加粗小标题），防改写后痕迹复活。
- ⚠️「不是X而是Y」刻意归入**注入型**而非质检：中文口语「不是不想去，而是没时间」属自然表达，做正则必误杀。质检型只收高置信、口语罕见的痕迹，宁漏检不误触发整轮改写。

## 新增：注入节奏改为严重度感知子集轮换 + 贴尾注入

- 规则池扩容后会顶到注入封顶（20 条）导致末尾静默丢弃；且长对话里同批规则反复出现会被模型钝化。现改为：**S1/S2 核心每轮恒注入，S3 风味规则每轮轮换 2 条**（新纯函数 `select_inject_subset`）。总注入量稳定在封顶内，规则保持新鲜，且无未载入告警。
- **注入位置贴近对话末尾**：规则段优先经 `extra_user_content_parts` 追加（`mark_as_temp` 不进历史、不累积），生成前最后一刻最可见（ST Author's Note 的 @depth 同理）；旧框架自动回退拼 `system_prompt`（v3.5.2 原行为，tells 在旧框架不消失）。
- 轮换游标为进程内计数（展示性轮换，无需持久化）。
- **功能级验证**（`tests/test_tells_v2_functional.py`，宿主真框架实跑）：时间轴全扫描（3 组配置×素数步长×7~14 天）验证重排"严格前进、≤3 跳收敛、永不悬挂"；升级持久化往返（legacy→save→reload severity 不漂移）；真 `_rules_inject_text`/`_inject_rules_tail` 实跑（轮换与纯函数模型逐字一致、真 TextPart `_no_save` 生效、旧框架回退 system_prompt）。

## 新增：时段体系——按星期前缀 + 活跃时段白名单

- **免打扰时段（`proactive_quiet_hours`）扩展星期前缀**：支持 `mon-fri 01:00-07:00`、`sat+sun 00:00-23:59`、`0-4 09:00-18:00`（数字 **0=周一**…6=周日）等写法；不带前缀行为与旧版**逐字一致**（跨天、多段语义不变）。跨天段的星期按**起始日**归属（如 `fri 22:00-02:00` 覆盖周六凌晨）。
- **新增 `proactive_active_hours`（活跃时段白名单，默认空=不限制）**：配置后仅在其内主动发消息（与勿扰时段取交集）；时段外到期的主动消息显式重排到下一次进入活跃窗口，避免倒计时悬挂。控制台主动消息页同步展示。

## 测试

- 新增 `tests/test_tells_v2_and_windows.py`（31 用例）：严重度规范化/迁移回填/排序/子集轮换/终检清单；星期时段解析（含跨天归属、旧格式零回归）、活跃窗口、边界重排。
- 基线：宿主 venv 全套 **1269 passed / 3 skipped / 35 subtests，exit 0**（连跑两遍一致）；无宿主解释器口径 1237/35。
- 配置：净增 1 键（`proactive_active_hours`），**零键丢失、零默认值变更**。


> v3.9.5 及更早版本记录已归档到 [docs/CHANGELOG-archive.md](docs/CHANGELOG-archive.md)。
