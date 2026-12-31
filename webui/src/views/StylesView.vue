<template>
  <n-spin :show="loading">
    <template v-if="!loading">
      <n-alert v-if="loadError" type="error" :bordered="false" class="mb-4">
        {{ loadError }}（以下统计或档案列表可能不完整）
      </n-alert>

      <!-- ① 顶部语料概览 + 主操作栏 -->
      <section class="hz-section">
        <div class="mini-stats">
          <StatCard class="mini" icon="lucide:user" label="用户语料" :value="`${corpus.user?.pairs ?? 0} 条`" :delay="0" />
          <StatCard class="mini" icon="lucide:package" label="内置语料" :value="`${corpus.builtin?.pairs ?? 0} 条`" :delay="60" />
          <StatCard class="mini" icon="lucide:layers" label="有效语料（合并）" :value="`${corpus.effective?.pairs ?? 0} 条`" :delay="120" />
        </div>

        <div class="toolbar">
          <div class="toolbar-copy">
            <span class="sk-serif toolbar-title">风格曲谱库</span>
            <span class="toolbar-sub">点击任意档案卡片打开右侧抽屉，支持一键切换与「TA 绝不会这样说」定向纠错</span>
          </div>
          <div class="toolbar-actions">
            <n-button type="primary" size="small" @click="showImportModal = true">
              导入语料
            </n-button>
            <n-button size="small" tertiary @click="showGenerateModal = true">
              + 生成风格档案
            </n-button>
            <n-button size="small" quaternary @click="openDrawerFor(current || (styles[0]?.name ?? ''))">
              快速纠错
            </n-button>
          </div>
        </div>

        <n-alert v-if="lastImport" :type="lastImport.ok ? 'success' : 'error'" :bordered="false" class="mt-3">
          {{ lastImport.text }}
        </n-alert>
      </section>

      <!-- ② 风格曲谱画廊（替代旧版堆叠长表） -->
      <section class="hz-section">
        <div v-if="styles.length" class="style-gallery">
          <div
            v-for="(row, idx) in styles"
            :key="row.name"
            class="style-card hz-lift hz-reveal sk-staff-bg"
            :class="{ active: row.name === current, 'sk-filigree': row.name === current }"
            :style="{ animationDelay: `${idx * 45}ms` }"
            @click="openDrawerFor(row.name)"
          >
            <div class="style-card-top">
              <span class="opus-tag">Op.{{ String(idx + 1).padStart(2, '0') }}</span>
              <n-tag v-if="row.name === current" size="small" round type="primary">
                正在演奏 · 启用中
              </n-tag>
              <n-tag v-else size="small" round>
                备选曲谱
              </n-tag>
            </div>
            <h3 class="style-card-name sk-serif">{{ row.name }}</h3>
            <p class="style-card-desc">
              {{ row.description || row.persona || (row.name === current ? '当前所有对话均按此说话风格进行检索与润色注入。' : '点击打开抽屉查看风格画像、切换启用或管理定向纠错。') }}
            </p>
            <div v-if="cardChips(row).length" class="style-card-chips">
              <span v-for="chip in cardChips(row)" :key="chip" class="style-chip">{{ chip }}</span>
            </div>
            <div class="style-card-foot">
              <span class="style-card-link">展开详情与纠错 →</span>
              <n-button
                v-if="row.name !== current"
                size="tiny"
                tertiary
                type="primary"
                @click.stop="useStyle(row.name)"
              >
                直接启用
              </n-button>
            </div>
          </div>
        </div>

        <n-card v-else class="sk-filigree">
          <div class="empty-gallery">
            <p class="sk-serif empty-title">曲谱架还是空的</p>
            <p class="empty-sub">先导入几段聊天语料（或直接使用内置 520 条精选语料），即可一键提炼说话风格。</p>
            <div class="empty-actions">
              <n-button type="primary" size="small" @click="showGenerateModal = true">立即生成第一套风格</n-button>
              <n-button size="small" tertiary @click="showImportModal = true">导入自己的语料</n-button>
            </div>
          </div>
        </n-card>
      </section>
    </template>
  </n-spin>

  <!-- 抽屉：风格切换 + 档案画像 + 纠错管理 -->
  <n-drawer v-model:show="drawerOpen" :width="480" placement="right">
    <n-drawer-content :title="drawerStyle ? `曲谱详情 · ${drawerStyle}` : '记录纠错'" closable>
      <div class="drawer-body">
        <div v-if="drawerStyle" class="drawer-status">
          <div class="drawer-status-row">
            <span class="sk-serif drawer-style-name">{{ drawerStyle }}</span>
            <n-tag v-if="drawerStyle === current" size="small" round type="primary">当前启用</n-tag>
            <n-tag v-else size="small" round>未启用</n-tag>
          </div>
          <p v-if="drawerProfile?.description" class="drawer-desc">{{ drawerProfile.description }}</p>
          <p v-if="drawerProfile?.persona && drawerProfile.persona !== drawerProfile.description" class="drawer-persona">
            {{ drawerProfile.persona }}
          </p>
          <n-button
            v-if="drawerStyle !== current"
            type="primary"
            size="small"
            block
            @click="useStyle(drawerStyle)"
          >
            切换并启用这套风格
          </n-button>
        </div>

        <div v-if="drawerProfile && hasProfileDetails" class="drawer-section profile-detail-box">
          <h4 class="sk-serif drawer-sec-title">风格画像一览</h4>
          <div v-if="drawerProfile.catchphrases?.length" class="detail-group">
            <span class="detail-k">常用口癖</span>
            <div class="detail-tags">
              <n-tag v-for="(c, i) in drawerProfile.catchphrases.slice(0, 12)" :key="'cp-' + i" size="small" round>
                {{ c }}
              </n-tag>
            </div>
          </div>
          <div v-if="drawerProfile.sentence_patterns?.length" class="detail-group">
            <span class="detail-k">句式习惯</span>
            <ul class="detail-list">
              <li v-for="(s, i) in drawerProfile.sentence_patterns.slice(0, 6)" :key="'sp-' + i">{{ s }}</li>
            </ul>
          </div>
          <div v-if="drawerProfile.emotion_expressions?.length" class="detail-group">
            <span class="detail-k">情绪表达</span>
            <ul class="detail-list">
              <li v-for="(e, i) in drawerProfile.emotion_expressions.slice(0, 6)" :key="'em-' + i">{{ e }}</li>
            </ul>
          </div>
          <div v-if="drawerProfile.avoid?.length" class="detail-group">
            <span class="detail-k">避雷表达</span>
            <div class="detail-tags">
              <n-tag v-for="(a, i) in drawerProfile.avoid.slice(0, 10)" :key="'av-' + i" size="small" round type="warning">
                {{ a }}
              </n-tag>
            </div>
          </div>
        </div>

        <div v-if="drawerProfile" class="drawer-section">
          <div class="corr-head">
            <h4 class="sk-serif drawer-sec-title">已有纠错（{{ drawerCorrections.length }} / 20）</h4>
          </div>
          <div v-if="drawerCorrections.length" class="corr-list">
            <div v-for="(item, idx) in drawerCorrections" :key="idx" class="corr-item">
              <div class="corr-item-top">
                <n-tag size="tiny" round type="info">{{ item.scene }}</n-tag>
                <n-button
                  size="tiny"
                  quaternary
                  type="error"
                  :loading="deletingCorrIdx === idx"
                  @click="removeCorrection(idx)"
                >
                  删除
                </n-button>
              </div>
              <div class="corr-item-diff">
                <span class="corr-wrong">{{ item.wrong }}</span>
                <span class="corr-arrow">→</span>
                <span class="corr-right">{{ item.correct }}</span>
              </div>
            </div>
          </div>
          <p v-else class="drawer-sec-hint">还没有纠错记录；在下方追加或到「记录」页对 AI 气泡一键纠错。</p>
        </div>

        <div class="drawer-section">
          <h4 class="sk-serif drawer-sec-title">追加纠错 · 「TA 绝不会这样说」</h4>
          <p class="drawer-sec-hint">
            填写目标风格名与纠错规则，系统会在后续生成中避开错误口吻。
          </p>
          <n-space vertical :size="10">
            <n-input v-model:value="correctName" placeholder="风格名" />
            <n-input
              v-model:value="correctBody"
              type="textarea"
              :autosize="{ minRows: 3, maxRows: 6 }"
              placeholder="格式：场景：错误说法 → 正确说法（如：打招呼：在吗 → 直接说事）"
            />
            <n-button
              type="primary"
              :loading="correcting"
              :disabled="!correctName.trim() || !correctBody.trim()"
              @click="doCorrect"
            >
              追加纠错记录
            </n-button>
          </n-space>
        </div>
      </div>
    </n-drawer-content>
  </n-drawer>

  <!-- 弹窗：导入语料（拖拽上传 + 粘贴文本） -->
  <n-modal v-model:show="showImportModal" preset="card" title="导入对话语料" class="action-modal">
    <n-space vertical :size="12">
      <n-upload
        ref="uploadRef"
        accept=".txt,.json,.jsonl,.csv"
        :max="1"
        :default-upload="false"
        :show-file-list="false"
        @change="onFileChange"
      >
        <n-upload-dragger>
          <div class="upload-inner">
            <Icon icon="lucide:upload-cloud" style="font-size: 30px; color: var(--hz-pink)" />
            <p class="upload-title">拖拽语料文件到这里，或点击选择</p>
            <p class="upload-sub">支持 .txt / .json / .jsonl / .csv，10MB 以内，自动识别格式并去重</p>
          </div>
        </n-upload-dragger>
      </n-upload>

      <div v-if="uploadFile" class="file-chip">
        <Icon icon="lucide:file-text" class="file-chip-icon" />
        <span class="file-chip-name">{{ uploadFile.name }}</span>
        <span class="file-chip-size">{{ fmtSize(uploadFile.size) }}</span>
        <n-button size="tiny" quaternary circle title="移除" @click="clearFile">
          <Icon icon="lucide:x" style="font-size: 14px" />
        </n-button>
      </div>
      <div>
        <n-button type="primary" :loading="uploading" :disabled="!uploadFile" @click="doUpload">
          上传并导入
        </n-button>
      </div>

      <n-divider style="margin: 6px 0">
        <span class="divider-text">或粘贴文本</span>
      </n-divider>

      <n-input
        v-model:value="corpusText"
        type="textarea"
        :autosize="{ minRows: 3, maxRows: 8 }"
        placeholder="粘贴对话语料：每行一句（txt 格式），或 JSON/JSONL/CSV。内容仅用于本地提炼说话风格，提炼时采样片段会发送给 LLM。"
      />
      <div>
        <n-button type="primary" ghost :loading="importing" :disabled="!corpusText.trim()" @click="doImport">
          导入文本
        </n-button>
      </div>
    </n-space>
  </n-modal>

  <!-- 弹窗：生成风格档案 -->
  <n-modal v-model:show="showGenerateModal" preset="card" title="生成风格档案" class="action-modal">
    <n-space vertical :size="12">
      <n-input v-model:value="genName" placeholder="风格名（如：我的风格）" />
      <n-radio-group v-model:value="genSource">
        <n-radio value="corpus">从语料提炼</n-radio>
        <n-radio value="colleague">从人格文本导入</n-radio>
      </n-radio-group>

      <n-input
        v-if="genSource === 'colleague'"
        v-model:value="genBody"
        type="textarea"
        :autosize="{ minRows: 4, maxRows: 8 }"
        placeholder="粘贴 persona.md 全文（或 meta.json），或填写插件数据目录内文件/目录路径"
      />
      <n-text v-else depth="3" style="font-size: 12px">
        从当前「有效语料」采样提炼说话风格，生成后自动启用。
      </n-text>

      <div>
        <n-button type="primary" :loading="generating" :disabled="!genName.trim()" @click="doGenerate">
          生成并启用
        </n-button>
        <n-text v-if="genSource === 'colleague'" depth="3" style="font-size: 12px; margin-left: 10px">
          文件输入限插件数据目录内（安全策略）。生成会调用一次 LLM。
        </n-text>
      </div>
    </n-space>
  </n-modal>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import {
  NAlert,
  NButton,
  NCard,
  NDivider,
  NDrawer,
  NDrawerContent,
  NInput,
  NModal,
  NRadio,
  NRadioGroup,
  NSpace,
  NSpin,
  NTag,
  NText,
  NUpload,
  NUploadDragger,
  useMessage,
} from 'naive-ui'
import { Icon } from '@iconify/vue'
import StatCard from '@/components/StatCard.vue'
import { useBridge } from '@/composables/useBridge'

