<template>
  <div>
    <!-- 会话选择与筛选工具栏 -->
    <div class="records-bar mb-4">
      <div class="records-session">
        <n-select
          v-model:value="selectedUmo"
          :options="sessionOptions"
          placeholder="选择会话查看聊天记录"
          clearable
          filterable
          class="session-select"
          @update:value="onSelect"
        />
        <n-button tertiary @click="loadSessions">刷新会话</n-button>
      </div>

      <div v-if="selectedUmo && messages.length" class="records-filters">
        <n-radio-group v-model:value="roleFilter" size="small">
          <n-radio-button value="all">全部 ({{ messages.length }})</n-radio-button>
          <n-radio-button value="ai">仅 AI ({{ aiCount }})</n-radio-button>
          <n-radio-button value="proactive">仅主动 ({{ proactiveCount }})</n-radio-button>
          <n-radio-button value="thinking">含思考 ({{ thinkingCount }})</n-radio-button>
        </n-radio-group>
        <n-input
          v-model:value="keyword"
          size="small"
          clearable
          placeholder="搜索消息内容…"
          class="records-search"
        />
      </div>
    </div>

    <n-alert v-if="sessionsError" type="error" :bordered="false" class="mb-4">
      会话列表读取失败：{{ sessionsError }}
    </n-alert>
    <n-alert v-else-if="loaded && !sessions.length" type="info" :bordered="false" class="mb-4">
      还没有找到任何会话。先和机器人聊几句，再回来查看记录。
    </n-alert>

    <n-alert v-if="historyError" type="error" :bordered="false" class="mb-4">
      消息记录读取失败：{{ historyError }}
    </n-alert>

    <n-card>
      <n-spin :show="historyLoading">
        <n-empty v-if="!selectedUmo" description="选择会话查看消息记录" size="small" class="py-8" />
        <n-empty
          v-else-if="!historyLoading && !messages.length"
          description="该会话暂无消息"
          size="small"
          class="py-8"
        />
        <n-empty
          v-else-if="!historyLoading && !filteredMessages.length"
          description="没有符合当前筛选条件的消息"
          size="small"
          class="py-8"
        />
        <n-space v-else vertical size="small">
          <div
            v-for="item in filteredMessages"
            :key="item.idx"
            class="bubble-row"
            :class="item.m.role === 'user' ? 'row-user' : 'row-ai'"
          >
            <div class="bubble" :class="item.m.role === 'user' ? 'bubble-user' : 'bubble-ai'">
              <div class="bubble-head">
                <span class="bubble-who">{{ item.m.role === 'user' ? '用户' : 'AI' }}</span>
                <n-tag v-if="item.m.proactive" type="warning" size="tiny" round>主动</n-tag>
                <n-tag v-if="correctedIds.has(item.idx)" type="success" size="tiny" round>
                  已纠错 ✓
                </n-tag>
                <span class="bubble-spacer" />
                <n-button
                  v-if="item.m.role !== 'user' && item.m.text"
                  size="tiny"
                  quaternary
                  class="correct-btn"
                  title="把这句不自然的说法记录到风格档案里，让 AI 以后避开"
                  @click="openCorrect(item)"
                >
                  纠错这句
                </n-button>
              </div>
              <div class="msg-text">{{ item.m.text }}</div>
              <n-collapse v-if="item.m.thinking" class="thinking-collapse">
                <n-collapse-item title="当时的思考过程" name="thinking">
                  <div class="thinking-text">{{ item.m.thinking }}</div>
                </n-collapse-item>
              </n-collapse>
            </div>
          </div>
        </n-space>
      </n-spin>
    </n-card>
  </div>

  <!-- 一键纠错弹窗（复用 styles/correct 接口，直接写入目标风格档案） -->
  <n-modal
    v-model:show="showCorrectModal"
    preset="card"
    title="一键纠错 · 教 AI 以后别这样说"
    class="correct-modal"
  >
    <n-alert v-if="!styleOptions.length" type="warning" :bordered="false" class="mb-4">
      当前还没有可用的风格档案，请先前往
      <router-link to="/styles" class="modal-link">语料与风格</router-link>
      生成一套风格后再记录纠错。
    </n-alert>

    <n-form v-else label-placement="top" :show-feedback="false" class="correct-form">
      <n-form-item label="写入到哪个风格档案">
        <n-select
          v-model:value="correctDraft.styleName"
          :options="styleOptions"
          placeholder="选择目标风格"
        />
      </n-form-item>
      <n-form-item label="场景（选填）">
        <n-input
          v-model:value="correctDraft.scene"
          placeholder="如：日常闲聊 / 安慰 / 晚安（留空默认「日常对话」）"
        />
      </n-form-item>
      <n-form-item label="AI 原话（可删减保留不自然的那一句）">
        <n-input
          v-model:value="correctDraft.wrong"
          type="textarea"
          :autosize="{ minRows: 2, maxRows: 5 }"
          placeholder="要避开的不自然表达"
        />
      </n-form-item>
      <n-form-item label="希望改成怎么说">
        <n-input
          v-model:value="correctDraft.right"
          type="textarea"
          :autosize="{ minRows: 2, maxRows: 5 }"
          placeholder="写出更像真人的说法，例如：直接说事，别用「非常理解您的感受」"
        />
      </n-form-item>
    </n-form>

    <template #footer>
      <n-space justify="end">
        <n-button @click="showCorrectModal = false">取消</n-button>
        <n-button
          type="primary"
          :loading="submittingCorrect"
          :disabled="!canSubmitCorrect"
          @click="submitCorrect"
        >
          写入风格档案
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
  NCollapse,
  NCollapseItem,
  NEmpty,
  NForm,
  NFormItem,
  NInput,
  NModal,
  NRadioButton,
  NRadioGroup,
  NSelect,
  NSpace,
  NSpin,
  NTag,
  useMessage,
} from 'naive-ui'
import { useBridge } from '@/composables/useBridge'

