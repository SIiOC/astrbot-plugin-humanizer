<template>
  <n-spin :show="loading">
    <template v-if="!loading">
      <n-alert v-if="loadError" type="error" :bordered="false" class="hz-section">
        控制台数据读取失败：{{ loadError }}（以下状态可能显示为空 / 为 0，不代表真实情况）
      </n-alert>

      <!-- hero：丰川祥子官方立绘双面横幅（白昼私服立绘 ⇄ 月夜 Oblivionis 舞台立绘；支持自定义宽图覆盖） -->
      <section
        class="hero sk-filigree sk-staff-bg"
        :class="[themeMode === 'night' ? 'is-night-stage' : 'is-day-stage', { 'has-custom-banner': hasCustomHeroBanner }]"
      >
        <template v-if="hasCustomHeroBanner">
          <div
            class="hero-artwork"
            aria-hidden="true"
            :style="{
              backgroundImage: `url(${JSON.stringify(heroArtwork)})`,
              backgroundPosition: `right ${heroArtworkPosY}%`,
            }"
          ></div>
          <div class="hero-scrim" aria-hidden="true"></div>
        </template>
        <template v-else>
          <div class="hero-glow" aria-hidden="true"></div>
          <svg class="hero-gear hero-gear-lg sk-gear-spin sk-rich-only" viewBox="0 0 120 120" fill="none" stroke="var(--hz-gold)" stroke-width="1.6" aria-hidden="true">
            <circle cx="60" cy="60" r="40" stroke-dasharray="4 4" />
            <circle cx="60" cy="60" r="24" />
            <path d="M60 10V22M60 98V110M10 60H22M98 60H110M24 24L33 33M87 87L96 96M96 24L87 33M33 87L24 96" />
          </svg>
          <img
            :src="heroArtwork"
            alt="丰川祥子官方立绘"
            class="hero-standee"
            aria-hidden="true"
          />
        </template>

        <div class="hero-top">
          <div class="hero-copy">
            <div class="hero-badges">
              <span class="sk-stage-pill">
                <span class="sk-pulse-dot"></span>
                <span>{{ themeMode === 'night' ? 'Ave Mujica · Key. Oblivionis 演出中' : 'ごきげんよう · 丰川祥子值守中' }}</span>
              </span>
              <span class="sk-gold-pill">
                {{ themeMode === 'night' ? '▽ 忘却之女神 · 蓝玫瑰' : '代表色 #7799CC · 客服 S' }}
              </span>
            </div>
            <h1 class="hero-title">好想成为人类啊</h1>
            <p class="hero-sub">
              {{
                themeMode === 'night'
                  ? '「欢迎来到迷子的乐园。在假面与蓝玫瑰之下，今夜的每一轮拟人对话由 Oblivionis 亲自调校。」'
                  : '「你这个人，满脑子都只想着调参数呢……算了，风格注入、去痕与主动续聊都交给わたくし吧。」'
              }}
            </p>
          </div>
          <div class="hero-actions">
            <n-button size="small" tertiary class="sk-rich-only" @click="onPlayHaruhikage">
              {{ playingTrack === 'haruhikage' ? '⏹ 停止演奏' : '🎹 演奏春日影' }}
            </n-button>
            <n-button size="small" tertiary :loading="refreshing" @click="refresh">
              刷新状态
            </n-button>
          </div>
        </div>
        <div class="hero-chips hz-reveal" style="animation-delay: 80ms">
          <span class="chip" :title="status.started_at ? `启动于 ${fmtTime(status.started_at)}` : '插件运行版本'">
            <Icon icon="lucide:badge-check" style="font-size: 14px" />
            v{{ status.version || '未知' }}
          </span>
          <router-link class="chip chip-link" to="/styles" title="点击管理风格档案">
            <Icon icon="lucide:sparkles" style="font-size: 14px" />
            当前风格：{{ status.active_style || '未启用' }}
          </router-link>
          <router-link class="chip chip-link" to="/config?group=persona" title="点击查看表达基调配置">
            <Icon icon="lucide:users" style="font-size: 14px" />
            基调：{{ status.profile_label || '自定义' }}
          </router-link>
          <span
            v-if="status.active_style_invalid"
            class="chip chip-warn"
            :title="`配置项 active_style 为「${status.active_style_configured || '空'}」，但实际生效为「${status.active_style || '无'}」；可到配置页修正，或重新开启「风格留空时自动回退」`"
          >
            风格配置已失效
          </span>
          <router-link class="chip chip-link" to="/config?group=time" title="点击调整时间感知档位">
            <Icon icon="lucide:clock" style="font-size: 14px" />
            时间：{{ modeLabel(status.awareness_mode) }}
          </router-link>
          <router-link class="chip chip-link" to="/config?group=emotion" title="点击调整情绪机制档位">
            <Icon icon="lucide:heart" style="font-size: 14px" />
            情绪：{{ modeLabel(status.emotion_mode) }}
          </router-link>
          <router-link class="chip chip-link" to="/config?group=proactive" title="点击调整主动聊天预设">
            <Icon icon="lucide:message-circle" style="font-size: 14px" />
            主动：{{ modeLabel(status.proactive_preset) }}
          </router-link>
        </div>
      </section>

      <!-- v4.8.0：首装三步向导（按真实状态显示完成度，可关闭，仅首次展示） -->
      <section v-if="showOnboarding" class="hz-section onboarding hz-reveal" style="animation-delay: 100ms">
        <n-card class="sk-filigree">
          <div class="onb-head">
            <span>第一次用？三步开始</span>
            <span class="onb-progress" :class="{ done: onboardingAllDone }">
              已完成 {{ onboardingDone }} / {{ onboardingSteps.length }}
            </span>
          </div>
          <ul class="onb-steps">
            <li v-for="s in onboardingSteps" :key="s.key" class="onb-step" :class="{ done: s.done }">
              <span class="onb-check">{{ s.done ? '✓' : '○' }}</span>
              <span class="onb-copy">
                <span class="onb-title">{{ s.title }}</span>
                <span class="onb-detail">{{ s.detail }}</span>
              </span>
              <router-link v-if="!s.done" :to="s.to" class="onb-link">
                <n-button size="tiny" tertiary>{{ s.cta }}</n-button>
              </router-link>
              <span v-else class="onb-badge">已完成</span>
            </li>
          </ul>
          <div class="onb-actions">
            <router-link to="/styles">
              <n-button size="small" type="primary">去导入语料</n-button>
            </router-link>
            <router-link to="/config">
              <n-button size="small" tertiary>打开配置</n-button>
            </router-link>
            <n-button size="small" quaternary @click="dismissOnboarding">
              {{ onboardingAllDone ? '完成，收起' : '知道了，不再提示' }}
            </n-button>
          </div>
        </n-card>
      </section>

      <!-- v4.8.2：人格快捷切换（直接写配置，无需进配置页） -->
      <section class="hz-section persona-switch hz-reveal" style="animation-delay: 160ms">
        <n-card title="表达基调预设">
          <p class="dim persona-hint">
            一个总档位同时决定时间、情绪和主动聊天风格；点击立即生效，不会覆盖你保存好的细分设置。
          </p>
          <div class="persona-actions">
            <n-button
              v-for="p in PERSONAS"
              :key="p.value"
              size="small"
              :type="currentProfile === p.value ? 'primary' : 'default'"
              :ghost="currentProfile !== p.value"
              :loading="switchingPersona === p.value"
              :disabled="!!switchingPersona || currentProfile === p.value"
              @click="switchPersona(p.value)"
            >
              {{ p.label }}
            </n-button>
            <span class="persona-current">当前：{{ status.profile_label || '自定义' }}</span>
          </div>
        </n-card>
      </section>

      <!-- 状态瓷贴（瀑布入场 + 开关呼吸点） -->
      <section class="hz-section">
        <n-grid :cols="4" responsive="screen" item-responsive :x-gap="16" :y-gap="16">
          <n-grid-item span="4 s:2 m:1" v-for="card in cards" :key="card.label">
            <StatCard v-bind="card" />
          </n-grid-item>
        </n-grid>
      </section>

      <!-- v4.3.14：非对称 7:5 观测 Bento 区（左：本轮注入构成；右：注入折线 + 缓存命中灯珠） -->
      <section class="hz-section obs-bento hz-reveal" style="animation-delay: 240ms">
        <div class="obs-bento-grid">
          <n-card title="本轮注入构成" class="sk-filigree obs-bento-main">
            <template #header-extra>
              <n-space align="center" :size="8">
                <n-tag v-if="injectBudget.trimmed_turns > 0" size="small" round type="warning">
                  已裁剪 {{ injectBudget.trimmed_turns }} 轮
                </n-tag>
                <n-button
                  size="tiny"
                  tertiary
                  :disabled="!injectPreview.length"
                  @click="showInjectPreview = true"
                >
                  查看本轮注入全文
                </n-button>
              </n-space>
            </template>

            <template v-if="pipeline.length">
              <!-- 极简双段总预算进度条（System 瓷蓝 + Tail 香槟金） -->
              <div v-if="injectBudget.total_budget" class="budget-meter" aria-label="注入总预算占比">
                <div class="budget-track">
                  <span
                    class="budget-seg is-sys"
                    :style="{ width: `${injectSysPct}%` }"
                    :title="`System 注入 ${injectBudget.last_system_chars} 字`"
                  ></span>
                  <span
                    class="budget-seg is-tail"
                    :style="{ width: `${injectTailPct}%` }"
                    :title="`Tail 注入 ${injectBudget.last_tail_chars} 字`"
                  ></span>
                </div>
                <div class="budget-legend">
                  <span><i class="dot-sys"></i>System {{ injectBudget.last_system_chars }} 字</span>
                  <span><i class="dot-tail"></i>Tail {{ injectBudget.last_tail_chars }} 字</span>
                  <span><i class="dot-free"></i>剩余 {{ Math.max(0, injectBudget.total_budget - injectBudget.last_total_chars) }} 字</span>
                  <span class="bm-ratio">{{ injectBudgetPct }}% · {{ injectBudget.last_total_chars }} / {{ injectBudget.total_budget }}</span>
                </div>
              </div>

              <div class="pipe-list">
                <div v-for="p in pipeline" :key="p.name" class="pipe-row">
                  <span class="pipe-label">{{ p.label }}</span>
                  <span class="pipe-place" :class="p.placement === 'system' ? 'is-sys' : 'is-tail'">
                    {{ p.placement === 'system' ? 'SYS' : 'TAIL' }}
                  </span>
                  <div class="pipe-track">
                    <span
                      class="pipe-fill"
                      :class="[
                        p.placement === 'system' ? 'is-sys' : 'is-tail',
                        { 'is-trimmed': p.truncated || p.dropped },
                      ]"
                      :style="{ width: pipeWidth(p) }"
                    ></span>
                  </div>
                  <span class="pipe-num" :title="p.budget ? `单项上限 ${p.budget} 字` : ''">
                    {{ p.last_chars }}<template v-if="p.budget"> / {{ p.budget }}</template> 字
                    <template v-if="p.dropped">（超预算跳过）</template>
                    <template v-else-if="p.truncated">（原 {{ p.raw_chars }}）</template>
                  </span>
                </div>
              </div>
              <p class="dim trend-hint pipe-foot-hint">
                SYS = 常驻提示词（稳定可复用缓存），TAIL = 本轮动态补充；条长按各自单项预算占比渲染。
              </p>
            </template>
            <p v-else class="viz-hint">暂无本轮注入明细，产生一轮对话后将在此展示各分段占比。</p>
          </n-card>

          <div class="obs-bento-side">
            <n-card title="最近注入字符" class="obs-compact-card">
              <template #header-extra>
                <span v-if="injectRecent.length" class="obs-badge">
                  均值 {{ injectRecentAvg }} · 峰值 {{ injectRecentPeak }}
                </span>
              </template>
              <SparkBars :values="injectRecent" />
              <p class="dim trend-hint">最近 {{ injectRecent.length }} 轮 · 悬停圆点看精确字数（虚线为均值）</p>
            </n-card>

            <n-card title="检索缓存命中" class="obs-compact-card">
              <template #header-extra>
                <span
                  v-if="cacheRecent.length"
                  class="obs-badge"
                  :class="{ 'is-good': cacheRecentRate >= 50 }"
                >
                  命中率 {{ cacheRecentRate }}%
                </span>
              </template>
              <SparkBars :values="cacheRecent" hit-mode />
              <p class="dim trend-hint">最近 {{ cacheRecent.length }} 次（最新在右）· 翡绿=命中，空心=未命中</p>
            </n-card>
          </div>
        </div>
      </section>

      <!-- 仪表盘：节奏 / 情绪 / 实时事件流 -->
      <section class="hz-section hz-reveal" style="animation-delay: 300ms">
        <n-grid :cols="2" responsive="screen" item-responsive :x-gap="16" :y-gap="16">
          <n-grid-item span="2 s:2 m:1">
            <n-card title="对话节奏">
              <div class="viz-row">
                <n-tag round :type="rhythmTagType" size="large">{{ rhythmLabel }}</n-tag>
                <span class="viz-score">{{ rhythmScore }}</span>
                <span class="dim">近段活跃度（0-100）</span>
              </div>
              <p class="viz-hint">
                根据最近活跃会话「距上次聊天」间隔判断：热聊时回复更轻快，冷场时语气和节奏适当放缓。
              </p>
            </n-card>
          </n-grid-item>
          <n-grid-item span="2 s:2 m:1">
            <n-card title="最近情绪">
              <template v-if="latestEmotion">
                <div class="viz-row">
                  <n-tag round type="primary">{{ emotionLabel }}</n-tag>
                  <span class="viz-score">{{ emotionScore }}</span>
                </div>
                <p class="viz-hint">
                  会话 {{ shortUmo(latestEmotion.umo) }} · {{ fmtTime(latestEmotion.ts) }} 更新 ·
                  情绪会随时间自然平复；聊得热络或被安抚会回暖，主动发消息久未回复会慢慢低落。
                </p>
              </template>
              <p v-else class="viz-hint">当前所有会话情绪平静。</p>
            </n-card>
          </n-grid-item>
        </n-grid>
      </section>

      <section class="hz-section hz-reveal" style="animation-delay: 360ms">
        <n-grid :cols="2" responsive="screen" item-responsive :x-gap="16" :y-gap="16">
          <n-grid-item span="2 s:2 m:1">
            <n-card title="实时事件流">
              <template v-if="events.length">
                <div v-for="(ev, i) in events" :key="i" class="event-row">
                  <span class="event-time">{{ fmtTime(ev.ts) }}</span>
                  <n-tag size="small" round>{{ ev.tag }}</n-tag>
                  <span class="event-msg">{{ ev.msg }}</span>
                </div>
              </template>
              <p v-else class="viz-hint">暂无事件（插件运行后会自动记录去痕/主动/防抖等行为）。</p>
            </n-card>
          </n-grid-item>
          <n-grid-item span="2 s:2 m:1">
            <n-card title="最近清理明细">
              <template v-if="cleanup.length">
                <div v-for="(row, i) in cleanup" :key="i" class="event-row">
                  <span class="event-time">{{ fmtTime(row.ts) }}</span>
                  <n-tag size="small" round type="success">{{ (row.hits || []).join(' / ') || '命中' }}</n-tag>
                  <span class="event-msg">{{ row.before }} → {{ row.after }}</span>
                </div>
              </template>
              <p v-else class="viz-hint">
                暂无记录：在「配置 → 润色去痕」开启调试日志后，最近 10 次本地规则清理明细会显示在这里。
              </p>
            </n-card>
          </n-grid-item>
        </n-grid>
      </section>
    </template>
  </n-spin>

  <n-modal
    v-model:show="showInjectPreview"
    preset="card"
    title="最近一轮实际注入全文"
    class="preview-modal"
  >
    <template #header-extra>
      <n-button size="tiny" tertiary :disabled="!injectPreview.length" @click="copyInjectPreview">
        复制全文
      </n-button>
    </template>
    <p class="dim preview-meta">
      {{ injectBudget.last_ts ? `记录于 ${fmtTime(injectBudget.last_ts)}` : '暂无记录' }}
      · 共 {{ injectBudget.last_total_chars }} 字（System {{ injectBudget.last_system_chars }} / Tail
      {{ injectBudget.last_tail_chars }}，总预算 {{ injectBudget.total_budget }} 字）
    </p>
    <div v-if="injectPreview.length" class="preview-list">
      <div v-for="seg in injectPreview" :key="seg.name" class="preview-item">
        <div class="preview-item-head">
          <n-space align="center" :size="6">
            <strong>{{ seg.label || seg.name }}</strong>
            <n-tag size="tiny" round :type="seg.placement === 'system' ? 'info' : 'default'">
              {{ seg.placement === 'system' ? 'System' : 'Tail' }}
            </n-tag>
            <n-tag v-if="seg.dropped" size="tiny" round type="warning">超预算跳过</n-tag>
            <n-tag v-else-if="seg.truncated" size="tiny" round type="warning">
              已裁剪（{{ seg.raw_chars }} → {{ seg.chars }} 字）
            </n-tag>
          </n-space>
          <span class="dim">{{ seg.chars }} 字</span>
        </div>
        <pre v-if="seg.text" class="preview-pre">{{ seg.text }}</pre>
        <p v-else class="dim preview-empty-seg">（本段因超出总预算已跳过）</p>
      </div>
    </div>
    <p v-else class="dim">还没有注入记录：触发一轮对话后再刷新即可查看。</p>
  </n-modal>
