<template>
  <n-spin :show="loading">
    <template v-if="!loading">
      <section class="hz-section rules-head">
        <n-space align="center">
          <n-tag round type="primary">共 {{ rules.length }} 条</n-tag>
          <n-tag round>启用 {{ enabledCount }}</n-tag>
          <n-tag round type="info">注入型 {{ injectCount }}</n-tag>
          <n-tag round type="warning">质检型 {{ qcCount }}</n-tag>
          <n-tag v-if="builtinCount" round>内置 {{ builtinCount }}</n-tag>
          <span class="spacer" />
          <n-button size="small" tertiary @click="showPlayground = !showPlayground">
            {{ showPlayground ? '收起试跑台' : '本地试跑检测' }}
          </n-button>
          <n-button size="small" @click="load">刷新</n-button>
          <n-button size="small" type="primary" @click="openAdd">新建规则</n-button>
        </n-space>
      </section>

      <section v-if="showPlayground" class="hz-section playground-sec">
        <n-card size="small" title="本地去痕 & 质检试跑台（0 Token · 不计入运行统计）">
          <div class="pg-samples">
            <span class="pg-samples-lbl">快速填充样本：</span>
            <n-button
              v-for="sp in playgroundSamples"
              :key="sp.label"
              size="tiny"
              tertiary
              @click="fillSample(sp.text)"
            >
              {{ sp.label }}
            </n-button>
          </div>
          <n-input
            v-model:value="pgText"
            type="textarea"
            :autosize="{ minRows: 3, maxRows: 6 }"
            placeholder="粘贴任意一条 AI 回复，立即测试本地去痕清理与当前启用的质检规则会命中什么…"
          />
          <div class="pg-actions">
            <n-button
              size="small"
              type="primary"
              :loading="pgRunning"
              :disabled="!pgText.trim()"
              @click="runPreview"
            >
              立即试跑检测
            </n-button>
            <n-button v-if="pgResult" size="small" quaternary @click="pgResult = null">
              清空结果
            </n-button>
            <span v-if="pgResult && !pgResult.humanize_enabled" class="pg-note">
              提示：当前配置「去痕总开关」已关闭，下方仅演示开启时的清理效果
            </span>
          </div>

          <div v-if="pgResult" class="pg-result">
            <div class="pg-block">
              <div class="pg-block-head">
                <span class="pg-block-title">本地去痕结果</span>
                <n-tag v-if="pgResult.skipped_short" size="tiny" round type="default">
                  短文本（跳过清理，仍做质检）
                </n-tag>
                <n-tag v-else-if="pgResult.clean_changed" size="tiny" round type="info">
                  已清理（命中 {{ pgResult.clean_hits.length }} 项）
                </n-tag>
                <n-tag v-else size="tiny" round type="success">
                  无需清理（原样保留）
                </n-tag>
              </div>
              <p class="pg-cleaned">{{ pgResult.cleaned }}</p>
              <div v-if="pgResult.clean_hits?.length" class="pg-tags">
                <n-tag v-for="(h, i) in pgResult.clean_hits" :key="'ch-' + i" size="tiny" round>
                  {{ h }}
                </n-tag>
              </div>
            </div>

            <div class="pg-block">
              <div class="pg-block-head">
                <span class="pg-block-title">质检规则扫描</span>
                <n-tag v-if="pgResult.qc_hits?.length" size="tiny" round type="warning">
                  命中 {{ pgResult.qc_hits.length }} 条
                </n-tag>
                <n-tag v-else size="tiny" round type="success">
                  全部通过
                </n-tag>
                <span v-if="!pgResult.qc_enabled" class="pg-note">
                  （当前运行期质检开关未开启）
                </span>
              </div>
              <div v-if="pgResult.qc_hits?.length" class="pg-qc-list">
                <div v-for="hit in pgResult.qc_hits" :key="hit.id" class="pg-qc-row">
                  <n-tag size="tiny" round type="warning">{{ hit.severity }} · {{ hit.name }}</n-tag>
                  <span v-if="hit.matched" class="pg-qc-match">命中片段：「{{ hit.matched }}」</span>
                </div>
              </div>
              <p v-else class="pg-empty-ok">当前启用的质检规则均未触发。</p>
            </div>
          </div>
        </n-card>
      </section>

      <section v-if="qcByRule.length" class="hz-section qc-summary">
        <n-card size="small" title="运行期质检命中排行（仅观测，不改写）">
          <n-space :size="8" wrap>
            <n-tag
              v-for="item in qcByRule.slice(0, 8)"
              :key="item.id"
              size="small"
              round
              type="warning"
            >
              {{ item.name }} · {{ item.hits }} 次
            </n-tag>
          </n-space>
          <div v-if="qcRecent.length" class="qc-recent">
            <div v-for="(row, idx) in qcRecent.slice(0, 5)" :key="idx" class="qc-recent-row">
              <span class="qc-recent-time">{{ fmtTime(row.ts) }}</span>
              <n-tag size="tiny" round type="warning">
                {{ (row.rules || []).map((r: any) => r.name).join(' / ') }}
              </n-tag>
              <span class="qc-recent-excerpt">{{ row.excerpt }}</span>
            </div>
          </div>
        </n-card>
      </section>

      <n-alert type="info" :bordered="false" class="hz-section rules-guide">
        <b>注入型</b>在回复前告诉 AI 怎么说话（S1 核心必注 · S2 标准常驻 · S3 轮换补充）；<b>质检型</b>在回复后做扫描统计，仅记录命中用于校准规则，不会改写消息。
      </n-alert>

      <section class="rules-filter">
        <n-radio-group v-model:value="filter" size="small">
          <n-radio-button value="all">全部</n-radio-button>
          <n-radio-button value="inject">注入型</n-radio-button>
          <n-radio-button value="qc">质检型</n-radio-button>
          <n-radio-button value="disabled">已停用</n-radio-button>
        </n-radio-group>
      </section>

      <n-input
        v-model:value="keyword"
        placeholder="搜索规则名 / 内容"
        clearable
        class="rules-search"
      />

      <n-alert v-if="loadError" type="error" :bordered="false" class="rules-empty">
        {{ loadError }}
      </n-alert>
      <n-empty v-else-if="!filtered.length" description="没有匹配的规则" class="rules-empty" />

      <n-grid v-else :cols="2" responsive="screen" item-responsive :x-gap="16" :y-gap="16">
        <n-grid-item v-for="rule in filtered" :key="rule.id" span="2 s:2 m:1">
        <n-card
          class="rule-card"
          :class="{ disabled: !rule.enabled }"
        >
          <div class="rule-top">
            <div class="rule-title">
              <n-tag size="small" round :type="rule.type === 'qc' ? 'warning' : 'info'">
                {{ rule.type === 'qc' ? '质检' : '注入' }}
              </n-tag>
              <span class="rule-name">{{ rule.name }}</span>
              <n-tag v-if="rule.severity" size="small" round>{{ rule.severity }}</n-tag>
              <n-tag v-if="rule.builtin" size="small" round type="default">内置</n-tag>
              <n-tag
                v-if="rule.type === 'qc' && qcHitsFor(rule.id) > 0"
                size="small"
                round
                type="warning"
              >
                命中 {{ qcHitsFor(rule.id) }} 次
              </n-tag>
            </div>
            <n-space align="center" :size="8">
              <n-switch
                :value="!!rule.enabled"
                size="small"
                @update:value="(v: boolean) => toggle(rule, v)"
              />
              <n-button
                v-if="!rule.builtin"
                size="small"
                tertiary
                @click="openEdit(rule)"
              >
                编辑
              </n-button>
              <n-button
                size="small"
                tertiary
                type="error"
                :disabled="rule.builtin"
                @click="remove(rule)"
              >
                删除
              </n-button>
            </n-space>
          </div>
          <p class="rule-content">{{ rule.content }}</p>
          <p v-if="rule.type === 'qc' && rule.qc_pattern" class="rule-pattern">
            <span class="lbl">匹配关键词 / 正则：</span>{{ rule.qc_pattern }}
          </p>
          <p class="rule-id">ID：{{ rule.id }}</p>
        </n-card>
        </n-grid-item>
      </n-grid>
    </template>
  </n-spin>

  <n-modal v-model:show="showAdd" preset="card" :title="editingId ? '编辑自定义规则' : '新建真人感规则'" class="add-modal">
    <n-form label-placement="left" label-width="90">
      <n-form-item label="名称">
        <n-input v-model:value="draft.name" placeholder="例如：不主动提自己是 AI" />
      </n-form-item>
      <n-form-item label="类型">
        <n-select v-model:value="draft.type" :options="typeOptions" />
      </n-form-item>
      <n-form-item label="严重度">
        <n-select v-model:value="draft.severity" :options="severityOptions" />
      </n-form-item>
      <n-form-item label="规则内容">
        <n-input
          v-model:value="draft.content"
          type="textarea"
          :autosize="{ minRows: 3, maxRows: 8 }"
          placeholder="注入型：告诉模型该怎么说话；质检型：描述要避免的表达"
        />
      </n-form-item>
      <n-form-item v-if="draft.type === 'qc'" label="质检关键词">
        <n-input
          v-model:value="draft.qc_pattern"
          placeholder="逗号分隔的触发词/正则关键词，留空则用规则内容"
        />
      </n-form-item>
    </n-form>
    <template #footer>
      <n-space justify="end">
        <n-button @click="showAdd = false">取消</n-button>
        <n-button type="primary" :loading="adding" @click="saveRule">
          {{ editingId ? '保存修改' : '创建' }}
        </n-button>
      </n-space>
    </template>
  </n-modal>