const { apiGet, apiPost, upload } = useBridge()
const message = useMessage()

const loading = ref(true)
const styles = ref<any[]>([])
const current = ref('')
const corpus = ref<any>({})
const loadError = ref('')

// 弹窗与抽屉状态
const showImportModal = ref(false)
const showGenerateModal = ref(false)
const drawerOpen = ref(false)
const drawerStyle = ref('')

// —— 语料导入状态 ——
const corpusText = ref('')
const importing = ref(false)
const uploading = ref(false)
const uploadFile = ref<File | null>(null)
const uploadRef = ref<any>(null)
const lastImport = ref<{ ok: boolean; text: string } | null>(null)

// —— 生成 / 纠错状态 ——
const genName = ref('')
const genSource = ref('corpus')
const genBody = ref('')
const generating = ref(false)
const correctName = ref('')
const correctBody = ref('')
const correcting = ref(false)
const deletingCorrIdx = ref<number | null>(null)

const drawerProfile = computed(() =>
  styles.value.find(s => s.name === drawerStyle.value) || null,
)
const drawerCorrections = computed<Array<{ scene: string; wrong: string; correct: string }>>(() =>
  Array.isArray(drawerProfile.value?.corrections) ? drawerProfile.value.corrections : [],
)
const hasProfileDetails = computed(() => {
  const p = drawerProfile.value
  if (!p) return false
  return Boolean(
    (p.catchphrases && p.catchphrases.length) ||
    (p.sentence_patterns && p.sentence_patterns.length) ||
    (p.emotion_expressions && p.emotion_expressions.length) ||
    (p.avoid && p.avoid.length),
  )
})