</template>

<script setup lang="ts">
import { computed, onMounted, ref } from 'vue'
import {
  NAlert,
  NButton,
  NCard,
  NGrid,
  NGridItem,
  NModal,
  NSpace,
  NSpin,
  NTag,
  useDialog,
  useMessage,
} from 'naive-ui'
import { Icon } from '@iconify/vue'
import StatCard from '@/components/StatCard.vue'
import SparkBars from '@/components/SparkBars.vue'
import { useBridge } from '@/composables/useBridge'
import { useSakikoTheme } from '@/composables/useSakikoTheme'
import sakikoDayBanner from '@/assets/sakiko-day-banner.webp'
import sakikoNightBanner from '@/assets/sakiko-night-banner.webp'

const { apiGet, apiPost } = useBridge()
const { themeMode, customVisual, playingTrack, playHaruhikageSnippet } = useSakikoTheme()
const hasCustomHeroBanner = computed(() =>
  themeMode.value === 'night' ? !!customVisual.value.nightBanner : !!customVisual.value.dayBanner,
)
const heroArtwork = computed(() =>
  themeMode.value === 'night'
    ? customVisual.value.nightBanner || sakikoNightBanner
    : customVisual.value.dayBanner || sakikoDayBanner,
)
const heroArtworkPosY = computed(() =>
  themeMode.value === 'night'
    ? customVisual.value.nightBanner
      ? customVisual.value.nightBannerPosY
      : 6
    : customVisual.value.dayBanner
      ? customVisual.value.dayBannerPosY
      : 6,
)
function onPlayHaruhikage() {
  const started = playHaruhikageSnippet()
  if (started) {
    message.warning('「为什么要演奏春日影？！」 —— 丰川祥子', { duration: 3600 })
  }
}
const dialog = useDialog()
const message = useMessage()
const loading = ref(true)
const refreshing = ref(false)
const status = ref<any>({})
const dash = ref<any>({})
const corpus = ref<any>({})
const loadError = ref('')

