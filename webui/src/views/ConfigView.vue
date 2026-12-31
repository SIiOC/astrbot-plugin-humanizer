<template>
  <n-spin :show="loading">
    <template v-if="!loading">
      <n-alert v-if="loadError" type="error" :bordered="false" class="mb-4">
        配置读取失败：{{ loadError }}。当前显示为空表单，请检查后端日志或重载插件后再试（已禁用保存，避免用不完整表单覆盖配置）。
      </n-alert>
      <div class="cfg-toolbar">
        <n-input
          v-model:value="search"
          clearable
          placeholder="跨全部分组搜索：标签 / 键名 / 说明"
          class="cfg-search"
        />
        <n-button
          v-if="dirty"
          size="small"
          :type="onlyDirty ? 'warning' : 'default'"
          :tertiary="!onlyDirty"
          @click="toggleOnlyDirty"
        >
          {{ onlyDirty ? `显示全部（已改 ${dirtyCount} 项）` : `仅看未保存 (${dirtyCount})` }}
        </n-button>
        <div class="cfg-viewbar">
          <span class="cfg-viewhint">
            {{ simpleView ? '简单视图：每组常用项' : '专家视图：全部配置项' }}
          </span>
          <n-switch v-model:value="simpleView" size="small">
            <template #checked>简单</template>
            <template #unchecked>专家</template>
          </n-switch>
        </div>
      </div>
      <div v-if="search.trim()" class="search-summary">
        <span class="search-summary-text">
          跨分组共找到 <b>{{ totalSearchMatches }}</b> 项匹配
        </span>
        <button
          v-for="hit in searchGroupHits"
          :key="hit.name"
          type="button"
          class="search-jump"
          :class="{ active: activeTab === hit.name }"
          @click="activeTab = hit.name"
        >
          {{ hit.label }} ({{ hit.count }})
        </button>
      </div>
      <n-alert v-if="pendingImport" type="info" :bordered="false" class="import-preview">
        <div class="import-title">
          导入预览：将修改 <b>{{ pendingImport.changes.length }}</b> 项<template v-if="pendingImport.ignored.length">，忽略 <b>{{ pendingImport.ignored.length }}</b> 项</template><template v-if="pendingImport.same">（{{ pendingImport.same }} 项无变化）</template>
        </div>
        <ul v-if="pendingImport.changes.length" class="import-list">
          <li v-for="c in pendingImport.changes.slice(0, 5)" :key="c.group + '.' + c.key">
            {{ c.label }}：{{ String(c.from) }} → {{ String(c.to) }}
          </li>
        </ul>
        <p v-if="pendingImport.ignored.length" class="import-ignored">
          忽略示例：{{ pendingImport.ignored.slice(0, 3).join('；') }}<span v-if="pendingImport.ignored.length > 3"> …</span>
        </p>
        <div class="import-actions">
          <n-button size="small" type="primary" :disabled="!pendingImport.changes.length" @click="applyImport">
            应用导入
          </n-button>
          <n-button size="small" tertiary @click="pendingImport = null">取消</n-button>
        </div>
      </n-alert>
      <n-card class="cfg-card" content-style="padding: 6px 20px 22px;">
        <n-tabs v-model:value="activeTab" type="line" animated>
          <n-tab-pane
            v-for="(group, gname) in groups"
            :key="gname"
            :name="gname"
            :tab="tabLabel(gname, group.label)"
          >
            <n-alert
              v-if="gname === 'persona' && personaPreset !== 'custom'"
              type="info"
              :bordered="false"
              class="persona-note"
            >
              当前「{{ personaLabel }}」表达基调统一控制时间 / 情绪 / 主动三域。下方各组细分开关与域档位仍会保留，但暂不生效；切回「自定义」即可按细分开关工作。
            </n-alert>
            <div class="group-head">
              <p class="group-hint">{{ group.hint }}</p>
              <span class="group-count">{{ Object.keys(visibleItems(gname)).length }} / {{ itemCount(group) }} 项<template v-if="simpleView && !search.trim()">（简单视图）</template></span>
            </div>

            <div
              v-for="sec in visibleSections(gname)"
              :key="sec.title || 'default'"
              class="cfg-section"
            >
              <div v-if="sec.title" class="cfg-subhead">
                <span class="cfg-subhead-title">{{ sec.title }}</span>
                <span class="cfg-subhead-count">{{ Object.keys(sec.items).length }} 项</span>
              </div>
              <div class="cfg-grid">
                <div
                  v-for="(meta, key) in sec.items"
                  :key="key"
                  class="cfg-item"
                  :class="{
                    wide: meta.kind === 'textarea' || meta.kind === 'tags',
                    dirty: isItemDirty(gname, String(key)),
                  }"
                >
                  <div class="cfg-item-head">
                    <span class="cfg-label">{{ meta.label || key }}</span>
                    <n-tooltip
                      v-if="meta.hint"
                      trigger="hover"
                      placement="top-start"
                      style="max-width: 420px"
                    >
                      <template #trigger>
                        <Icon icon="lucide:circle-help" class="lbl-info" />
                      </template>
                      <span class="tip-text">{{ meta.hint }}</span>
                    </n-tooltip>
                    <button
                      v-if="isItemDirty(gname, String(key))"
                      type="button"
                      class="cfg-revert"
                      title="撤销此项修改，恢复上次保存的值"
                      @click="revertItem(gname, String(key))"
                    >
                      已改 · 撤销
                    </button>
                    <span class="cfg-key" :title="key">{{ key }}</span>
                  </div>

                  <div class="cfg-item-ctl">
                    <template v-if="meta.kind === 'switch'">
                      <n-switch v-model:value="draft[gname][key]" />
                      <span class="switch-state">
                        {{ draft[gname][key] ? '已开启' : '已关闭' }}
                      </span>
                    </template>
                    <n-input-number
                      v-else-if="meta.kind === 'number'"
                      v-model:value="draft[gname][key]"
                      :min="meta.min"
                      :max="meta.max"
                      :precision="meta.integer ? 0 : undefined"
                      class="ctl-number"
                    />
                    <n-select
                      v-else-if="meta.kind === 'select'"
                      :value="draft[gname][key] || null"
                      :options="selOpts(gname, key)"
                      :clearable="meta.clearable !== false"
                      filterable
                      placeholder="默认 / 自动"
                      @update:value="(v: any) => (draft[gname][key] = v == null ? '' : String(v))"
                    />
                    <n-dynamic-tags
                      v-else-if="meta.kind === 'tags'"
                      v-model:value="draft[gname][key]"
                    />
                    <n-input
                      v-else-if="meta.kind === 'textarea'"
                      v-model:value="draft[gname][key]"
                      type="textarea"
                      :autosize="{ minRows: 3, maxRows: 8 }"
                    />
                    <n-input
                      v-else
                      v-model:value="draft[gname][key]"
                      placeholder=""
                    />
                  </div>
                </div>
              </div>
            </div>
            <p v-if="!Object.keys(visibleItems(gname)).length" class="group-hint cfg-empty">
              <template v-if="onlyDirty">当前分组没有未保存的修改。</template>
              <template v-else>没有匹配「{{ search }}」的配置项。</template>
            </p>
          </n-tab-pane>
        </n-tabs>
      </n-card>

      <div class="actions">
        <n-tag v-if="dirty" type="warning" round size="small">
          有 {{ dirtyCount }} 项未保存修改
        </n-tag>
        <n-tag v-else type="success" round size="small">配置已是最新</n-tag>
        <span class="actions-spacer" />
        <n-button tertiary @click="exportConfig">导出配置</n-button>
        <n-button tertiary @click="triggerImport">导入配置</n-button>
        <input
          ref="importInput"
          type="file"
          accept="application/json,.json"
          class="hidden-file"
          @change="onImportFile"
        />
        <n-button tertiary @click="load">放弃修改</n-button>
        <n-button type="primary" :loading="saving" :disabled="!dirty || !!loadError" @click="save">
          保存配置
        </n-button>
      </div>
    </template>
  </n-spin>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, reactive, ref, watch } from 'vue'