function cardChips(row: any): string[] {
  const out: string[] = []
  const cp = Array.isArray(row?.catchphrases) ? row.catchphrases.length : 0
  const av = Array.isArray(row?.avoid) ? row.avoid.length : 0
  const corr = Array.isArray(row?.corrections) ? row.corrections.length : 0
  if (cp) out.push(`口癖 ${cp}`)
  if (av) out.push(`避雷 ${av}`)
  if (corr) out.push(`纠错 ${corr}`)
  return out
}

function openDrawerFor(name: string) {
  drawerStyle.value = name
  if (name) correctName.value = name
  drawerOpen.value = true
}

function clearFile() {
  uploadFile.value = null
  uploadRef.value?.clear()
}

function fmtSize(bytes: number): string {
  if (!bytes) return ''
  const units = ['B', 'KB', 'MB']
  let v = bytes
  let i = 0
  while (v >= 1024 && i < units.length - 1) {
    v /= 1024
    i++
  }
  return `${v.toFixed(v >= 100 ? 0 : 1)} ${units[i]}`
}

async function load() {
  loading.value = true
  loadError.value = ''
  try {
    const [stylesRes, corpusRes] = await Promise.allSettled([
      apiGet('styles'),
      apiGet('corpus'),
    ])
    if (stylesRes.status === 'fulfilled') {
      const res: any = stylesRes.value
      if (res && res.ok) {
        styles.value = res.styles || []
        current.value = res.current || ''
      } else {
        message.error('风格读取失败: ' + ((res && res.error) || '未知错误'))
        loadError.value = '风格列表读取失败'
      }
    } else {
      message.error('风格读取失败: ' + (stylesRes.reason?.message || String(stylesRes.reason)))
      loadError.value = '风格列表读取失败'
    }
    if (corpusRes.status === 'fulfilled') {
      const res: any = corpusRes.value
      if (res && res.ok) {
        corpus.value = res
      } else {
        message.error('语料读取失败: ' + ((res && res.error) || '未知错误'))
        loadError.value = '语料统计读取失败'
      }
    } else {
      message.error('语料读取失败: ' + (corpusRes.reason?.message || String(corpusRes.reason)))
      loadError.value = '语料统计读取失败'
    }
  } finally {
    loading.value = false
  }
}