</template>

<script setup lang="ts">
import { computed, onMounted, reactive, ref } from 'vue'
import {
  NAlert,
  NButton,
  NCard,
  NEmpty,
  NForm,
  NFormItem,
  NGrid,
  NGridItem,
  NInput,
  NModal,
  NRadioButton,
  NRadioGroup,
  NSelect,
  NSpace,
  NSpin,
  NSwitch,
  NTag,
  useDialog,
  useMessage,
} from 'naive-ui'
import { useBridge } from '@/composables/useBridge'

const { apiGet, apiPost } = useBridge()
const message = useMessage()
const dialog = useDialog()

const loading = ref(true)
const adding = ref(false)
const showAdd = ref(false)
const editingId = ref('')
const loadError = ref('')
const keyword = ref('')
const filter = ref<'all' | 'inject' | 'qc' | 'disabled'>('all')
const rules = ref<any[]>([])
const qcByRule = ref<any[]>([])
const qcRecent = ref<any[]>([])

// 零 Token 试跑台状态
const showPlayground = ref(false)
const pgText = ref('')
const pgRunning = ref(false)
const pgResult = ref<any>(null)
const playgroundSamples = [
  {
    label: '客服腔 + AI 自称',
    text: '您好！很高兴为您服务。作为一个AI助手，希望能对您有所帮助，如有需要请随时告诉我！',
  },
  {
    label: '省略号开头',
    text: '……其实我刚才一直在想这件事，感觉有点说不上来呢。',
  },
  {
    label: '宏大列举 + 双破折号',
    text: '首先，这件事具有深远意义；其次，它标志着全新阶段——不仅如此——最后，我们应当保持乐观。',
  },
]