// v4.7.0：首装向导只在第一次进入时展示，关闭后写 localStorage
const ONBOARDING_KEY = 'humanizer-onboarding-dismissed'
const showOnboarding = ref(false)
try {
  showOnboarding.value = localStorage.getItem(ONBOARDING_KEY) !== '1'
} catch {
  showOnboarding.value = false
}
function dismissOnboarding() {
  showOnboarding.value = false
  try {
    localStorage.setItem(ONBOARDING_KEY, '1')
  } catch {
    /* 忽略 */
  }
}
const injectRecent = computed(() =>
  (dash.value.inject?.recent || []).map((v: any) => Number(v) || 0),
)
const injectRecentAvg = computed(() => {
  if (!injectRecent.value.length) return 0
  const sum = injectRecent.value.reduce((acc: number, v: number) => acc + v, 0)
  return Math.round(sum / injectRecent.value.length)
})
const injectRecentPeak = computed(() =>
  injectRecent.value.length ? Math.max(...injectRecent.value) : 0,
)

// v4.8.2：人格快捷切换 + 注入管线可视化
const PERSONAS = [
  { value: 'reserved', label: '克制' },
  { value: 'natural', label: '自然' },
  { value: 'clingy', label: '黏人' },
  { value: 'work', label: '工作' },
  { value: 'custom', label: '自定义' },
]
const currentProfile = computed(() => String(status.value.profile || 'custom'))