async function useStyle(name: string) {
  try {
    const res: any = await apiPost('styles/use', { name })
    if (res && res.ok) {
      message.success('已切换风格: ' + name)
      current.value = name
    } else {
      message.error('切换失败: ' + ((res && res.error) || '未知错误'))
    }
  } catch (e: any) {
    message.error('切换失败: ' + e.message)
  }
}

async function doGenerate() {
  generating.value = true
  try {
    const payload: Record<string, any> = { name: genName.value.trim(), source: genSource.value }
    if (genSource.value === 'colleague') payload.body = genBody.value.trim()
    const res: any = await apiPost('styles/generate', payload)
    if (res && res.ok) {
      message.success('风格档案已生成并启用: ' + genName.value.trim())
      genName.value = ''
      genBody.value = ''
      showGenerateModal.value = false
      await load()
    } else {
      message.error('生成失败: ' + ((res && res.error) || '未知错误'))
    }
  } catch (e: any) {
    message.error('生成失败: ' + e.message)
  } finally {
    generating.value = false
  }
}

async function doCorrect() {
  correcting.value = true
  try {
    const targetName = correctName.value.trim()
    const res: any = await apiPost('styles/correct', {
      name: targetName,
      body: correctBody.value.trim(),
    })
    if (res && res.ok) {
      message.success('纠错记录已追加')
      correctBody.value = ''
      const hit = styles.value.find(s => s.name === targetName)
      if (hit && Array.isArray(res.corrections)) {
        hit.corrections = res.corrections
      } else {
        await load()
      }
    } else {
      message.error('纠错失败: ' + ((res && res.error) || '未知错误'))
    }
  } catch (e: any) {
    message.error('纠错失败: ' + e.message)
  } finally {
    correcting.value = false
  }
}