import { onBeforeRouteLeave, useRoute } from 'vue-router'
import {
  NAlert,
  NButton,
  NCard,
  NDynamicTags,
  NInput,
  NInputNumber,
  NSelect,
  NSpin,
  NSwitch,
  NTabPane,
  NTabs,
  NTag,
  NTooltip,
  useDialog,
  useMessage,
} from 'naive-ui'
import { Icon } from '@iconify/vue'
import { useBridge } from '@/composables/useBridge'

const { apiGet, apiPost } = useBridge()
const dialog = useDialog()
const message = useMessage()
const route = useRoute()
// v4.1.8：支持 /config?group=humanize 深链，从总览卡片直达对应分组
const activeTab = ref('')

const loading = ref(true)
const saving = ref(false)
const groups = ref<any>({})
const draft = reactive<Record<string, Record<string, any>>>({})
// v4.1.9：后端读取失败会返回 degraded 标记，页面必须显式提示而不是显示空表单
const loadError = ref('')
// v4.1.5：未保存修改（按配置项逐项比较，显示具体数量）
const baselineSnapshot = ref<Record<string, Record<string, any>> | null>(null)

const GROUP_LABELS: Record<string, string> = {
  persona: '表达基调 · 一键预设',
  style: '表达 · 说话风格与语料',
  humanize: '表达 · 润色去痕',
  time: '感知 · 时间与节奏',
  emotion: '感知 · 情绪温度',
  proactive: '主动 · 聊天与追问',
  typing: '发送 · 延迟与防护',
}
const GROUP_HINTS: Record<string, string> = {
  persona: '一个总档位同时决定时间、情绪和主动聊天风格；选「自定义」才完全按细分开关生效',
  style: '说话风格档案、语料检索、模仿对方习惯与真人感规则开关',
  humanize: '回复发出前的本地去痕清理（不调用 LLM）；质检开关在「说话风格与语料」分组',
  time: '隔多久没聊、聊天热度、久别开口方式、节日历法与生活状态（墙钟由宿主提供）',
  emotion: '心情随聊天自然起伏（热聊/安抚变开心、主动未回变低落）与跨天冷落语气',
  proactive: '沉默后主动找人聊、免打扰时段、开场话题选择与未回轻追问',
  typing: '拟人打字停顿、QQ「对方正在输入…」、连发消息合并（防抖）与防双发规则',
}