// v4.8.0 / v4.3.13（E-1）：按 /corpus 真实响应结构读取 user.pairs 与 effective.pairs
const corpusUser = computed(() => Number(corpus.value.user?.pairs) || 0)
const corpusTotal = computed(() => Number(corpus.value.effective?.pairs) || 0)
const corpusLoaded = ref(false)
const onboardingSteps = computed(() => {
  const styleName = String(status.value.active_style || '')
  const styleCount = (status.value.styles || []).length
  const styleEnabled = status.value.style_enabled !== false
  const customized =
    ['profile', 'awareness_mode', 'proactive_preset'].some(
      k => String(status.value[k] || 'custom') !== 'custom',
    ) || !['custom', 'balanced'].includes(String(status.value.emotion_mode || 'balanced'))
  return [
    {
      key: 'corpus',
      done: corpusLoaded.value && corpusTotal.value > 0,
      title: '准备语料',
      detail: !corpusLoaded.value
        ? '语料数据读取失败，刷新后可重试'
        : corpusTotal.value > 0
          ? corpusUser.value > 0
            ? `已有 ${corpusTotal.value} 条语料（自己导入 ${corpusUser.value} 条）`
            : `内置 ${corpusTotal.value} 条可用；导入自己的聊天记录会更像你`
          : '还没有可用语料',
      to: '/styles',
      cta: '去导入',
    },
    {
      key: 'style',
      done: !!styleName && styleEnabled,
      title: '启用一套说话风格',
      detail: styleName
        ? styleEnabled
          ? `当前风格：${styleName}（共 ${styleCount} 个）`
          : `风格已配置但未启用：${styleName}`
        : '还没有启用风格',
      to: '/styles',
      cta: '去生成',
    },
    {
      key: 'persona',
      done: customized,
      title: '定下表达基调 / 节奏',
      detail: customized
        ? `当前表达基调：${status.value.profile_label || '自定义'}`
        : '可选：一键表达基调，或按细分开关细调',
      to: '/config?group=persona',
      cta: '去选择',
    },
  ]
})
const onboardingDone = computed(
  () => onboardingSteps.value.filter(s => s.done).length,
)
const onboardingAllDone = computed(
  () => onboardingDone.value === onboardingSteps.value.length,
)
const switchingPersona = ref('')
const showInjectPreview = ref(false)
const pipeline = computed(() => dash.value.inject?.pipeline || [])
const injectBudget = computed(() => ({
  total_budget: Number(dash.value.inject?.budget?.total_budget) || 0,
  last_total_chars: Number(dash.value.inject?.budget?.last_total_chars) || 0,
  last_system_chars: Number(dash.value.inject?.budget?.last_system_chars) || 0,
  last_tail_chars: Number(dash.value.inject?.budget?.last_tail_chars) || 0,
  trimmed_turns: Number(dash.value.inject?.budget?.trimmed_turns) || 0,
  last_ts: Number(dash.value.inject?.budget?.last_ts) || 0,
}))
const injectBudgetPct = computed(() => {
  const cap = injectBudget.value.total_budget
  if (!cap) return 0
  return Math.min(100, Math.round((injectBudget.value.last_total_chars / cap) * 100))
})
const injectSysPct = computed(() => {
  const cap = injectBudget.value.total_budget
  if (!cap) return 0
  return Math.min(100, Math.round((injectBudget.value.last_system_chars / cap) * 1000) / 10)
})
const injectTailPct = computed(() => {
  const cap = injectBudget.value.total_budget
  if (!cap) return 0
  const raw = Math.round((injectBudget.value.last_tail_chars / cap) * 1000) / 10
  return Math.max(0, Math.min(100 - injectSysPct.value, raw))
})

