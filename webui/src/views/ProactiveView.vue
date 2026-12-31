<template>
  <n-spin :show="loading">
    <template v-if="!loading">
      <div class="proactive-bar">
        <span class="proactive-meta">
          当前状态：<b>{{ enabled ? '已开启' : '未开启' }}</b> · 跟踪中 {{ rows.length }} 个会话
        </span>
        <div class="proactive-actions">
          <n-button size="small" tertiary :loading="refreshing" @click="refresh">
            刷新
          </n-button>
          <router-link to="/config?group=proactive" class="proactive-link">
            <n-button size="small" type="primary" ghost>前往主动配置</n-button>
          </router-link>
        </div>
      </div>

      <n-alert v-if="loadError" type="error" class="mb-4" :bordered="false">
        主动聊天状态读取失败：{{ loadError }}（下表可能为空，不代表没有跟踪会话）
      </n-alert>

      <n-alert v-if="!enabled" type="warning" class="mb-4" :bordered="false">
        主动聊天未启用（「配置」页「主动聊天」分组的开关未开启）。开启后，聊过的会话才会在静默后触发主动消息。
      </n-alert>

      <div class="hz-section">
        <n-card title="会话触发状态">
          <n-data-table
            :columns="columns"
            :data="rows"
            :bordered="false"
            size="small"
            :scroll-x="680"
          />
          <n-empty v-if="!rows.length" description="暂无跟踪中的会话（聊过且未超 24 小时活动）" size="small" class="mt-4" />
        </n-card>
      </div>

      <div class="hz-section">
        <n-card title="当前主动策略一览">
          <div v-if="timelineSlots.length === 48" class="timeline-box">
            <div class="timeline-head">
              <div class="timeline-title-wrap">
                <span class="timeline-title">今日 24 小时发送窗口（北京时间）</span>
                <n-tag size="small" round :type="windowGateTag.type">
                  {{ windowGateTag.text }}
                </n-tag>
              </div>
              <div class="timeline-legend">
                <span class="lg-item"><i class="lg-dot open" />可发送</span>
                <span class="lg-item"><i class="lg-dot quiet" />免打扰</span>
                <span class="lg-item"><i class="lg-dot inactive" />非活跃</span>
                <span v-if="serverNowHm" class="lg-now">现在 {{ serverNowHm }}</span>
              </div>
            </div>
            <div class="timeline-track-wrap">
              <div class="timeline-track">
                <span
                  v-for="(kind, idx) in timelineSlots"
                  :key="idx"
                  class="tl-slot"
                  :class="kind"
                  :title="slotTitle(idx, kind)"
                />
              </div>
              <div
                v-if="serverNowHm"
                class="tl-needle"
                :style="{ left: `${nowPercent}%` }"
                :title="`当前北京时间 ${serverNowHm}`"
              />
            </div>
            <div class="timeline-axis">
              <span>00:00</span>
              <span>06:00</span>
              <span>12:00</span>
              <span>18:00</span>
              <span>24:00</span>
            </div>
          </div>

          <div class="policy-grid">
            <div class="policy-item">
              <span class="policy-k">沉默触发节奏</span>
              <span class="policy-v">对方最后发言后 {{ silence }} ± {{ fluctuation }} 分钟（最低 30 分钟），发出后随机重排</span>
            </div>
            <div class="policy-item">
              <span class="policy-k">免打扰时段</span>
              <span class="policy-v">{{ quiet || '不限制' }}（到期顺延至结束后 +{{ grace }} 分钟缓冲）</span>
            </div>
            <div class="policy-item">
              <span class="policy-k">允许活跃时段</span>
              <span class="policy-v">{{ active || '全天不限' }}（时段外自动顺延到下一个窗口起点）</span>
            </div>
            <div class="policy-item">
              <span class="policy-k">会话白名单</span>
              <span class="policy-v">{{ allowlistText }}</span>
            </div>
            <div class="policy-item">
              <span class="policy-k">连续未回暂停</span>
              <span class="policy-v">{{ maxUnansweredText }}</span>
            </div>
            <div class="policy-item">
              <span class="policy-k">连续不回拉长</span>
              <span class="policy-v">{{ scaleText }}</span>
            </div>
            <div class="policy-item">
              <span class="policy-k">未回复小情绪</span>
              <span class="policy-v">{{ pout ? '已开启（连续未回语气渐进变化，对方回复即恢复）' : '未开启' }}</span>
            </div>
            <div class="policy-item">
              <span class="policy-k">防复读避重</span>
              <span class="policy-v">自动记住每个会话最近 5 条主动消息，生成前提醒换开场，发前拦截雷同复读</span>
            </div>
          </div>
        </n-card>
      </div>
    </template>
  </n-spin>