async function removeCorrection(index: number) {
  if (!drawerStyle.value) return
  deletingCorrIdx.value = index
  try {
    const res: any = await apiPost('styles/correct', {
      action: 'delete',
      name: drawerStyle.value,
      index,
    })
    if (res && res.ok) {
      message.success('已删除该条纠错')
      const hit = styles.value.find(s => s.name === drawerStyle.value)
      if (hit && Array.isArray(res.corrections)) {
        hit.corrections = res.corrections
      } else {
        await load()
      }
    } else {
      message.error('删除失败: ' + ((res && res.error) || '未知错误'))
    }
  } catch (e: any) {
    message.error('删除失败: ' + e.message)
  } finally {
    deletingCorrIdx.value = null
  }
}

function onFileChange(options: { fileList?: Array<{ file?: File | null; status?: string }> }) {
  const list = options.fileList || []
  const last = [...list].reverse().find(it => it.status !== 'removed')
  const f = last?.file ?? null
  if (f && f.size > 10 * 1024 * 1024) {
    message.error('文件超过 10MB 上限')
    uploadFile.value = null
    uploadRef.value?.clear()
    return
  }
  uploadFile.value = f
}

async function doUpload() {
  if (!uploadFile.value) return
  uploading.value = true
  try {
    const res: any = await upload('corpus/upload', uploadFile.value)
    if (res && res.ok) {
      lastImport.value = {
        ok: true,
        text: `已从「${res.filename || uploadFile.value.name}」导入 ${res.inserted} 条语料。`,
      }
      uploadFile.value = null
      uploadRef.value?.clear()
      showImportModal.value = false
      await load()
    } else {
      lastImport.value = { ok: false, text: '上传导入失败：' + ((res && res.error) || '未知错误') }
      message.error('上传导入失败: ' + ((res && res.error) || '未知错误'))
    }
  } catch (e: any) {
    lastImport.value = { ok: false, text: '上传导入失败：' + e.message }
    message.error('上传导入失败: ' + e.message)
  } finally {
    uploading.value = false
  }
}