function fillSample(text: string) {
  pgText.value = text
  runPreview()
}

async function runPreview() {
  if (!pgText.value.trim()) return
  pgRunning.value = true
  try {
    const res: any = await apiPost('rules/save', {
      action: 'preview',
      text: pgText.value,
    })
    if (res && res.ok) {
      pgResult.value = res
    } else {
      message.error((res && res.error) || '试跑失败')
    }
  } catch (e: any) {
    message.error('试跑失败：' + (e?.message || e))
  } finally {
    pgRunning.value = false
  }
}
const qcHitsMap = computed(() => {
  const m: Record<string, number> = {}
  for (const item of qcByRule.value) {
    if (item && item.id) m[String(item.id)] = Number(item.hits) || 0
  }
  return m
})
function qcHitsFor(id: string): number {
  return qcHitsMap.value[String(id)] || 0
}
function fmtTime(ts: number): string {
  if (!ts) return ''
  const d = new Date(ts * 1000)
  const hh = String(d.getHours()).padStart(2, '0')
  const mm = String(d.getMinutes()).padStart(2, '0')
  return `${hh}:${mm}`
}

const draft = reactive({
  name: '',
  type: 'inject',
  severity: 'S2',
  content: '',
  qc_pattern: '',
})

const typeOptions = [
  { label: '注入型（生成前约束说话方式）', value: 'inject' },
  { label: '质检型（生成后扫描记录，不改写）', value: 'qc' },
]
const severityOptions = [
  { label: 'S1 核心必注', value: 'S1' },
  { label: 'S2 标准常驻', value: 'S2' },
  { label: 'S3 轮换补充', value: 'S3' },
]

