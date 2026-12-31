<template>
  <n-spin :show="loading">
    <template v-if="!loading">
      <!-- 顶部 3 项关键比率高亮卡 -->
      <section class="ratio-strip hz-reveal">
        <div v-for="r in ratioCards" :key="r.label" class="ratio-card sk-filigree">
          <div class="ratio-head">
            <span class="ratio-label">{{ r.label }}</span>
            <span class="ratio-badge">{{ r.badge }}</span>
          </div>
          <div class="ratio-val sk-serif">{{ r.value }}</div>
          <div class="ratio-sub">{{ r.sub }}</div>
        </div>
      </section>

      <!-- 全量计数四列卡片网格 -->
      <n-grid :cols="4" responsive="screen" item-responsive :x-gap="16" :y-gap="20">
        <n-grid-item span="4 s:2 m:1" v-for="(s, i) in stats" :key="s.label">
          <StatCard v-bind="s" :delay="i * 25" />
        </n-grid-item>
      </n-grid>

      <n-alert v-if="loadError" type="error" :bordered="false" class="hz-section stats-hint">
        统计读取失败：{{ loadError }}（下列计数器按 0 显示，不代表真实值）
      </n-alert>
      <template v-else>
        <div class="stats-actions">
          <n-button size="small" tertiary :loading="loading" @click="load">
            刷新
          </n-button>
          <n-button size="small" tertiary :loading="resetting" @click="confirmReset">
            重置计数
          </n-button>
        </div>
        <n-alert type="info" :bordered="false" class="hz-section hz-reveal stats-hint" style="animation-delay: 480ms">
          计数器保存在插件数据目录 stats.json，重置后会立即清空。思考较慢的模型本身耗时通常已够长，因此「免额外等待」占多数属于正常现象（不会额外拖慢回复）。
        </n-alert>
      </template>
    </template>
  </n-spin>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import { NAlert, NButton, NGrid, NGridItem, NSpin, useDialog, useMessage } from 'naive-ui'
import StatCard from '@/components/StatCard.vue'
import { useBridge } from '@/composables/useBridge'

const { apiGet, apiPost } = useBridge()
const dialog = useDialog()
const message = useMessage()
const loading = ref(true)
const resetting = ref(false)
const statsData = ref<any>({})
const loadError = ref('')

function pct(num: number, den: number): string {
  if (!den) return '—'
  return `${Math.round((num / den) * 100)}%`
}

const ratioCards = computed(() => {
  const d = statsData.value
  const qcChecked = Number(d.qc_checked) || 0
  const qcHits = Number(d.qc_hits) || 0
  const typingApplied = Number(d.typing_delay_applied) || 0
  const typingSkipped = Number(d.typing_delay_skipped) || 0
  const proSent = Number(d.proactive_sent) || 0
  const proFail =
    (Number(d.proactive_failed) || 0) +
    (Number(d.proactive_timeout) || 0) +
    (Number(d.proactive_model_error) || 0)

  return [
    {
      label: '质检命中率',
      badge: 'AI 味检出',
      value: pct(qcHits, qcChecked),
      sub: `命中 ${qcHits} / 检查 ${qcChecked} 条消息`,
    },
    {
      label: '主动发送成功率',
      badge: '主动送达',
      value: pct(proSent, proSent + proFail),
      sub: `成功 ${proSent} · 失败/超时 ${proFail}`,
    },
    {
      label: '打字延迟免等待占比',
      badge: '回复节奏',
      value: pct(typingSkipped, typingApplied + typingSkipped),
      sub: `无需额外等 ${typingSkipped} · 模拟打字等待 ${typingApplied}`,
    },
  ]
})