async function doImport() {
  importing.value = true
  try {
    const res: any = await apiPost('corpus/import', { text: corpusText.value })
    if (res && res.ok) {
      lastImport.value = { ok: true, text: `已从粘贴文本导入 ${res.inserted} 条语料。` }
      corpusText.value = ''
      showImportModal.value = false
      await load()
    } else {
      lastImport.value = { ok: false, text: '文本导入失败：' + ((res && res.error) || '未知错误') }
      message.error('导入失败: ' + ((res && res.error) || '未知错误'))
    }
  } catch (e: any) {
    lastImport.value = { ok: false, text: '文本导入失败：' + e.message }
    message.error('导入失败: ' + e.message)
  } finally {
    importing.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.mb-4 {
  margin-bottom: 16px;
}
.mt-3 {
  margin-top: 12px;
}
.mini-stats {
  display: flex;
  gap: 14px;
  flex-wrap: wrap;
  margin-bottom: 18px;
}
.mini-stats .mini {
  flex: 1;
  min-width: 160px;
}
:deep(.mini .stat-v) {
  font-size: 24px;
  margin-top: 10px;
}
.toolbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 14px;
  flex-wrap: wrap;
  padding: 14px 18px;
  border-radius: var(--hz-radius-card);
  background: var(--hz-card);
  border: 1px solid var(--hz-hairline);
}
.toolbar-copy {
  display: flex;
  flex-direction: column;
  gap: 3px;
}
.toolbar-title {
  font-size: 17px;
  color: var(--hz-text);
}
.toolbar-sub {
  font-size: 12.5px;
  color: var(--hz-text-3);
}
.toolbar-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}

/* 风格曲谱画廊 */
.style-gallery {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(260px, 1fr));
  gap: 16px;
}
.style-card {
  padding: 18px 20px;
  border-radius: var(--hz-radius-card);
  background: var(--hz-card);
  border: 1px solid var(--hz-hairline);
  box-shadow: var(--hz-shadow-card);
  cursor: pointer;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.style-card.active {
  border-color: var(--hz-gold-border);
}
.style-card-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}
.opus-tag {
  font-family: var(--hz-mono);
  font-size: 11.5px;
  padding: 2px 8px;
  border-radius: 999px;
  background: var(--hz-gold-soft);
  color: var(--hz-gold);
}
.style-card-name {
  margin: 2px 0 0;
  font-size: 19px;
  color: var(--hz-text);
  word-break: break-word;
}
.style-card-desc {
  margin: 0;
  font-size: 12.5px;
  line-height: 1.6;
  color: var(--hz-text-2);
  flex: 1;
  display: -webkit-box;
  -webkit-line-clamp: 2;
  -webkit-box-orient: vertical;
  overflow: hidden;
}
.style-card-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.style-chip {
  font-size: 11px;
  padding: 1px 8px;
  border-radius: 999px;
  background: var(--hz-card-2);
  border: 1px solid var(--hz-hairline);
  color: var(--hz-text-3);
}
.style-card-foot {
  padding-top: 10px;
  border-top: 1px solid var(--hz-hairline);
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}
.style-card-link {
  font-size: 12px;
  color: var(--hz-pink);
  font-weight: 500;
}

.empty-gallery {
  text-align: center;
  padding: 26px 12px;
}
.empty-title {
  margin: 0;
  font-size: 18px;
  color: var(--hz-text);
}
.empty-sub {
  margin: 8px 0 16px;
  font-size: 13px;
  color: var(--hz-text-3);
}
.empty-actions {
  display: flex;
  justify-content: center;
  gap: 10px;
  flex-wrap: wrap;
}