// 枚举型配置（schema 带 options）的人类可读标签；未列出的值原样显示。
// v4.8.1 自检：中文优先（旧版英文前缀对普通用户是噪音）。
const OPTION_LABELS: Record<string, string> = {
  custom: '自定义（按细分开关）',
  minimal: '极简（仅沉默时长）',
  simple: '简化',
  standard: '标准',
  full: '完整',
  light: '轻柔',
  balanced: '均衡（默认）',
  expressive: '明显',
  reserved: '克制',
  clingy: '黏人',
  natural: '自然',
  work: '工作',
  snappy: '快节奏（秒回感）',
  unhurried: '慢热从容',
  mixed: '智能 / 混选（默认）',
  coarse: '粗略分档',
  precise: '精确到分钟',
  history: '聊天延续',
  life: '生活近况',
  preset: '预置话题池',
  free: '自由发挥',
}
function optLabel(v: string): string {
  return OPTION_LABELS[v] || v
}

// v4.8.1 自检：人格生效时明确提示「细分开关暂不生效」，避免用户改了没反应
const PERSONA_LABELS: Record<string, string> = {
  custom: '自定义',
  reserved: '克制',
  natural: '自然',
  clingy: '黏人',
  work: '工作',
}
const personaPreset = computed(() => String(draft.persona?.preset || 'custom'))
const personaLabel = computed(
  () => PERSONA_LABELS[personaPreset.value] || personaPreset.value,
)

const dirtyCount = computed(() => {
  const base = baselineSnapshot.value
  if (loading.value || !base) return 0
  let n = 0
  for (const g of Object.keys(draft)) {
    const bg = base[g] || {}
    for (const k of Object.keys(draft[g])) {
      if (JSON.stringify(bg[k]) !== JSON.stringify(draft[g][k])) n += 1
    }
  }
  return n
})
const dirty = computed(() => dirtyCount.value > 0)
const onlyDirty = ref(false)

function isItemDirty(gname: string, key: string): boolean {
  const base = baselineSnapshot.value
  if (loading.value || !base || !draft[gname]) return false
  const bg = base[gname] || {}
  return JSON.stringify(bg[key]) !== JSON.stringify(draft[gname][key])
}

function groupDirtyCount(gname: string): number {
  const base = baselineSnapshot.value
  if (loading.value || !base || !draft[gname]) return 0
  const bg = base[gname] || {}
  const items = groups.value[gname]?.items || {}
  let n = 0
  for (const k of Object.keys(items)) {
    if (JSON.stringify(bg[k]) !== JSON.stringify(draft[gname][k])) n += 1
  }
  return n
}

function revertItem(gname: string, key: string) {
  const base = baselineSnapshot.value
  if (!base || !base[gname] || !(key in base[gname])) return
  draft[gname][key] = JSON.parse(JSON.stringify(base[gname][key]))
}

function toggleOnlyDirty() {
  onlyDirty.value = !onlyDirty.value
  if (onlyDirty.value && groupDirtyCount(activeTab.value) === 0) {
    const target = Object.keys(groups.value).find(g => groupDirtyCount(g) > 0)
    if (target) activeTab.value = target
  }
}

watch(dirtyCount, (n) => {
  if (n === 0 && onlyDirty.value) onlyDirty.value = false
})

// v4.4.0：配置导入/导出（仅改草稿，导入后仍需手动保存）
const importInput = ref<HTMLInputElement | null>(null)

function exportConfig() {
  const payload = {
    exported_at: new Date().toISOString(),
    config: JSON.parse(JSON.stringify(draft)),
  }
  const blob = new Blob([JSON.stringify(payload, null, 2)], {
    type: 'application/json',
  })
  const url = URL.createObjectURL(blob)
  const a = document.createElement('a')
  a.href = url
  a.download = 'humanizer-config.json'
  a.click()
  URL.revokeObjectURL(url)
}

function triggerImport() {
  importInput.value?.click()
}

// v4.6.0：导入先按配置项类型校验并生成预览，确认后才写入草稿
type ImportChange = {
  group: string
  key: string
  label: string
  from: any
  to: any
}
const pendingImport = ref<{
  changes: ImportChange[]
  ignored: string[]
  same: number
} | null>(null)

function validateImportValue(meta: any, value: unknown): string | null {
  const kind = meta?.kind
  if (kind === 'switch') {
    return typeof value === 'boolean' ? null : '需要布尔值'
  }
  if (kind === 'number') {
    if (typeof value !== 'number' || !Number.isFinite(value)) return '需要数字'
    if (meta.integer && !Number.isInteger(value)) return '需要整数'
    if (typeof meta.min === 'number' && value < meta.min) return `不能小于 ${meta.min}`
    if (typeof meta.max === 'number' && value > meta.max) return `不能大于 ${meta.max}`
    return null
  }
  if (kind === 'select') {
    if (typeof value !== 'string') return '需要字符串选项'
    if (value === '') return meta?.clearable === false ? '该选项不能为空' : null
    const options = Array.isArray(meta.options) ? meta.options : []
    return options.some((o: any) => o.value === value) ? null : '不在可选范围内'
  }
  if (kind === 'text' || kind === 'textarea') {
    return typeof value === 'string' ? null : '需要字符串'
  }
  if (kind === 'tags') {
    if (!Array.isArray(value)) return '需要列表'
    return value.every((item) => typeof item === 'string') ? null : '列表项必须都是字符串'
  }
  return '不支持的类型'
}