const stats = computed(() => [
  { label: '规则清理命中', value: String(statsData.value.rules_hit ?? 0), icon: 'lucide:broom', tone: 'blue', sub: '本地去痕规则实际修改的回复数' },
  { label: '主动消息已发送', value: String(statsData.value.proactive_sent ?? 0), icon: 'lucide:send', tone: 'pink' },
  { label: '风格提炼次数', value: String(statsData.value.style_built ?? 0), icon: 'lucide:sparkles', tone: 'amber' },
  { label: '主动自动取消', value: String(statsData.value.proactive_interject_dropped ?? 0), icon: 'lucide:hand', tone: 'orange', sub: '准备发主动消息前用户先开口了' },
  { label: '质检命中消息', value: String(statsData.value.qc_hits ?? 0), icon: 'lucide:scan-search', tone: 'violet', sub: '触发至少一条质检规则的消息数（仅记录不改写）' },
  { label: '质检检查消息', value: String(statsData.value.qc_checked ?? 0), icon: 'lucide:clipboard-check', tone: 'teal', sub: '执行过质检扫描的消息总数' },
  { label: '分段发送（历史）', value: String(statsData.value.split_sent ?? 0), icon: 'lucide:split', tone: 'cyan', sub: '旧版本已停用功能，仅保留历史累计' },
  { label: '模拟打字等待', value: String(statsData.value.typing_delay_applied ?? 0), icon: 'lucide:keyboard', tone: 'green', sub: '额外停顿以模拟打字耗时的次数' },
  { label: '打字延迟免等待', value: String(statsData.value.typing_delay_skipped ?? 0), icon: 'lucide:clock', tone: 'cyan', sub: '模型思考时间已够长，直接发出不拖慢' },
  { label: '连发消息合并', value: String(statsData.value.debounce_merged ?? 0), icon: 'lucide:layers', tone: 'indigo', sub: '防抖把用户连续碎消息合为一轮的次数' },
  { label: '质检命中规则', value: String(statsData.value.qc_rule_hits ?? 0), icon: 'lucide:scan-search', tone: 'violet', sub: '累计命中规则条数（一条消息可中多条）' },
  { label: '主动草稿被拦截', value: String(statsData.value.proactive_greeting_rejected ?? 0), icon: 'lucide:hand', tone: 'amber', sub: '问候草稿未通过自检被拦下（非接口失败）' },
  { label: '主动模型报错', value: String(statsData.value.proactive_model_error ?? 0), icon: 'lucide:power', tone: 'orange', sub: '模型返回报错信息，已自动拦截未发出' },
  { label: '主动发送失败', value: String(statsData.value.proactive_failed ?? 0), icon: 'lucide:power', tone: 'orange', sub: '生成或发送异常放弃的次数' },
  { label: '主动生成超时', value: String(statsData.value.proactive_timeout ?? 0), icon: 'lucide:clock', tone: 'teal', sub: '等待模型超时放弃的次数' },
])

async function load() {
  loading.value = true
  loadError.value = ''
  try {
    const res: any = await apiGet('stats')
    if (res && res.ok) statsData.value = res.stats || {}
    else loadError.value = (res && res.error) || '后端未返回有效数据'
  } catch (e: any) {
    loadError.value = e?.message || String(e)
    console.error('统计读取失败:', e)
  } finally {
    loading.value = false
  }
}

function confirmReset() {
  dialog.warning({
    title: '重置统计计数',
    content: '将把全部统计计数器清零并立即写入 stats.json。历史累计数据无法恢复，确定继续？',
    positiveText: '重置',
    negativeText: '取消',
    onPositiveClick: async () => {
      resetting.value = true
      try {
        const res: any = await apiPost('stats/reset', {})
        if (res && res.ok) {
          message.success('统计计数已重置')
          await load()
        } else {
          message.error('重置失败: ' + ((res && res.error) || '未知错误'))
        }
      } catch (e: any) {
        message.error('重置失败: ' + (e?.message || String(e)))
      } finally {
        resetting.value = false
      }
    },
  })
}

onMounted(load)
</script>

<style scoped>
.ratio-strip {
  display: grid;
  grid-template-columns: repeat(3, minmax(0, 1fr));
  gap: 16px;
  margin-bottom: 22px;
}
@media (max-width: 760px) {
  .ratio-strip {
    grid-template-columns: 1fr;
  }
}
.ratio-card {
  padding: 18px 20px;
  border-radius: var(--hz-radius-card);
  background: var(--hz-card);
  border: 1px solid var(--hz-hairline);
  box-shadow: var(--hz-shadow-card);
}
.ratio-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
}
.ratio-label {
  font-size: 13px;
  color: var(--hz-text-2);
}
.ratio-badge {
  font-size: 11px;
  padding: 2px 8px;
  border-radius: 999px;
  background: var(--hz-gold-soft);
  color: var(--hz-gold);
}
.ratio-val {
  font-size: 30px;
  font-weight: 600;
  color: var(--hz-text);
  margin-top: 8px;
  font-variant-numeric: tabular-nums;
}
.ratio-sub {
  font-size: 12px;
  color: var(--hz-text-3);
  margin-top: 4px;
}

.stats-hint {
  margin-top: 12px;
}
.stats-actions {
  display: flex;
  justify-content: flex-end;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 16px;
}
:deep(.n-grid-item) {
  min-width: 0;
}
@media (max-width: 640px) {
  .stats-actions {
    justify-content: flex-start;
  }
}
</style>