const injectPreview = computed(() => dash.value.inject?.preview || [])
async function copyInjectPreview() {
  const text = injectPreview.value
    .filter((s: any) => s && s.text)
    .map((s: any) => `=== ${s.label || s.name} [${s.placement}] (${s.chars}字) ===\n${s.text}`)
    .join('\n\n')
  if (!text) return
  try {
    await navigator.clipboard.writeText(text)
    message.success('已复制本轮注入全文')
  } catch {
    message.warning('剪贴板不可用，请手动选中复制')
  }
}
const pipelineMax = computed(() =>
  Math.max(1, ...pipeline.value.map((p: any) => Number(p.last_chars) || 0)),
)
function pipeWidth(p: any): string {
  const n = Number(p.last_chars) || 0
  if (!n) return '0%'
  const cap = Number(p.budget) > 0 ? Number(p.budget) : pipelineMax.value
  return `${Math.min(100, Math.max(3, Math.round((n / cap) * 100)))}%`
}
function switchPersona(value: string) {
  if (!value || value === currentProfile.value) return
  const label = PERSONAS.find(p => p.value === value)?.label || value
  dialog.warning({
    title: '切换表达基调',
    content: `将把表达基调切换为「${label}」并立即保存配置。细分开关不会被改写，切回「自定义」即可恢复按细分开关工作。`,
    positiveText: '切换',
    negativeText: '取消',
    onPositiveClick: async () => {
      switchingPersona.value = value
      try {
        const r = await apiPost('config/save', { persona: { preset: value } })
        if (!r || r.ok === false) throw new Error(r?.error || '保存失败')
        message.success(`已切换为「${label}」`)
        await load()
      } catch (e: any) {
        message.error(e?.message || String(e))
      } finally {
        switchingPersona.value = ''
      }
    },
  })
}
const cacheRecent = computed(() => (dash.value.cache?.recent || []).map((v: any) => !!v))
const cacheRecentRate = computed(() => {
  if (!cacheRecent.value.length) return Number(dash.value.cache?.hit_rate) || 0
  const hits = cacheRecent.value.filter(Boolean).length
  return Math.round((hits / cacheRecent.value.length) * 100)
})

const cards = computed(() => [
  {
    label: '润色去痕',
    value: onoff(status.value.enabled),
    status: status.value.enabled ? 'on' : 'off',
    icon: 'lucide:broom',
    sub: '本地规则清理；不影响风格注入 / 感知 / 主动聊天',
    delay: 0,
    goto: '/config?group=humanize',
  },
  {
    label: '主动聊天',
    value: onoff(status.value.proactive),
    status: status.value.proactive ? 'on' : 'off',
    icon: 'lucide:message-circle',
    delay: 60,
    goto: '/proactive',
  },
  {
    label: '生活状态',
    value: onoff(status.value.life_enabled),
    status: status.value.life_enabled ? 'on' : 'off',
    icon: 'lucide:sunrise',
    delay: 120,
    goto: '/config',
  },
  {
    label: '风格注入',
    value: onoff(status.value.style_enabled),
    status: status.value.style_enabled ? 'on' : 'off',
    icon: 'lucide:sparkles',
    delay: 180,
    goto: '/styles',
  },
  {
    label: '跟踪会话',
    value: String(status.value.tracked_sessions ?? 0),
    icon: 'lucide:users',
    delay: 240,
    goto: '/records',
  },
  {
    label: '可用风格',
    value: String((status.value.styles || []).length),
    icon: 'lucide:library',
    sub: (status.value.styles || []).length
      ? (status.value.styles || []).slice(0, 4).join('、')
      : '暂无档案',
    delay: 300,
    goto: '/styles',
  },
  {
    label: '检索缓存命中率',
    value: `${dash.value.cache?.hit_rate ?? 0}%`,
    icon: 'lucide:history',
    sub: `命中 ${dash.value.cache?.hits ?? 0} / 未命中 ${dash.value.cache?.misses ?? 0}`,
    delay: 360,
  },
  {
    label: '注入字符/轮',
    value: String(dash.value.inject?.avg_chars ?? 0),
    icon: 'lucide:file-text',
    sub: `累计 ${dash.value.inject?.total_chars ?? 0} 字符 · 共 ${dash.value.inject?.turns ?? 0} 轮`,
    delay: 420,
  },
])