// v4.7.0：复杂键（数组/对象，如 custom_corpus_files）不做控件，但导入时也要校验类型
function validateComplexValue(current: unknown, value: unknown): string | null {
  if (Array.isArray(current)) {
    if (!Array.isArray(value)) return '需要列表'
    if (!value.every((item) => typeof item === 'string')) return '列表项必须都是字符串'
    return null
  }
  if (current !== null && typeof current === 'object') {
    if (!value || typeof value !== 'object' || Array.isArray(value)) return '需要对象'
    return null
  }
  return typeof value === typeof current ? null : '类型不符'
}

function applyImport() {
  if (!pendingImport.value) return
  let applied = 0
  for (const c of pendingImport.value.changes) {
    draft[c.group][c.key] = c.to
    applied += 1
  }
  pendingImport.value = null
  message.success(`已应用 ${applied} 项配置，确认无误后点击「保存配置」`)
}

function onImportFile(ev: Event) {
  const input = ev.target as HTMLInputElement
  const file = input.files?.[0]
  input.value = ''
  if (!file) return
  const reader = new FileReader()
  reader.onload = () => {
    try {
      const parsed = JSON.parse(String(reader.result || '{}'))
      const payload = parsed && parsed.config ? parsed.config : parsed
      if (!payload || typeof payload !== 'object') {
        throw new Error('文件不是配置对象')
      }
      const changes: ImportChange[] = []
      const ignored: string[] = []
      let same = 0
      for (const gname of Object.keys(groups.value)) {
        const src = (payload as any)[gname]
        if (!src || typeof src !== 'object') continue
        const items = groups.value[gname].items || {}
        for (const [key, meta] of Object.entries(items)) {
          if (!(key in src)) continue
          const value = (src as any)[key]
          const err = validateImportValue(meta, value)
          const label = (meta as any).label || key
          if (err) {
            ignored.push(`${label}（${err}）`)
            continue
          }
          if (JSON.stringify(draft[gname][key]) === JSON.stringify(value)) {
            same += 1
            continue
          }
          changes.push({
            group: gname,
            key,
            label,
            from: draft[gname][key],
            to: value,
          })
        }
        // v4.7.0：复杂键也纳入导入（导出会包含它们，不处理会静默丢失）
        for (const key of Object.keys(draft[gname] || {})) {
          if (key in items || !(key in src)) continue
          const current = draft[gname][key]
          const value = (src as any)[key]
          const label = `${key}（复杂项）`
          const reason = validateComplexValue(current, value)
          if (reason) {
            ignored.push(`${label}（${reason}）`)
            continue
          }
          if (JSON.stringify(current) === JSON.stringify(value)) {
            same += 1
            continue
          }
          changes.push({ group: gname, key, label, from: current, to: value })
        }
        for (const key of Object.keys(src)) {
          if (!(key in (draft[gname] || {}))) ignored.push(`${gname}.${key}（未知键）`)
        }
      }
      for (const gname of Object.keys(payload as any)) {
        if (!(gname in groups.value)) ignored.push(`${gname}（未知分组）`)
      }
      if (!changes.length && !ignored.length) {
        pendingImport.value = null
        message.warning('文件与当前配置一致，无需导入')
        return
      }
      pendingImport.value = { changes, ignored, same }
    } catch (err: any) {
      pendingImport.value = null
      message.error(`导入失败：${err?.message || err}`)
    }
  }
  reader.readAsText(file, 'utf-8')
}

function itemCount(group: any): number {
  return Object.keys(group?.items || {}).length
}

// v4.3.0：配置项搜索——按标签/键名/说明过滤当前分组显示
const search = ref('')

// v4.8.0：简单/专家视图。简单视图按域只露关键旋钮；localStorage 记忆选择。
const SIMPLE_KEYS: Record<string, string[]> = {
  persona: ['preset'],
  style: ['enabled', 'active_style', 'active_style_autofallback', 'enable_retrieval', 'rules_enable', 'qc_enable'],
  humanize: ['enabled', 'remove_emoji'],
  time: ['awareness_mode', 'enable_gap', 'gap_threshold_minutes', 'enable_life'],
  emotion: ['emotion_enable', 'emotion_mode', 'emotion_cold_war'],
  proactive: ['proactive_preset', 'enable_proactive', 'silence_after_minutes', 'proactive_quiet_hours', 'proactive_active_hours', 'proactive_topic_mode'],
  typing: ['enable', 'delay_min', 'delay_max', 'typing_preset', 'debounce_enable', 'presence_enable'],
}