</template>

<script setup lang="ts">
import { computed, h, onMounted, ref } from 'vue'
import type { DataTableColumns } from 'naive-ui'
import { NAlert, NButton, NCard, NDataTable, NEmpty, NPopover, NSpin, NTag } from 'naive-ui'
import { useBridge } from '@/composables/useBridge'

const { apiGet } = useBridge()
const loading = ref(true)
const refreshing = ref(false)
const state = ref<any>({})
const loadError = ref('')

const enabled = computed(() => !!state.value.enabled)
const silence = computed(() => state.value.silence_after_minutes ?? 45)
const fluctuation = computed(() => state.value.silence_fluctuation_minutes ?? 15)
const quiet = computed(() => state.value.quiet_hours || '')
const grace = computed(() => state.value.quiet_grace_minutes ?? 5)
const pout = computed(() => !!state.value.pout_on_unanswered)
const rows = computed(() => state.value.sessions || [])
const active = computed(() => state.value.active_hours || '')
const allowlist = computed<string[]>(() => state.value.session_allowlist || [])
const allowlistText = computed(() =>
  allowlist.value.length ? `${allowlist.value.length} 个会话（窗口外不发送）` : '不限制（所有会话）',
)
const maxUnanswered = computed(() => Number(state.value.max_unanswered ?? 6))
const maxUnansweredText = computed(() =>
  maxUnanswered.value > 0
    ? `${maxUnanswered.value} 条（达到后暂停该会话，用户再发言自动恢复）`
    : '不限制',
)
const scaleText = computed(() => {
  if (!state.value.silence_scale_enable) return '关闭'
  const step = Number(state.value.silence_scale_step ?? 0.3)
  const cap = Number(state.value.silence_scale_cap_minutes ?? 240)
  return `开启（每次 +${Math.round(step * 100)}%，封顶 ${cap} 分钟）`
})
const timelineSlots = computed<string[]>(() =>
  Array.isArray(state.value.timeline_slots) ? state.value.timeline_slots : [],
)
const serverNowHm = computed(() => String(state.value.server_now_hm || ''))
const nowPercent = computed(() => {
  const m = Number(state.value.server_now_minutes ?? 0)
  return Math.max(0, Math.min(100, (m / 1440) * 100))
})
const windowGateTag = computed(() => {
  if (state.value.quiet_now) return { type: 'error' as const, text: '当前免打扰中' }
  if (state.value.active_now === false) return { type: 'warning' as const, text: '当前非活跃时段' }
  return { type: 'success' as const, text: '当前允许触发' }
})
function slotTitle(idx: number, kind: string): string {
  const pad = (n: number) => String(n).padStart(2, '0')
  const sMin = idx * 30
  const eMin = sMin + 30
  const label = kind === 'quiet' ? '免打扰' : kind === 'inactive' ? '非活跃时段' : '可发送'
  return `${pad(Math.floor(sMin / 60))}:${pad(sMin % 60)} - ${pad(Math.floor(eMin / 60))}:${pad(eMin % 60)} · ${label}`
}