/* 抽屉与弹窗 */
.drawer-body {
  display: flex;
  flex-direction: column;
  gap: 20px;
}
.drawer-status {
  padding: 14px;
  border-radius: 12px;
  background: var(--hz-card-2);
  border: 1px solid var(--hz-hairline);
  display: flex;
  flex-direction: column;
  gap: 12px;
}
.drawer-status-row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}
.drawer-style-name {
  font-size: 17px;
  color: var(--hz-text);
}
.drawer-desc,
.drawer-persona {
  margin: 0;
  font-size: 12.5px;
  line-height: 1.6;
  color: var(--hz-text-2);
}
.drawer-persona {
  color: var(--hz-text-3);
}
.profile-detail-box {
  padding: 12px 14px;
  border-radius: 12px;
  background: var(--hz-card-2);
  border: 1px solid var(--hz-hairline);
}
.detail-group {
  display: flex;
  flex-direction: column;
  gap: 6px;
  margin-top: 6px;
}
.detail-k {
  font-size: 11.5px;
  font-weight: 600;
  color: var(--hz-pink);
}
.detail-tags {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
}
.detail-list {
  margin: 0;
  padding-left: 16px;
  font-size: 12.5px;
  line-height: 1.6;
  color: var(--hz-text-2);
}
.corr-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.corr-list {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.corr-item {
  padding: 10px 12px;
  border-radius: 10px;
  background: var(--hz-card-2);
  border: 1px solid var(--hz-hairline);
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.corr-item-top {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}
.corr-item-diff {
  font-size: 12.5px;
  line-height: 1.55;
  display: flex;
  flex-wrap: wrap;
  align-items: baseline;
  gap: 6px;
}
.corr-wrong {
  color: var(--hz-text-3);
  text-decoration: line-through;
}
.corr-arrow {
  color: var(--hz-gold);
  font-weight: 600;
}
.corr-right {
  color: var(--hz-text);
  font-weight: 500;
}
.drawer-section {
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.drawer-sec-title {
  margin: 0;
  font-size: 15px;
  color: var(--hz-text);
}
.drawer-sec-hint {
  margin: 0 0 4px;
  font-size: 12.5px;
  color: var(--hz-text-3);
  line-height: 1.55;
}
.action-modal {
  max-width: 580px;
  width: 92vw;
}

:deep(.n-upload-dragger) {
  border-radius: var(--hz-radius-card);
  background: var(--hz-card-2);
  border: 1.5px dashed var(--hz-hairline-strong);
  transition: border-color 0.2s var(--hz-ease), background 0.2s var(--hz-ease);
}
:deep(.n-upload-dragger:hover) {
  border-color: var(--hz-pink);
  background: var(--hz-pink-soft);
}
.upload-inner {
  display: flex;
  flex-direction: column;
  align-items: center;
  gap: 6px;
  padding: 16px 12px;
}
.upload-title {
  font-size: 14px;
  font-weight: 600;
  color: var(--hz-text);
  margin: 0;
}
.upload-sub {
  font-size: 12px;
  color: var(--hz-text-3);
  margin: 0;
}
.divider-text {
  font-size: 12px;
  color: var(--hz-text-3);
}
.file-chip {
  display: flex;
  align-items: center;
  gap: 8px;
  padding: 10px 14px;
  border-radius: var(--hz-radius-ctl);
  background: var(--hz-pink-soft);
  border: 1px solid var(--hz-gold-border);
}
.file-chip-icon {
  font-size: 18px;
  color: var(--hz-pink);
  flex-shrink: 0;
}
.file-chip-name {
  font-size: 13px;
  font-weight: 600;
  color: var(--hz-pink);
  word-break: break-all;
  flex: 1;
}
.file-chip-size {
  font-size: 11px;
  color: var(--hz-text-2);
  flex-shrink: 0;
}
</style>