const rhythm = computed(() => dash.value.rhythm || { mode: 'cold', score: 0 })
const cleanup = computed(() => dash.value.cleanup || [])
const rhythmLabel = computed(() => {
  const m = rhythm.value.mode
  return m === 'hot' ? '热聊 HOT' : m === 'warm' ? '常态 WARM' : '冷场 COLD'
})
const rhythmTagType = computed(() => {
  const m = rhythm.value.mode
  return m === 'hot' ? 'error' : m === 'warm' ? 'success' : 'default'
})
const rhythmScore = computed(() => String(Math.round(Number(rhythm.value.score) || 0)))
const events = computed(() => (dash.value.events || []).slice(0, 10))
const latestEmotion = computed(() => (dash.value.emotions || [])[0] || null)
const emotionLabel = computed(() => {
  const e = latestEmotion.value?.emotion
  if (e === 'happy' || e === 'appy') return '心情不错 😊'
  if (e === 'mild_sulky') return '略微低落 🙂'
  if (e === 'sulky') return '有点委屈 😞'
  return '平静'
})
const emotionScore = computed(() => {
  const ev = latestEmotion.value
  if (!ev) return '0%'
  if (typeof ev.mood === 'number') {
    const pct = Math.round(ev.mood * 100)
    return pct > 0 ? `+${pct}%` : `${pct}%`
  }
  return `${Math.round((ev.intensity || 0) * 100)}%`
})

const MODE_LABELS: Record<string, string> = {
  custom: '按细分开关',
  minimal: '极简',
  simple: '简化',
  standard: '标准',
  full: '完整',
  light: '轻柔',
  balanced: '均衡',
  expressive: '明显',
  reserved: '克制',
  clingy: '黏人',
  snappy: '快节奏',
  natural: '自然',
  unhurried: '慢热',
}
function modeLabel(v: unknown): string {
  const key = String(v || 'custom')
  return MODE_LABELS[key] || key
}
function onoff(v: unknown): string {
  return v ? '开' : '关'
}
function shortUmo(umo: unknown): string {
  return String(umo || '').slice(-8)
}
function fmtTime(ts: unknown): string {
  const d = new Date(Number(ts) * 1000)
  if (isNaN(d.getTime())) return '--:--'
  return d.toLocaleTimeString('zh-CN', { hour12: false })
}

async function load() {
  const [s, d, c] = await Promise.allSettled([
    apiGet('status'),
    apiGet('dashboard'),
    apiGet('corpus'),
  ])
  try {
    if (s.status === 'fulfilled') {
      const sval: any = s.value
      if (sval && sval.ok) {
        status.value = sval.status || {}
        if (sval.status && sval.status.error) loadError.value = String(sval.status.error)
      } else if (sval && sval.error) {
        loadError.value = String(sval.error)
      }
    } else {
      loadError.value = String((s.reason as any)?.message || s.reason || '状态读取失败')
    }
    if (d.status === 'fulfilled') {
      const dval: any = d.value
      if (dval && dval.ok) dash.value = dval
      else if (dval && dval.error) loadError.value = loadError.value || String(dval.error)
    }
    if (c.status === 'fulfilled' && c.value && (c.value as any).ok) {
      corpus.value = c.value
      corpusLoaded.value = true
    } else {
      corpusLoaded.value = false
    }
  } finally {
    loading.value = false
  }
}

async function refresh() {
  refreshing.value = true
  loadError.value = ''
  try {
    await load()
  } finally {
    refreshing.value = false
  }
}

onMounted(load)
</script>