const enabledCount = computed(() => rules.value.filter(r => r.enabled).length)
const injectCount = computed(() => rules.value.filter(r => r.type === 'inject').length)
const qcCount = computed(() => rules.value.filter(r => r.type === 'qc').length)
const builtinCount = computed(() => rules.value.filter(r => r.builtin).length)
const filtered = computed(() => {
  const k = keyword.value.trim().toLowerCase()
  return rules.value.filter(r => {
    if (filter.value === 'inject' && r.type !== 'inject') return false
    if (filter.value === 'qc' && r.type !== 'qc') return false
    if (filter.value === 'disabled' && r.enabled) return false
    if (!k) return true
    return (
      String(r.name || '').toLowerCase().includes(k) ||
      String(r.content || '').toLowerCase().includes(k)
    )
  })
})

async function load() {
  loading.value = true
  loadError.value = ''
  try {
    const res: any = await apiGet('rules')
    if (res && res.ok) {
      rules.value = res.rules || []
      qcByRule.value = res.qc?.by_rule || []
      qcRecent.value = res.qc?.recent || []
    } else {
      loadError.value = '规则读取失败：' + ((res && res.error) || '未知错误')
      message.error(loadError.value)
    }
  } catch (e: any) {
    loadError.value = '规则读取失败：' + (e?.message || e)
    message.error(loadError.value)
  } finally {
    loading.value = false
  }
}

async function apply(payload: Record<string, unknown>, okText: string) {
  try {
    const res: any = await apiPost('rules/save', payload)
    if (res && res.ok) {
      rules.value = res.rules || []
      message.success(okText)
      return true
    }
    message.error((res && res.error) || '操作失败')
    return false
  } catch (e: any) {
    message.error('操作失败：' + (e?.message || e))
    return false
  }
}

async function toggle(rule: any, enabled: boolean) {
  await apply(
    { action: enabled ? 'enable' : 'disable', key: rule.id },
    `已${enabled ? '启用' : '停用'}「${rule.name}」`,
  )
}

function remove(rule: any) {
  dialog.warning({
    title: '删除规则',
    content: `确定删除「${rule.name}」吗？该操作可撤销（重新添加即可），内置规则不可删除。`,
    positiveText: '删除',
    negativeText: '取消',
    onPositiveClick: async () => {
      await apply({ action: 'delete', key: rule.id }, `已删除「${rule.name}」`)
    },
  })
}

function openAdd() {
  editingId.value = ''
  draft.name = ''
  draft.type = 'inject'
  draft.severity = 'S2'
  draft.content = ''
  draft.qc_pattern = ''
  showAdd.value = true
}

function openEdit(rule: any) {
  editingId.value = String(rule.id || '')
  draft.name = String(rule.name || '')
  draft.type = String(rule.type || 'inject')
  draft.severity = String(rule.severity || 'S2')
  draft.content = String(rule.content || '')
  draft.qc_pattern = String(rule.qc_pattern || '')
  showAdd.value = true
}