function statusTagType(status: string): 'default' | 'info' | 'success' | 'warning' | 'error' {
  if (status === '已到期') return 'success'
  if (status === '静默中') return 'info'
  if (status === '勿扰中') return 'error'
  if (status === '非活跃时段') return 'warning'
  return 'default'
}

const columns: DataTableColumns<any> = [
  { title: '会话', key: 'umo', ellipsis: { tooltip: true } },
  {
    title: '状态',
    key: 'status',
    width: 112,
    render(row: any) {
      const st = String(row.status || '-')
      return h(NTag, { size: 'small', round: true, type: statusTagType(st) }, { default: () => st })
    },
  },
  {
    title: '暂停原因',
    key: 'paused_reason',
    width: 175,
    render(row: any) {
      const reason = String(row.paused_reason || '')
      if (!reason) return h('span', { style: 'color: var(--hz-text-3)' }, '正常调度')
      return h(NTag, { size: 'small', round: true, type: 'warning' }, { default: () => reason })
    },
  },
  { title: '下次触发', key: 'next_trigger', width: 140 },
  {
    title: '未回复',
    key: 'unanswered',
    width: 96,
    render(row: any) {
      const cur = Number(row.unanswered ?? 0)
      const max = maxUnanswered.value
      const label = max > 0 ? `${cur} / ${max}` : String(cur)
      const type =
        max > 0 && cur >= max
          ? 'error'
          : max > 0 && cur >= Math.max(1, max - 1)
            ? 'warning'
            : 'default'
      return h(NTag, { size: 'small', round: true, type }, { default: () => label })
    },
  },
  {
    title: '用户静默',
    key: 'silence_hours',
    width: 92,
    render(row: any) {
      const hrs = Number(row.silence_hours ?? 0)
      return hrs > 0 ? `${hrs}h` : '<1h'
    },
  },
  {
    title: '最近主动',
    key: 'last_sent',
    ellipsis: { tooltip: true },
    render(row: any) {
      const list = Array.isArray(row.recent_sent) ? row.recent_sent : []
      if (!list.length) return '-'
      const latest = list[list.length - 1]
      const preview = latest?.text
        ? `${latest.time !== '-' ? `[${latest.time}] ` : ''}${latest.text}`
        : '-'
      if (list.length <= 1) return preview
      return h(
        NPopover,
        { trigger: 'hover', style: 'max-width: 360px' },
        {
          trigger: () => h('span', { class: 'recent-trigger' }, `${preview}（近 ${list.length} 条）`),
          default: () =>
            h(
              'div',
              { class: 'recent-pop' },
              list.map((it: any, i: number) =>
                h('div', { key: i, class: 'recent-pop-row' }, [
                  h('span', { class: 'recent-pop-t' }, it.time || '-'),
                  h('span', { class: 'recent-pop-txt' }, it.text || ''),
                ]),
              ),
            ),
        },
      )
    },
  },
]

async function load() {
  loadError.value = ''
  try {
    const res: any = await apiGet('proactive')
    if (!res || !res.ok) throw new Error((res && res.error) || '状态读取失败')
    state.value = res
  } catch (e: any) {
    loadError.value = e?.message || String(e)
    console.error('主动聊天状态读取失败:', e)
  } finally {
    loading.value = false
  }
}