const { apiGet, apiPost } = useBridge()
const message = useMessage()

const sessions = ref<any[]>([])
const loaded = ref(false)
const selectedUmo = ref<string | null>(null)
const messages = ref<any[]>([])
const historyLoading = ref(false)
const sessionsError = ref('')
const historyError = ref('')

// 筛选与关键词搜索
const roleFilter = ref<'all' | 'ai' | 'proactive' | 'thinking'>('all')
const keyword = ref('')

// 一键纠错状态
const availableStyles = ref<string[]>([])
const activeStyle = ref('')
const showCorrectModal = ref(false)
const submittingCorrect = ref(false)
const correctedIds = ref<Set<number>>(new Set())
const correctDraft = reactive({
  msgIdx: -1,
  styleName: '',
  scene: '',
  wrong: '',
  right: '',
})

// v4.1.9：请求序号——快速切换会话时丢弃过期响应，避免旧会话消息显示在新选择下
let historySeq = 0

const sessionOptions = computed(() =>
  sessions.value.map(s => ({ label: s.label, value: s.umo })),
)
const styleOptions = computed(() =>
  availableStyles.value.map(name => ({
    label: name === activeStyle.value ? `${name}（当前启用）` : name,
    value: name,
  })),
)

const aiCount = computed(() => messages.value.filter(m => m.role !== 'user').length)
const proactiveCount = computed(() => messages.value.filter(m => !!m.proactive).length)
const thinkingCount = computed(() => messages.value.filter(m => !!m.thinking).length)

const filteredMessages = computed(() => {
  const kw = keyword.value.trim().toLowerCase()
  const out: Array<{ idx: number; m: any }> = []
  messages.value.forEach((m, idx) => {
    if (roleFilter.value === 'ai' && m.role === 'user') return
    if (roleFilter.value === 'proactive' && !m.proactive) return
    if (roleFilter.value === 'thinking' && !m.thinking) return
    if (kw) {
      const hay = `${m.text || ''}\n${m.thinking || ''}`.toLowerCase()
      if (!hay.includes(kw)) return
    }
    out.push({ idx, m })
  })
  return out
})

function sanitizeCorrectionField(raw: string, stripColon = false): string {
  let out = String(raw || '').replace(/→|->/g, ' ')
  if (stripColon) out = out.replace(/[：:]/g, ' ')
  return out.replace(/\s+/g, ' ').trim()
}

const canSubmitCorrect = computed(
  () =>
    !!correctDraft.styleName.trim() &&
    !!sanitizeCorrectionField(correctDraft.wrong) &&
    !!sanitizeCorrectionField(correctDraft.right),
)

async function loadStylesMeta() {
  try {
    const res: any = await apiGet('status')
    if (res && res.ok && res.status) {
      activeStyle.value = String(res.status.active_style || '')
      availableStyles.value = Array.isArray(res.status.styles) ? res.status.styles : []
    }
  } catch {
    /* 风格列表读取失败不阻断记录回看 */
  }
}

async function loadSessions() {
  sessionsError.value = ''
  try {
    const res: any = await apiGet('sessions')
    if (res && res.ok) sessions.value = res.sessions || []
    else sessionsError.value = (res && res.error) || '后端未返回有效数据'
  } catch (e: any) {
    sessionsError.value = e?.message || String(e)
    console.error('会话加载失败:', e)
  } finally {
    loaded.value = true
  }
}