<style scoped>
.hero {
  position: relative;
  padding: 26px 26px 22px;
  min-height: 268px;
  border-radius: var(--hz-radius-card);
  background: var(--hz-card);
  border: 1px solid var(--hz-gold-border);
  box-shadow: var(--hz-shadow-card);
  overflow: hidden;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
}
.hero-artwork {
  position: absolute;
  inset: 0;
  background-size: cover;
  background-position: right 6%;
  background-repeat: no-repeat;
  pointer-events: none;
  z-index: 0;
  transition: opacity 0.35s var(--hz-ease);
}
.hero-glow {
  position: absolute;
  top: -110px;
  right: -60px;
  width: 460px;
  height: 340px;
  border-radius: 50%;
  background: radial-gradient(
    closest-side,
    var(--hz-pink-soft),
    var(--hz-gold-soft) 58%,
    transparent 100%
  );
  animation: hz-breathe 8s ease-in-out infinite;
  pointer-events: none;
  z-index: 0;
}
.hero-gear {
  position: absolute;
  pointer-events: none;
  opacity: 0.14;
  z-index: 0;
}
.hero-gear-lg {
  right: 170px;
  top: -36px;
  width: 150px;
  height: 150px;
}
.hero-standee {
  position: absolute;
  right: 26px;
  bottom: -6px;
  height: 280px;
  width: auto;
  object-fit: contain;
  pointer-events: none;
  z-index: 1;
  filter: drop-shadow(0 8px 18px rgba(24, 42, 74, 0.18));
  transition: transform 0.35s var(--hz-ease), opacity 0.3s var(--hz-ease);
}
@media (max-width: 860px) {
  .hero-standee {
    opacity: 0.24;
    right: 6px;
    height: 220px;
  }
}
.hero.is-day-stage .hero-scrim {
  position: absolute;
  inset: 0;
  background: linear-gradient(
    90deg,
    rgba(247, 250, 255, 0.96) 0%,
    rgba(244, 248, 255, 0.88) 46%,
    rgba(244, 248, 255, 0.28) 68%,
    rgba(244, 248, 255, 0.04) 100%
  );
  pointer-events: none;
  z-index: 1;
}
.hero.is-night-stage .hero-scrim {
  position: absolute;
  inset: 0;
  background: linear-gradient(
    90deg,
    rgba(13, 18, 32, 0.96) 0%,
    rgba(13, 18, 32, 0.86) 46%,
    rgba(13, 18, 32, 0.26) 68%,
    rgba(13, 18, 32, 0.06) 100%
  );
  pointer-events: none;
  z-index: 1;
}
.hero-top {
  position: relative;
  z-index: 2;
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
  flex-wrap: wrap;
}
.hero-copy {
  max-width: 58%;
}
@media (max-width: 860px) {
  .hero-copy {
    max-width: 100%;
  }
  .hero-artwork {
    opacity: 0.34;
    background-position: right top;
  }
}
.hero-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-shrink: 0;
  margin-right: 220px;
  background: var(--hz-nav-bg);
  padding: 4px;
  border-radius: 999px;
  border: 1px solid var(--hz-hairline);
  -webkit-backdrop-filter: blur(10px);
  backdrop-filter: blur(10px);
}
.hero.has-custom-banner .hero-actions {
  margin-right: 0;
}
@media (max-width: 860px) {
  .hero-actions {
    margin-right: 0;
  }
}
.hero-badges {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
  margin-bottom: 10px;
}
.sk-stage-pill {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 4px 12px;
  border-radius: 999px;
  background: var(--hz-pink-soft);
  border: 1px solid var(--hz-hairline);
  color: var(--hz-pink);
  font-size: 12px;
  font-weight: 600;
}
.sk-pulse-dot {
  width: 7px;
  height: 7px;
  border-radius: 50%;
  background: var(--hz-pink);
  animation: hz-breathe 2.4s ease-in-out infinite;
}
.sk-gold-pill {
  display: inline-flex;
  align-items: center;
  padding: 4px 10px;
  border-radius: 999px;
  background: var(--hz-gold-soft);
  border: 1px solid var(--hz-gold-border);
  color: var(--hz-gold);
  font-size: 11.5px;
  font-weight: 500;
}
.hero-title,
.hero-sub,
.hero-chips {
  position: relative;
  z-index: 2;
}
.hero-title {
  font-family: var(--hz-font-head);
  font-size: 34px;
  font-weight: 600;
  letter-spacing: 0.01em;
  line-height: 1.2;
  margin: 0;
  color: var(--hz-text);
}
.hero-sub {
  font-size: 13.5px;
  color: var(--hz-text-2);
  margin: 10px 0 0;
  max-width: 540px;
  line-height: 1.7;
}
.hero-chips {
  display: flex;
  flex-wrap: wrap;
  gap: 8px;
  margin-top: 18px;
  max-width: 68%;
}
@media (max-width: 860px) {
  .hero-chips {
    max-width: 100%;
  }
}
.chip {
  display: inline-flex;
  align-items: center;
  gap: 7px;
  padding: 6px 14px;
  border-radius: var(--hz-radius-pill);
  background: var(--hz-card-2);
  border: 1px solid var(--hz-hairline);
  font-size: 12.5px;
  color: var(--hz-text-2);
  transition: border-color 0.25s var(--hz-ease), color 0.25s var(--hz-ease);
}
.chip:hover {
  border-color: var(--hz-gold-border);
  color: var(--hz-text);
}
.chip-warn {
  border-color: var(--hz-rose);
  color: var(--hz-rose);
  background: var(--hz-rose-soft);
}
.chip-link {
  text-decoration: none;
}
.onboarding :deep(.n-card__content) {
  padding-top: 12px;
}
.onb-head {
  display: flex;
  align-items: baseline;
  justify-content: space-between;
  gap: 12px;
  font-family: var(--hz-font-head);
  font-size: 19px;
  font-weight: 600;
  color: var(--hz-text);
}
.onb-progress {
  font-family: var(--hz-font-body, inherit);
  font-size: 12px;
  font-weight: 500;
  color: var(--hz-text-3);
  border: 1px solid var(--hz-hairline);
  border-radius: 999px;
  padding: 3px 10px;
  white-space: nowrap;
}
.onb-progress.done {
  color: var(--hz-olive);
  border-color: var(--hz-olive);
  background: var(--hz-pink-soft);
}
.onb-steps {
  list-style: none;
  margin: 14px 0 16px;
  padding: 0;
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.onb-step {
  display: flex;
  align-items: flex-start;
  gap: 10px;
}
.onb-check {
  flex: 0 0 auto;
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 20px;
  height: 20px;
  margin-top: 1px;
  border-radius: 50%;
  border: 1px solid var(--hz-hairline);
  font-size: 11px;
  color: var(--hz-text-3);
  background: var(--hz-card-2);
}
.onb-step.done .onb-check {
  color: #fff;
  border-color: transparent;
  background: var(--hz-olive);
}
.onb-copy {
  flex: 1 1 auto;
  min-width: 0;
  display: flex;
  flex-direction: column;
  gap: 2px;
}
.onb-title {
  font-size: 13.5px;
  font-weight: 600;
  color: var(--hz-text);
}
.onb-step.done .onb-title {
  color: var(--hz-text-2);
}
.onb-detail {
  font-size: 12.5px;
  line-height: 1.55;
  color: var(--hz-text-3);
}
.onb-link {
  flex: 0 0 auto;
  text-decoration: none;
}
.onb-badge {
  flex: 0 0 auto;
  font-size: 11.5px;
  color: var(--hz-olive);
  white-space: nowrap;
}
.onb-actions {
  display: flex;
  align-items: center;
  gap: 10px;
  flex-wrap: wrap;
}
.persona-hint {
  margin: 0 0 12px;
}
.persona-actions {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.persona-current {
  margin-left: 4px;
  font-size: 12.5px;
  color: var(--hz-text-2);
}

/* 非对称 7:5 观测 Bento 区 */
.obs-bento-grid {
  display: grid;
  grid-template-columns: minmax(0, 7fr) minmax(0, 5fr);
  gap: 16px;
  align-items: stretch;
}
.obs-bento-main {
  display: flex;
  flex-direction: column;
}
.obs-bento-main :deep(.n-card__content) {
  display: flex;
  flex-direction: column;
  flex: 1 1 auto;
}
.obs-bento-side {
  display: flex;
  flex-direction: column;
  gap: 16px;
  min-width: 0;
}
.obs-compact-card {
  flex: 1 1 auto;
}
.obs-badge {
  display: inline-flex;
  align-items: center;
  padding: 2px 9px;
  border-radius: 999px;
  font-size: 11.5px;
  font-variant-numeric: tabular-nums;
  color: var(--hz-text-2);
  background: var(--hz-card-2);
  border: 1px solid var(--hz-hairline);
  white-space: nowrap;
}
.obs-badge.is-good {
  color: var(--hz-olive);
  border-color: color-mix(in srgb, var(--hz-olive) 40%, transparent);
  background: color-mix(in srgb, var(--hz-olive) 10%, transparent);
}
@media (max-width: 960px) {
  .obs-bento-grid {
    grid-template-columns: minmax(0, 1fr);
  }
}

/* 极简双段总预算进度条 */
.budget-meter {
  margin-bottom: 16px;
  padding: 10px 14px;
  border-radius: 12px;
  background: var(--hz-card-2);
  border: 1px solid var(--hz-hairline);
}
.budget-track {
  display: flex;
  height: 8px;
  border-radius: 999px;
  overflow: hidden;
  background: var(--hz-hairline);
}
.budget-seg {
  display: block;
  height: 100%;
  transition: width 0.35s var(--hz-ease);
}
.budget-seg.is-sys {
  background: var(--hz-pink-solid);
}
.budget-seg.is-tail {
  background: var(--hz-gold);
}
.budget-legend {
  margin-top: 8px;
  display: flex;
  align-items: center;
  gap: 14px;
  flex-wrap: wrap;
  font-size: 11.5px;
  color: var(--hz-text-3);
}
.budget-legend i {
  display: inline-block;
  width: 8px;
  height: 8px;
  border-radius: 999px;
  margin-right: 5px;
  vertical-align: -1px;
}
.dot-sys {
  background: var(--hz-pink-solid);
}
.dot-tail {
  background: var(--hz-gold);
}
.dot-free {
  background: var(--hz-hairline-strong);
}
.bm-ratio {
  margin-left: auto;
  font-family: var(--hz-mono);
  color: var(--hz-text-2);
}

/* 注入管线构成 */
.pipe-list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.pipe-row {
  display: flex;
  align-items: center;
  gap: 10px;
}
.pipe-label {
  flex: 0 0 76px;
  font-size: 12.5px;
  color: var(--hz-text-2);
}
.pipe-place {
  flex: 0 0 36px;
  text-align: center;
  font-size: 10.5px;
  font-family: var(--hz-mono);
  padding: 1px 4px;
  border-radius: 4px;
  border: 1px solid var(--hz-hairline);
  color: var(--hz-text-3);
}
.pipe-place.is-sys {
  color: var(--hz-pink);
  border-color: var(--hz-hairline-strong);
  background: var(--hz-pink-soft);
}
.pipe-place.is-tail {
  color: var(--hz-gold);
  border-color: var(--hz-gold-border);
  background: var(--hz-gold-soft);
}
.pipe-track {
  flex: 1 1 auto;
  height: 8px;
  border-radius: 999px;
  background: var(--hz-card-2);
  border: 1px solid var(--hz-hairline);
  overflow: hidden;
}
.pipe-fill {
  display: block;
  height: 100%;
  border-radius: inherit;
  background: var(--hz-pink-solid);
  transition: width 0.4s var(--hz-ease);
}
.pipe-fill.is-sys {
  background: var(--hz-pink-solid);
}
.pipe-fill.is-tail {
  background: var(--hz-gold);
}
.pipe-fill.is-trimmed {
  background: var(--hz-rose);
}
.pipe-num {
  flex: 0 0 118px;
  text-align: right;
  font-size: 12px;
  color: var(--hz-text-3);
  font-variant-numeric: tabular-nums;
  white-space: nowrap;
}
.pipe-foot-hint {
  margin-top: auto !important;
  padding-top: 12px;
}
.preview-modal {
  max-width: 780px;
  width: 92vw;
}
.preview-meta {
  margin: 0 0 12px;
}
.preview-list {
  display: flex;
  flex-direction: column;
  gap: 12px;
  max-height: 65vh;
  overflow-y: auto;
  padding-right: 4px;
}
.preview-item {
  border: 1px solid var(--hz-hairline);
  border-radius: 10px;
  padding: 10px 12px;
  background: var(--hz-card-2);
}
.preview-item-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 8px;
  margin-bottom: 8px;
}
.preview-pre {
  margin: 0;
  white-space: pre-wrap;
  word-break: break-word;
  font-size: 12px;
  line-height: 1.6;
  color: var(--hz-text-2);
  font-family: var(--hz-mono);
}
.preview-empty-seg {
  margin: 0;
  font-size: 12px;
}
.chip .iconify {
  color: var(--hz-pink);
}
.dim {
  font-size: 13px;
  color: var(--hz-text-2);
}
.trend-hint {
  margin: 0;
  font-size: 12px;
}
.viz-row {
  display: flex;
  align-items: center;
  gap: 12px;
}
.viz-score {
  font-size: 26px;
  font-weight: 700;
  color: var(--hz-text);
  font-variant-numeric: tabular-nums;
}
.viz-hint {
  margin: 12px 0 0;
  font-size: 13px;
  line-height: 1.7;
  color: var(--hz-text-3);
}
.event-row {
  display: flex;
  align-items: baseline;
  gap: 10px;
  padding: 7px 0;
  border-bottom: 1px solid var(--hz-hairline);
  font-size: 13px;
}
.event-row:last-child {
  border-bottom: none;
}
.event-time {
  color: var(--hz-text-3);
  font-family: var(--hz-mono);
  font-size: 12px;
}
.event-msg {
  color: var(--hz-text-2);
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
</style>