async function saveRule() {
  if (!draft.name.trim()) {
    message.warning('名称不能为空')
    return
  }
  if (!draft.content.trim()) {
    message.warning('规则内容不能为空')
    return
  }
  adding.value = true
  try {
    const isEdit = !!editingId.value
    const payload: Record<string, unknown> = {
      action: isEdit ? 'edit' : 'add',
      name: draft.name.trim(),
      type: draft.type,
      severity: draft.severity,
      content: draft.content.trim(),
      qc_pattern: draft.qc_pattern.trim(),
    }
    if (isEdit) payload.key = editingId.value
    const ok = await apply(
      payload,
      isEdit ? `已更新「${draft.name.trim()}」` : `已创建「${draft.name.trim()}」`,
    )
    if (ok) {
      showAdd.value = false
      editingId.value = ''
    }
  } finally {
    adding.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.rules-head {
  margin-bottom: 12px;
}
.spacer {
  flex: 1;
}
.rules-search {
  max-width: 380px;
  margin-bottom: 12px;
}
.rules-filter {
  margin-bottom: 16px;
}
.qc-summary {
  margin-bottom: 14px;
}
.qc-recent {
  margin-top: 10px;
  padding-top: 8px;
  border-top: 1px solid var(--hz-hairline);
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.qc-recent-row {
  display: flex;
  align-items: baseline;
  gap: 8px;
  font-size: 12.5px;
}
.qc-recent-time {
  color: var(--hz-text-3);
  font-family: var(--hz-mono, monospace);
  font-size: 11.5px;
}
.qc-recent-excerpt {
  color: var(--hz-text-2);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.rules-empty {
  padding: 60px 0;
}
.rules-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.rule-card {
  transition: opacity 0.2s var(--hz-ease);
}
.rule-card.disabled {
  opacity: 0.55;
}
.rule-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
}
.rule-title {
  display: flex;
  align-items: center;
  gap: 8px;
  min-width: 0;
}
.rule-name {
  font-size: 15px;
  font-weight: 600;
  color: var(--hz-text);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}
.rule-content {
  margin: 12px 0 0;
  font-size: 13.5px;
  line-height: 1.7;
  color: var(--hz-text-2);
  white-space: pre-wrap;
  word-break: break-word;
}
.rule-pattern {
  margin: 8px 0 0;
  font-size: 12.5px;
  color: var(--hz-text-3);
  word-break: break-word;
}
.lbl {
  color: var(--hz-text-3);
}
.rule-id {
  margin: 8px 0 0;
  font-size: 11.5px;
  color: var(--hz-text-3);
  font-family: var(--hz-mono, monospace);
}
.add-modal {
  max-width: 640px;
}
.playground-sec {
  margin-bottom: 16px;
}
.pg-samples {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
  margin-bottom: 10px;
}
.pg-samples-lbl {
  font-size: 12px;
  color: var(--hz-text-3);
}
.pg-actions {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 8px;
  margin-top: 10px;
}
.pg-note {
  font-size: 11.5px;
  color: var(--hz-text-3);
}
.pg-result {
  margin-top: 14px;
  padding-top: 12px;
  border-top: 1px solid var(--hz-hairline);
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 12px;
}
@media (max-width: 760px) {
  .pg-result {
    grid-template-columns: 1fr;
  }
}
.pg-block {
  padding: 10px 12px;
  border-radius: 10px;
  background: var(--hz-card-2);
  border: 1px solid var(--hz-hairline);
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.pg-block-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
}
.pg-block-title {
  font-size: 12.5px;
  font-weight: 600;
  color: var(--hz-text);
}
.pg-cleaned {
  margin: 0;
  font-size: 13px;
  line-height: 1.65;
  color: var(--hz-text-2);
  white-space: pre-wrap;
  word-break: break-word;
}
.pg-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 5px;
}
.pg-qc-list {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.pg-qc-row {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
  font-size: 12px;
}
.pg-qc-match {
  color: var(--hz-text-2);
  word-break: break-word;
}
.pg-empty-ok {
  margin: 0;
  font-size: 12.5px;
  color: var(--hz-text-3);
}
</style>