function onSelect(umo: string | null) {
  roleFilter.value = 'all'
  keyword.value = ''
  correctedIds.value = new Set()
  if (!umo) {
    historySeq += 1
    messages.value = []
    historyError.value = ''
    return
  }
  loadHistory(umo)
}

async function loadHistory(umo: string) {
  const seq = ++historySeq
  historyLoading.value = true
  historyError.value = ''
  try {
    const res: any = await apiGet('sessions/history', { umo })
    if (seq !== historySeq) return
    if (res && res.ok) {
      messages.value = res.messages || []
    } else {
      messages.value = []
      historyError.value = (res && res.error) || '后端未返回有效数据'
    }
  } catch (e: any) {
    if (seq !== historySeq) return
    messages.value = []
    historyError.value = e?.message || String(e)
    console.error('历史读取失败:', e)
  } finally {
    if (seq === historySeq) historyLoading.value = false
  }
}

function openCorrect(item: { idx: number; m: any }) {
  correctDraft.msgIdx = item.idx
  correctDraft.styleName = activeStyle.value || availableStyles.value[0] || ''
  correctDraft.scene = item.m.proactive ? '主动开场' : ''
  const raw = String(item.m.text || '').trim().replace(/\s+/g, ' ')
  correctDraft.wrong = raw.length > 140 ? `${raw.slice(0, 140)}…` : raw
  correctDraft.right = ''
  showCorrectModal.value = true
}

async function submitCorrect() {
  if (!canSubmitCorrect.value) return
  submittingCorrect.value = true
  try {
    const scene = sanitizeCorrectionField(correctDraft.scene, true) || '日常对话'
    const wrong = sanitizeCorrectionField(correctDraft.wrong)
    const right = sanitizeCorrectionField(correctDraft.right)
    if (!wrong || !right) {
      message.warning('错误说法与正确说法不能为空')
      return
    }
    const body = `${scene}：${wrong} → ${right}`
    const res: any = await apiPost('styles/correct', {
      name: correctDraft.styleName.trim(),
      body,
    })
    if (!res || res.ok === false) {
      throw new Error((res && res.error) || '保存失败')
    }
    const next = new Set(correctedIds.value)
    if (correctDraft.msgIdx >= 0) next.add(correctDraft.msgIdx)
    correctedIds.value = next
    showCorrectModal.value = false
    message.success(`已写入风格「${correctDraft.styleName}」，后续回复会自动避开这种说法`)
  } catch (e: any) {
    message.error(`保存纠错失败：${e?.message || String(e)}`)
  } finally {
    submittingCorrect.value = false
  }
}

onMounted(() => {
  loadSessions()
  loadStylesMeta()
})
</script>

<style scoped>
.mb-4 {
  margin-bottom: 18px;
}
.py-8 {
  padding: 40px 0;
}
.records-bar {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.records-session {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}
.session-select {
  width: 380px;
  max-width: 100%;
}
.records-filters {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  flex-wrap: wrap;
}
.records-search {
  width: 240px;
  max-width: 100%;
}
.msg-text {
  white-space: pre-wrap;
  word-break: break-word;
  font-size: 13.5px;
  line-height: 1.65;
}
.thinking-collapse {
  margin-top: 8px;
}
.thinking-text {
  white-space: pre-wrap;
  word-break: break-word;
  font-size: 12px;
  color: var(--hz-text-2);
  padding: 10px 12px;
  background: var(--hz-card-2);
  border-radius: 10px;
}

.bubble-row {
  display: flex;
}
.row-user {
  justify-content: flex-start;
}
.row-ai {
  justify-content: flex-end;
}
.bubble {
  max-width: 78%;
  padding: 12px 16px;
  border-radius: 18px;
  font-size: 13.5px;
  transition: transform 0.2s var(--hz-ease), background 0.2s var(--hz-ease);
}
.bubble:hover {
  transform: translateY(-1px);
}
.bubble-user {
  background: var(--hz-card-2);
  border: 1px solid var(--hz-hairline);
  border-bottom-left-radius: 6px;
}
.bubble-ai {
  background: var(--hz-pink-soft);
  border: 1px solid var(--hz-gold-border);
  border-bottom-right-radius: 6px;
}
.bubble-head {
  display: flex;
  align-items: center;
  gap: 6px;
  margin-bottom: 6px;
}
.bubble-who {
  font-size: 11px;
  font-weight: 600;
  color: var(--hz-text-3);
}
.bubble-spacer {
  flex: 1 1 auto;
}
.correct-btn {
  opacity: 0.72;
  font-size: 11.5px;
}
.bubble:hover .correct-btn {
  opacity: 1;
}
.correct-modal {
  max-width: 560px;
  width: 92vw;
}
.correct-form {
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.modal-link {
  color: var(--hz-pink);
  text-decoration: underline;
}
</style>
