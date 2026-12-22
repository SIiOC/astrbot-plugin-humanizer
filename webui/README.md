# 控制台前端源码（webui/）

好想成为人类啊·AstrBot 插件控制台（Vue 3 + Vite + Naive UI）。构建产物直接写入
`../pages/humanizer-console/`，由 AstrBot 插件页以 iframe 加载。

## 目录

```
webui/
├── package.json           # 依赖与构建脚本
├── package-lock.json      # 锁定版本（构建可复现）
├── vite.config.ts         # base=./、outDir=../pages/humanizer-console
├── tsconfig.json / src/env.d.ts
├── index.html             # 入口 HTML
└── src/
    ├── main.ts            # 挂载 + hash 路由 + tokens.css
    ├── App.vue            # 顶栏导航 + 页面容器
    ├── router/index.ts    # 8 页路由
    ├── components/StatCard.vue
    ├── composables/
    │   ├── useBridge.ts   # AstrBotPluginPage 桥（apiGet/apiPost/upload/download）
    │   └── useCountUp.ts
    ├── styles/tokens.css  # 暖沙大地色设计 token
    └── views/
        ├── OverviewView.vue    # 总览（状态 + 对话节奏/情绪/事件流）
        ├── ConfigView.vue      # 配置（按 schema 分组动态渲染）
        ├── StylesView.vue      # 语料与风格
        ├── ProactiveView.vue   # 主动聊天
        ├── RecordsView.vue     # 记录回看
        ├── RulesView.vue       # 真人感规则
        ├── StatsView.vue       # 统计
        └── GrowthView.vue      # 成长档案（v4.2.0 加入，默认关）
```

## 来源与补齐过程

- 基线：早期归档的 v3.2.0 前端源码（12 个源文件，仅含 `src/`）。
- v4.1.1 补齐：`package.json`、`package-lock.json`、`vite.config.ts`、`tsconfig.json`、
  `index.html`、`src/env.d.ts`、`src/composables/useBridge.ts`（协议从 v4.0.x 构建产物反推）；
  并新增 `RulesView.vue`（第 7 页）、更新 Config 分组标签、Stats 计数项与 Overview 仪表盘。
- 已用本源码重新构建并部署 `pages/humanizer-console`（产物名以 index.html 引用为准）。

## 构建

```bash
cd webui
npm install
npm run build          # 输出到 ../pages/humanizer-console（会清空旧产物）
```

- Node 18+（本机验证 Node 24 / npm 11）。
- **Windows 若报 `remove ... esbuild-*.tmp: Access is denied`**：esbuild 清理系统 TEMP
  被占用/杀软锁住，把 TEMP/TMP 指到工作区再构建即可：
  `$env:TEMP='<工作区>\.tmp'; $env:TMP=$env:TEMP; npm run build`。
- 构建后务必确认 `pages/humanizer-console/index.html` 引用的 `./assets/*.js|css` 存在
  （`tests/test_console_build_contract.py` 已钉死该契约）。

## 开发模式

```bash
npm run dev
```

浏览器直接打开时没有宿主注入的 `window.AstrBotPluginPage`，`useBridge` 会自动回落到
同源 `/api/plug/astrbot_plugin_wanna_be_human/<路由>`（需 AstrBot 正在运行且已登录；
跨 origin 时会被浏览器拦截，属于预期）。

## 主题与产物

主题为 v4.5.0 暖沙大地色 token（`src/styles/tokens.css`：米棕纸面 / 奶白卡片 / 赭石强调 / 衬线标题）。旧 minified
产物无源码可对照，视觉细节可能与上一版略有差异（页面结构、卡片质感一致）；功能与
接口以当前 `web_api.py`（23 路由）为准。

## 枚举配置与离线图标（v4.1.2）

> 注：下文 v4.3.0–v4.8.0 为内部迭代编号，均已合并进公开 v4.2.0 发布；
> 公开 v4.3.0 为 QQ 输入状态（见插件 CHANGELOG.md）。

- 配置页对 `_conf_schema.json` 中带 `options` 的键渲染为下拉框（时间/情绪/主动三组档位），
  `custom / simple / standard / full / reserved / clingy` 带中文语义标签。
- 总览首屏展示三组当前档位 chip；配置页档位键置顶（v4.1.3）。
- v4.1.4 UI：导航图标、配置页两列网格 + 未保存提示、规则页两列 + 筛选、状态卡可跳转。
- v4.1.5 UI：配置页改为两列「设置卡」网格（每项自包含标签/键名/控件），组内项数徽标，
  未保存项计数 + 放弃/保存操作条。
- v4.1.7 UI：统计卡 3×3 均衡网格、状态卡改为 border-box（修掉卡片与网格行高不一致导致的
  两行重叠）、卡片间距统一。
- v4.1.9 UI 与接口：七页统一「读取失败显示错误条」；主动聊天页新增暂停原因列与白名单/
  未回复上限/自适应间隔策略说明；统计页标签明确 qc 计数为「消息数」；总览情绪卡改为
  「最近情绪」并显示记录时间；记录回看增加过期响应丢弃。构建产物已重建。
- v4.2.0 UI：总览首屏新增「运行版本」胶囊（悬停显示启动时间），配合后端 `web_status`
  的 `version` / `started_at` 判断热重载是否生效；新增成长档案页（GrowthView，第 8 页，默认关）。构建产物已重建。
- v4.3.0 UI：总览新增「检索缓存命中率」「注入字符/轮」卡；统计页新增主动失败/超时/
  规则级质检计数；配置页新增搜索框（标签/键名/说明过滤，自动跳转首个匹配分组）。构建产物已重建。
- v4.4.0 UI：配置页新增导出/导入配置（导入只填充草稿）；总览新增「最近清理明细」卡
  （debug 开启时显示）；主动页未回复列改为「当前 / 上限」。构建产物已重建。
- v4.5.0 UI：整体改为暖沙大地色（亮色）主题；tokens.css 换为米棕/奶白/赭石/橄榄配色，
  App.vue 移除 darkTheme 并更新 naive-ui overrides；各页暗色硬编码清理；配置页分组计数修复。
  构建产物已重建。
- v4.6.0 UI：对比度收尾（text-3/accent/placeholder 均达 AA）；总览 KPI 改 4 列；统计卡
  延迟缩短；配置导入增加类型校验与预览确认。构建产物已重建。
- v4.7.0 UI：统计页 4 列 + 重置计数；配置搜索分组匹配数；总览趋势图与首装向导；
  时间/情绪/主动 chip 可点击直达配置；新增暖沙·夜主题（导航切换，localStorage 记忆）；
  `verify_console.py --theme night` 可冒烟夜间主题。构建产物已重建。
- v4.8.0 UI：配置页新增「人格 · 一键预设」+「简单/专家」视图（`--config-view` 可冒烟）；
  总览新增「人格」chip；导航按 像个人/别被识破/主动找人/调校排障 分组（路由不变）。
  构建产物已重建。
- 图标不依赖在线 Iconify API：`npm run icons` 扫描 `src/` 用到的 `lucide:*` 图标并生成
  `src/icons.generated.ts`（内置 30 个，随构建产物一起分发）。改动图标用法后重新生成并提交。

## 运行时冒烟（Playwright）

```bash
python tools/verify_console.py          # 用本机 Edge + mock 桥数据打开 8 个页面
```

逐页检查渲染、收集 JS 错误/失败请求并截图（默认输出到工作区 `_verify/console/`）；
当前 8 页 0 错误通过。该工具需要本机安装 Edge/Chromium（无需 playwright 下载浏览器）。