// v4.3.14：专家视图子分区，避免大分组 20+ 项平铺难以查找（未列出的键自动归入末组）。
const EXPERT_SUBSECTIONS: Record<string, { title: string; keys: string[] }[]> = {
  style: [
    { title: '风格档案与提炼', keys: ['enabled', 'active_style', 'active_style_autofallback', 'auto_build_default', 'auto_extract_on_upload', 'rebuild_style', 'extract_model', 'extract_timeout'] },
    { title: '向量检索与缓存', keys: ['enable_retrieval', 'create_kb', 'embedding_provider_id', 'retrieve_top_k', 'rerank_provider_id', 'rerank_candidates', 'retrieval_timeout', 'retrieve_cache_enable', 'retrieve_cache_ttl', 'retrieve_cache_size'] },
    { title: '规则质检与语言镜像', keys: ['rules_enable', 'qc_enable', 'lang_mirror_enable', 'lang_mirror_min_msgs', 'lang_mirror_topk', 'lang_mirror_profanity_filter', 'debug'] },
  ],
  time: [
    { title: '档位与沉默时长感知', keys: ['awareness_mode', 'enable_gap', 'gap_threshold_minutes', 'gap_granularity', 'include_last_chat', 'debug'] },
    { title: '活跃节律与历法', keys: ['rhythm_enable', 'rhythm_hot_ratio', 'rhythm_cold_ratio', 'continuity_inject', 'include_calendar', 'calendar_sensitive_guard', 'calendar_sensitive_extra'] },
    { title: '虚拟日程与心情', keys: ['enable_life', 'enable_llm_timeline', 'schedule', 'fallback_doing', 'day_note', 'mood_enabled', 'mood_pool', 'prompt_template', 'life_extract_model'] },
  ],
  proactive: [
    { title: '触发节奏与时段窗口', keys: ['proactive_preset', 'enable_proactive', 'proactive_track_groups', 'proactive_session_allowlist', 'silence_after_minutes', 'silence_fluctuation_minutes', 'proactive_quiet_hours', 'proactive_quiet_grace_minutes', 'proactive_active_hours'] },
    { title: '话题、提示词与语气', keys: ['proactive_topic_mode', 'proactive_topic_weights', 'proactive_topic_pool', 'proactive_topic_repeat_cooldown_days', 'proactive_prompt', 'proactive_pout_on_unanswered', 'proactive_late_threshold_minutes'] },
    { title: '轻追问、防打扰与保护', keys: ['proactive_max_unanswered', 'proactive_silence_scale_enable', 'proactive_silence_scale_step', 'proactive_silence_scale_cap_minutes', 'proactive_followup_enable', 'proactive_followup_prob', 'proactive_followup_delay_min_minutes', 'proactive_followup_delay_max_minutes', 'proactive_followup_max_unanswered', 'proactive_timeout', 'proactive_regen_guard'] },
  ],
  typing: [
    { title: '节奏预设与打字延迟', keys: ['typing_preset', 'enable', 'delay_min', 'delay_max', 'presence_enable', 'presence_interval', 'presence_max_seconds'] },
    { title: '消息防抖与合并', keys: ['debounce_enable', 'debounce_time', 'enable_adaptive_debounce', 'adaptive_min_wait', 'adaptive_max_wait', 'adaptive_max_total_wait', 'adaptive_short_message_threshold', 'max_session_wait', 'command_prefixes', 'merge_separator', 'enable_recall_filter', 'enable_typing_detection', 'max_typing_wait'] },
    { title: '防重与发送纪律', keys: ['suppress_text_after_voice', 'dedupe_rewrite', 'dedupe_rewrite_threshold', 'send_discipline_enabled', 'send_discipline_debug'] },
  ],
}

function visibleSections(gname: string): { title: string; items: Record<string, any> }[] {
  const items = visibleItems(gname)
  const keys = Object.keys(items)
  if (!keys.length) return []
  const defs = EXPERT_SUBSECTIONS[gname]
  if (simpleView.value || search.value.trim() || onlyDirty.value || !defs) {
    return [{ title: '', items }]
  }
  const sections: { title: string; items: Record<string, any> }[] = []
  const used = new Set<string>()
  for (const def of defs) {
    const bucket: Record<string, any> = {}
    for (const k of def.keys) {
      if (items[k]) {
        bucket[k] = items[k]
        used.add(k)
      }
    }
    if (Object.keys(bucket).length) {
      sections.push({ title: def.title, items: bucket })
    }
  }
  const rest: Record<string, any> = {}
  for (const k of keys) {
    if (!used.has(k)) rest[k] = items[k]
  }
  if (Object.keys(rest).length) {
    sections.push({ title: '其他设置', items: rest })
  }
  return sections
}
const SIMPLE_VIEW_KEY = 'humanizer-config-simple'
const simpleView = ref(true)
try {
  simpleView.value = localStorage.getItem(SIMPLE_VIEW_KEY) !== '0'
} catch {
  simpleView.value = true
}
watch(simpleView, (value) => {
  try {
    localStorage.setItem(SIMPLE_VIEW_KEY, value ? '1' : '0')
  } catch {
    /* 忽略 */
  }
})