async function refresh() {
  refreshing.value = true
  try {
    await load()
  } finally {
    refreshing.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.proactive-bar {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  margin-bottom: 16px;
}
.proactive-meta {
  font-size: 13px;
  color: var(--hz-text-2);
}
.proactive-actions {
  display: flex;
  align-items: center;
  gap: 8px;
}
.proactive-link {
  text-decoration: none;
}
.mb-4 {
  margin-bottom: 20px;
}
.mt-4 {
  margin-top: 20px;
}
.policy-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px 20px;
}
@media (max-width: 760px) {
  .policy-grid {
    grid-template-columns: 1fr;
  }
}
.policy-item {
  display: flex;
  flex-direction: column;
  gap: 3px;
  padding: 8px 12px;
  border-radius: 10px;
  background: var(--hz-card-2);
  border: 1px solid var(--hz-hairline);
}
.policy-k {
  font-size: 11.5px;
  font-weight: 600;
  color: var(--hz-pink);
}
.policy-v {
  font-size: 12.5px;
  line-height: 1.55;
  color: var(--hz-text-2);
}
.timeline-box {
  margin-bottom: 16px;
  padding: 12px 14px;
  border-radius: 12px;
  background: var(--hz-card-2);
  border: 1px solid var(--hz-hairline);
}
.timeline-head {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 10px;
}
.timeline-title-wrap {
  display: flex;
  align-items: center;
  gap: 8px;
}
.timeline-title {
  font-size: 12.5px;
  font-weight: 600;
  color: var(--hz-text);
}
.timeline-legend {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 10px;
  font-size: 11.5px;
  color: var(--hz-text-3);
}
.lg-item {
  display: inline-flex;
  align-items: center;
  gap: 4px;
}
.lg-dot {
  width: 8px;
  height: 8px;
  border-radius: 3px;
  display: inline-block;
}
.lg-dot.open {
  background: var(--hz-pink);
  opacity: 0.72;
}
.lg-dot.quiet {
  background: #c86472;
  opacity: 0.65;
}
.lg-dot.inactive {
  background: var(--hz-text-3);
  opacity: 0.25;
}
.lg-now {
  font-family: var(--hz-mono, monospace);
  color: var(--hz-gold);
  font-weight: 600;
}
.timeline-track-wrap {
  position: relative;
  padding: 4px 0;
}
.timeline-track {
  display: grid;
  grid-template-columns: repeat(48, minmax(0, 1fr));
  gap: 1.5px;
  height: 16px;
  border-radius: 6px;
  overflow: hidden;
  background: var(--hz-hairline);
}
.tl-slot {
  height: 100%;
  transition: opacity 0.15s ease;
}
.tl-slot.open {
  background: var(--hz-pink);
  opacity: 0.65;
}
.tl-slot.quiet {
  background: repeating-linear-gradient(
    -45deg,
    rgba(200, 100, 114, 0.58),
    rgba(200, 100, 114, 0.58) 3px,
    rgba(200, 100, 114, 0.22) 3px,
    rgba(200, 100, 114, 0.22) 6px
  );
}
.tl-slot.inactive {
  background: var(--hz-text-3);
  opacity: 0.18;
}
.tl-slot:hover {
  opacity: 1;
}
.tl-needle {
  position: absolute;
  top: 0;
  bottom: 0;
  width: 2px;
  transform: translateX(-1px);
  background: var(--hz-gold);
  box-shadow: 0 0 6px var(--hz-gold);
  pointer-events: none;
}
.tl-needle::before {
  content: '';
  position: absolute;
  top: -2px;
  left: -3px;
  width: 8px;
  height: 8px;
  border-radius: 50%;
  background: var(--hz-gold);
}
.timeline-axis {
  display: flex;
  justify-content: space-between;
  margin-top: 5px;
  font-size: 10.5px;
  font-family: var(--hz-mono, monospace);
  color: var(--hz-text-3);
}
.recent-trigger {
  cursor: help;
  text-decoration: underline dotted var(--hz-hairline-strong);
  text-underline-offset: 3px;
}
.recent-pop {
  display: flex;
  flex-direction: column;
  gap: 6px;
}
.recent-pop-row {
  display: flex;
  gap: 8px;
  font-size: 12px;
  line-height: 1.5;
}
.recent-pop-t {
  flex-shrink: 0;
  font-family: var(--hz-mono, monospace);
  color: var(--hz-text-3);
}
.recent-pop-txt {
  color: var(--hz-text-2);
  word-break: break-word;
}
</style>