function visibleItems(gname: string): Record<string, any> {
  const items = groups.value[gname]?.items || {}
  const q = search.value.trim().toLowerCase()
  const baseEntries = Object.entries(items).filter(([key]) =>
    onlyDirty.value ? isItemDirty(gname, key) : true,
  )
  if (q) {
    const out: Record<string, any> = {}
    for (const [key, meta] of baseEntries) {
      const hay = `${(meta as any).label || ''} ${key} ${(meta as any).hint || ''}`.toLowerCase()
      if (hay.includes(q)) out[key] = meta
    }
    return out
  }
  if (onlyDirty.value) return Object.fromEntries(baseEntries)
  if (!simpleView.value) return Object.fromEntries(baseEntries)
  const allow = SIMPLE_KEYS[gname] || []
  const out: Record<string, any> = {}
  for (const key of allow) {
    if (items[key]) out[key] = items[key]
  }
  return out
}
watch(search, (value) => {
  if (!value.trim()) return
  if (Object.keys(visibleItems(activeTab.value)).length) return
  const target = Object.keys(groups.value).find(
    (g) => Object.keys(visibleItems(g)).length > 0,
  )
  if (target) activeTab.value = target
})

// v4.7.0：搜索时在分组 tab 上显示匹配数；有未保存修改时显示角标
function tabLabel(gname: string, label: string): string {
  const q = search.value.trim()
  if (q) return `${label} (${Object.keys(visibleItems(gname)).length})`
  const dc = groupDirtyCount(gname)
  if (dc > 0) return `${label} · ${dc}`
  return label
}

const searchGroupHits = computed(() => {
  if (!search.value.trim()) return []
  return Object.keys(groups.value)
    .map((name) => ({
      name,
      label: groups.value[name]?.label || name,
      count: Object.keys(visibleItems(name)).length,
    }))
    .filter((item) => item.count > 0)
})
const totalSearchMatches = computed(() =>
  searchGroupHits.value.reduce((sum, item) => sum + item.count, 0),
)

// 空默认值也应渲染为多行文本框的配置键（白名单/话题池/提示词/日程等）
const MULTILINE_KEYS = new Set([
  'proactive_session_allowlist',
  'proactive_topic_pool',
  'proactive_prompt',
  'schedule',
  'emotion_soothe_words',
  'calendar_sensitive_extra',
])

// 下拉控件候选项：load() 时后端动态枚举结果已映射进 items[key].options
function selOpts(g: unknown, key: string | number) {
  const gg = groups.value[g as string]
  return gg?.items?.[key as string]?.options || []
}

async function load() {
  loading.value = true
  loadError.value = ''
  try {
    const res: any = await apiGet('config')
    if (!res || !res.ok) throw new Error((res && res.error) || '配置读取失败')
    if (res.degraded) loadError.value = String(res.error || '后端配置不完整')
    const config = res.config || {}
    const schemaMeta = res.schema_meta || {}
    // 后端动态枚举的下拉选项（key 形如 "style/embedding_provider_id"）
    const dynOptions: Record<string, string[]> = res.options || {}
    groups.value = {}
    for (const g of Object.keys(GROUP_LABELS)) {
      const values = config[g] || {}
      const gmeta = schemaMeta[g] || {}
      groups.value[g] = {
        label: GROUP_LABELS[g] || g,
        hint: GROUP_HINTS[g] || '',
        items: {},
      }
      draft[g] = {}
      // 档位键置顶（否则按配置文件键序常落在分组末尾，不易发现）
      const MODE_KEYS = new Set(['awareness_mode', 'emotion_mode', 'proactive_preset', 'typing_preset'])
      const valueKeys = Object.keys(values)
      const orderedKeys = [
        ...valueKeys.filter(k => MODE_KEYS.has(k)),
        ...valueKeys.filter(k => !MODE_KEYS.has(k)),
      ]
      for (const key of orderedKeys) {
        draft[g][key] = values[key]
        const kmeta = (gmeta.items && gmeta.items[key]) || {}
        // 渲染语义类型归一化：boolean → 开关、number → 数字框、
        // 字符串列表（非 file 类型，如 command_prefixes）→ 标签组、
        // 长文本/多行键 → textarea、其余文本 → 输入框。
        const t = typeof values[key]
        const schemaType = String(kmeta.type || '').toLowerCase()
        let kind =
          t === 'boolean'
            ? 'switch'
            : t === 'number'
              ? 'number'
              : Array.isArray(values[key]) && schemaType === 'list'
                ? 'tags'
                : t === 'string' &&
                    (schemaType === 'text' ||
                      MULTILINE_KEYS.has(key) ||
                      String(values[key]).length > 60)
                  ? 'textarea'
                  : t === 'string'
                    ? 'text'
                    : 'skip' // file 列表（如 custom_corpus_files）不做控件——防误改类型
        // 后端枚举到动态选项的键 → 下拉；schema 自带 options 的枚举键同样下拉。
        const opts: string[] = [...(dynOptions[`${g}/${key}`] || [])]
        const schemaOpts: string[] = Array.isArray(kmeta.options)
          ? kmeta.options.filter((o: unknown) => typeof o === 'string')
          : []
        for (const o of schemaOpts) {
          if (!opts.includes(o)) opts.push(o)
        }
        if (opts.length) {
          const cur = draft[g][key]
          if (typeof cur === 'string' && cur && !opts.includes(cur)) {
            opts.unshift(cur)
          }
          kind = 'select'
        }
        if (kind !== 'skip') {
          groups.value[g].items[key] = {
            kind,
            integer: kmeta.type === 'int',
            label: kmeta.description || key,
            hint: kmeta.hint || '',
            min: typeof kmeta.min === 'number' ? kmeta.min : undefined,
            max: typeof kmeta.max === 'number' ? kmeta.max : undefined,
            clearable: kind === 'select' ? schemaOpts.length === 0 : undefined,
            options: kind === 'select' ? opts.map(o => ({ label: optLabel(o), value: o })) : [],
          }
        }
      }
    }
    const requested = String(route.query.group || '')
    activeTab.value =
      requested && groups.value[requested]
        ? requested
        : Object.keys(groups.value)[0] || ''
    baselineSnapshot.value = JSON.parse(JSON.stringify(draft))
  } catch (e: any) {
    loadError.value = e?.message || String(e)
    message.error('配置读取失败: ' + e.message)
  } finally {
    loading.value = false
  }
}

async function save() {
  saving.value = true
  try {
    // draft 是 reactive() 的 Proxy，postMessage 结构化克隆无法克隆 Proxy，
    // 必须深拷贝成普通对象再传给桥（否则报 "could not be cloned"）。
    const payload: Record<string, any> = {}
    for (const g of Object.keys(draft)) {
      const cloned = JSON.parse(JSON.stringify(draft[g]))
      const items = groups.value[g]?.items || {}
      for (const [k, meta] of Object.entries(items)) {
        const kind = (meta as any)?.kind
        if ((kind === 'select' || kind === 'text' || kind === 'textarea') && cloned[k] == null) {
          cloned[k] = ''
        }
      }
      payload[g] = cloned
    }
    const res: any = await apiPost('config/save', payload)
    if (res && res.ok) {
      message.success('配置已保存')
      await load()
    } else {
      const detail = res?.errors
        ? Object.entries(res.errors)
            .slice(0, 3)
            .map(([k, v]) => `${k}: ${v}`)
            .join('；')
        : ''
      message.error(
        '保存失败: ' +
          ((res && res.error) || '未知错误') +
          (detail ? `（${detail}）` : ''),
      )
    }
  } catch (e: any) {
    message.error('保存失败: ' + e.message)
  } finally {
    saving.value = false
  }
}

function handleBeforeUnload(ev: BeforeUnloadEvent) {
  if (!dirty.value) return
  ev.preventDefault()
  ev.returnValue = ''
}

onBeforeRouteLeave(() => {
  if (!dirty.value) return true
  return new Promise<boolean>((resolve) => {
    dialog.warning({
      title: '有未保存的配置修改',
      content: `当前有 ${dirtyCount.value} 项修改尚未保存，离开页面将丢失这些修改。确定离开？`,
      positiveText: '离开并放弃',
      negativeText: '留在当前页',
      onPositiveClick: () => resolve(true),
      onNegativeClick: () => resolve(false),
      onClose: () => resolve(false),
    })
  })
})

onMounted(() => {
  window.addEventListener('beforeunload', handleBeforeUnload)
  load()
})
onBeforeUnmount(() => {
  window.removeEventListener('beforeunload', handleBeforeUnload)
})
</script>

<style scoped>
.cfg-card {
  --n-padding-middle: 4px 20px 22px;
  /* v4.8.1 自检：卡片是 flex/grid 子项时允许收缩，避免 tabs 把页面撑宽 */
  min-width: 0;
}
.cfg-card :deep(.n-tabs),
.cfg-card :deep(.n-tabs-nav) {
  min-width: 0;
}
.cfg-card :deep(.n-tabs-nav) {
  margin-bottom: 2px;
}
.persona-note {
  margin: 10px 0 0;
}

/* 分组标题：说明 + 项数徽标 */
.group-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin: 14px 0 16px;
}
.group-hint {
  margin: 0;
  font-size: 13px;
  line-height: 1.6;
  color: var(--hz-text-3);
}
.group-count {
  flex-shrink: 0;
  padding: 2px 10px;
  border: 1px solid var(--hz-hairline);
  border-radius: 9999px;
  background: var(--hz-pink-soft);
  font-size: 12px;
  color: var(--hz-text-3);
  font-variant-numeric: tabular-nums;
}

/* 两列设置卡：每项自包含，控制类型不同也不会破坏对齐 */
.cfg-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}
.cfg-item {
  display: flex;
  flex-direction: column;
  gap: 10px;
  min-height: 96px;
  padding: 13px 15px 14px;
  border: 1px solid var(--hz-hairline);
  border-radius: 14px;
  background: var(--hz-card-2);
  transition: border-color 0.2s var(--hz-ease), background 0.2s var(--hz-ease);
}
.cfg-item:hover {
  border-color: var(--hz-gold-border);
}
.cfg-item.dirty {
  border-color: var(--hz-gold-border);
  box-shadow: inset 3px 0 0 var(--hz-gold);
}
.cfg-revert {
  border: 1px solid var(--hz-gold-border);
  background: var(--hz-gold-soft);
  color: var(--hz-gold);
  border-radius: 999px;
  padding: 1px 8px;
  font-size: 11px;
  line-height: 1.5;
  cursor: pointer;
  flex-shrink: 0;
  transition: opacity 0.15s ease;
}
.cfg-revert:hover {
  opacity: 0.85;
}
.cfg-item.wide {
  grid-column: 1 / -1;
}
.cfg-item-head {
  display: flex;
  align-items: center;
  gap: 6px;
  min-height: 18px;
}
.cfg-label {
  font-size: 13px;
  font-weight: 500;
  line-height: 1.4;
  color: var(--hz-text-2);
}
.lbl-info {
  flex-shrink: 0;
  font-size: 14px;
  opacity: 0.5;
  cursor: help;
}
.tip-text {
  white-space: pre-wrap;
  word-break: break-word;
}
.cfg-key {
  margin-left: auto;
  max-width: 42%;
  overflow: hidden;
  white-space: nowrap;
  text-overflow: ellipsis;
  font-family: var(--hz-mono, ui-monospace, monospace);
  font-size: 10.5px;
  color: var(--hz-text-3);
  opacity: 0.55;
}
.cfg-item-ctl {
  margin-top: auto;
  display: flex;
  align-items: center;
  gap: 10px;
}
.cfg-item-ctl :deep(.n-input),
.cfg-item-ctl :deep(.n-base-selection) {
  width: 100%;
}
.switch-state {
  font-size: 12px;
  color: var(--hz-text-3);
}
.ctl-number {
  width: 160px !important;
}

/* v4.3.13：搜索 + 视图切换同排紧凑排布 */
.cfg-toolbar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 12px;
}
.cfg-search {
  flex: 1 1 280px;
  max-width: 460px;
}
/* v4.8.0：简单/专家视图切换条 */
.cfg-viewbar {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  padding: 6px 12px;
  border: 1px solid var(--hz-border);
  border-radius: 10px;
  background: var(--hz-card-2);
}
.cfg-viewhint {
  font-size: 12.5px;
  color: var(--hz-text-2);
}
.search-summary {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  margin-bottom: 12px;
  padding: 8px 12px;
  border: 1px solid var(--hz-hairline);
  border-radius: 10px;
  background: var(--hz-card-2);
  font-size: 12.5px;
  color: var(--hz-text-2);
}
.search-jump {
  padding: 3px 10px;
  border-radius: 9999px;
  border: 1px solid var(--hz-hairline);
  background: var(--hz-card);
  color: var(--hz-text-2);
  font-size: 12px;
  cursor: pointer;
  transition: border-color 0.2s var(--hz-ease), color 0.2s var(--hz-ease), background 0.2s var(--hz-ease);
}
.search-jump:hover,
.search-jump.active {
  border-color: var(--hz-pink);
  color: var(--hz-pink);
  background: var(--hz-pink-soft);
}
.cfg-empty {
  margin-top: 12px;
  opacity: 0.7;
}
.cfg-section + .cfg-section {
  margin-top: 22px;
}
.cfg-subhead {
  display: flex;
  align-items: center;
  justify-content: space-between;
  padding-bottom: 6px;
  margin-bottom: 12px;
  border-bottom: 1px dashed var(--hz-hairline);
}
.cfg-subhead-title {
  font-size: 13px;
  font-weight: 600;
  color: var(--hz-text-2);
}
.cfg-subhead-count {
  font-size: 11.5px;
  color: var(--hz-text-3);
}
/* v4.4.0：导入配置的隐藏文件选择器 */
.hidden-file {
  display: none;
}
/* v4.6.0：导入预览 */
.import-preview {
  margin-bottom: 14px;
}
.import-title {
  font-size: 13px;
  line-height: 1.6;
}
.import-list {
  margin: 8px 0 0;
  padding-left: 18px;
  font-size: 12px;
  line-height: 1.7;
  color: var(--hz-text-2);
}
.import-ignored {
  margin: 8px 0 0;
  font-size: 12px;
  color: var(--hz-text-3);
}
.import-actions {
  margin-top: 10px;
  display: flex;
  gap: 8px;
}

/* 吸底操作条：适配日间/夜间双主题的悬浮条 */
.actions {
  position: sticky;
  bottom: 12px;
  margin-top: 20px;
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
  padding: 12px 16px;
  border-radius: 14px;
  background: var(--hz-card);
  border: 1px solid var(--hz-hairline-strong, var(--hz-hairline));
  box-shadow: 0 8px 24px rgba(40, 28, 14, 0.14);
  z-index: 10;
}
.actions-spacer {
  flex: 1;
}

@media (max-width: 900px) {
  .cfg-grid {
    grid-template-columns: 1fr;
  }
  .cfg-item.wide {
    grid-column: auto;
  }
}
</style>
