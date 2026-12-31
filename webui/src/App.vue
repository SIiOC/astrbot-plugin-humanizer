<template>
  <n-config-provider
    :theme="themeMode === 'night' ? darkTheme : null"
    :theme-overrides="activeOverrides"
    :locale="zhCN"
    :date-locale="dateZhCN"
  >
    <n-message-provider>
      <n-dialog-provider>
        <!-- 满浓度剧场幕布顶边（仅满浓度显示） -->
        <div class="sk-curtain-bar sk-rich-only" aria-hidden="true"></div>

        <!-- 漂浮星尘与蓝蔷薇花瓣（仅满浓度显示，不阻挡点击） -->
        <div class="sk-ambient sk-rich-only" aria-hidden="true">
          <svg class="sk-particle p1" viewBox="0 0 24 24" fill="currentColor">
            <path d="M12 2L14.2 9.2L21.5 11.5L14.2 13.8L12 21L9.8 13.8L2.5 11.5L9.8 9.2L12 2Z" />
          </svg>
          <svg class="sk-particle p2" viewBox="0 0 24 24" fill="currentColor">
            <path d="M12 2L14.2 9.2L21.5 11.5L14.2 13.8L12 21L9.8 13.8L2.5 11.5L9.8 9.2L12 2Z" />
          </svg>
          <svg class="sk-particle p3" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6">
            <path d="M12 4C9.5 4 7 6.5 7 9.5C7 13.5 12 19 12 19C12 19 17 13.5 17 9.5C17 6.5 14.5 4 12 4Z" />
          </svg>
        </div>

        <!-- 本地自定义祥子全页壁纸（localStorage） -->
        <div
          v-if="customVisual.src && (customVisual.mode === 'wallpaper' || customVisual.mode === 'both')"
          class="sk-wallpaper"
          aria-hidden="true"
          :style="{
            backgroundImage: `url(${JSON.stringify(customVisual.src)})`,
            opacity: String(Math.min(0.45, customVisual.opacity * 0.5)),
          }"
        ></div>

        <!-- 本地自定义祥子右下角看板图（localStorage） -->
        <img
          v-if="customVisual.src && (customVisual.mode === 'corner' || customVisual.mode === 'both')"
          :src="customVisual.src"
          alt=""
          class="sk-corner-standee"
          aria-hidden="true"
          :style="{
            width: `${customVisual.size}px`,
            opacity: String(customVisual.opacity),
          }"
        />

        <div class="hz-shell">
          <!-- 响应式导航壳：桌面宽屏为左侧玻璃侧边栏，中窄屏自动折叠为吸顶导航条 -->
          <header class="hz-nav">
            <div class="hz-nav-inner">
              <router-link to="/" class="brand">
                <span class="brand-tile" title="丰川祥子 · 代表色 #7799CC">
                  <img :src="customVisual.avatar || sakikoChibi" alt="丰川祥子" class="brand-avatar" />
                </span>
                <span class="brand-meta">
                  <span class="brand-text sk-serif">好想成为人类啊</span>
                  <span class="brand-sub">
                    {{ themeMode === 'night' ? 'Key. Oblivionis · Ave Mujica' : '丰川祥子 · #7799CC' }}
                  </span>
                </span>
              </router-link>

              <nav class="hz-menu">
                <div v-for="group in navGroups" :key="group.name" class="nav-group">
                  <span class="nav-group-label">{{ group.name }}</span>
                  <router-link
                    v-for="item in group.items"
                    :key="item.path"
                    :to="item.path"
                    class="nav-item"
                    :class="{ active: item.path === route.path }"
                  >
                    <Icon :icon="item.icon || 'lucide:dot'" class="nav-icon" />
                    <span>{{ item.title }}</span>
                  </router-link>
                </div>
              </nav>

              <!-- 桌面侧边栏专属：小祥便签语录（带官图 3 客服 S 凝视头像） -->
              <div class="sidebar-quote sk-filigree sk-rich-only">
                <div class="sq-head">
                  <span class="sq-who">
                    <img :src="customVisual.avatar || sakikoChibi" alt="" class="sq-mini-avatar" />
                    <span class="sq-label">
                      {{ themeMode === 'night' ? 'Oblivionis' : '客服 S' }}
                    </span>
                  </span>
                  <button type="button" class="sq-next" @click="nextQuote">换一句</button>
                </div>
                <p class="sq-text sk-serif">{{ currentQuote }}</p>
              </div>

              <!-- 底部/右侧快捷控制组 -->
              <div class="nav-actions">
                <button
                  class="theme-toggle"
                  type="button"
                  :title="themeMode === 'night' ? '切换到白昼琴房（晴瓷冰蓝）' : '切换到月夜剧场（Oblivionis）'"
                  @click="toggleTheme"
                >
                  {{ themeMode === 'night' ? '☀️ 白昼' : '🌙 夜场' }}
                </button>
                <button
                  class="decor-toggle"
                  type="button"
                  title="丰川祥子剧场装饰、自定义看板图与迷你琴键"
                  @click="showDecorModal = true"
                >
                  🎹 剧场
                </button>
                <button
                  class="cmd-toggle"
                  type="button"
                  title="快速跳转（Ctrl + K）"
                  @click="showQuickJump = true"
                >
                  <kbd>Ctrl K</kbd>
                </button>
              </div>
            </div>
          </header>

          <main class="hz-main">
            <div v-if="route.name !== 'overview'" class="page-head">
              <div class="page-head-row">
                <div>
                  <h1 class="page-title">{{ currentTitle }}</h1>
                  <p v-if="currentSubtitle" class="page-sub">{{ currentSubtitle }}</p>
                </div>
                <!-- 丝带蝴蝶结矢量小徽饰 -->
                <svg class="page-bow sk-rich-only" viewBox="0 0 42 22" fill="none" aria-hidden="true">
                  <path
                    d="M21 11C16 5 9 4 5.5 8C3.5 10.2 5 14.5 9.5 14.5C14 14.5 17.5 12.8 21 11ZM21 11C26 5 33 4 36.5 8C38.5 10.2 37 14.5 32.5 14.5C28 14.5 24.5 12.8 21 11Z"
                    stroke="var(--hz-pink)"
                    stroke-width="1.5"
                    fill="var(--hz-pink-soft)"
                  />
                  <path d="M19 12L14 20M23 12L28 20" stroke="var(--hz-gold)" stroke-width="1.5" stroke-linecap="round" />
                  <circle cx="21" cy="11" r="2.4" fill="var(--hz-gold)" />
                </svg>
              </div>
            </div>
            <div v-if="routeLoading" class="route-loading">
              <span>乐章载入中…</span>
            </div>
            <router-view v-slot="{ Component }">
              <transition name="page" mode="out-in">
                <component :is="Component" />
              </transition>
            </router-view>
            <footer class="hz-footer">
              <span>好想成为人类啊 · AstrBot Humanizer 控制台</span>
              <span class="footer-sep">·</span>
              <span class="sk-serif">
                {{ themeMode === 'night' ? 'Ave Mujica · Key. Oblivionis' : 'Togawa Sakiko · 丰川祥子 #7799CC' }}
              </span>
            </footer>
          </main>
        </div>

        <!-- 剧场装饰 / 自定义看板图 / 迷你钢琴弹窗 -->
        <SakikoDecorModal v-model:show="showDecorModal" />

        <!-- Ctrl+K 快捷跳转弹窗 -->
        <n-modal v-model:show="showQuickJump" preset="card" title="快捷跳转 · 乐章指令" class="quick-jump-modal">
          <n-input
            v-model:value="jumpQuery"
            placeholder="输入页面名称或动作（如：配置、风格、夜间、钢琴…）"
            clearable
            autofocus
          />
          <div class="jump-list">
            <button
              v-for="act in filteredJumpActions"
              :key="act.key"
              type="button"
              class="jump-item"
              @click="runJumpAction(act)"
            >
              <span class="jump-title">{{ act.title }}</span>
              <span class="jump-sub">{{ act.sub }}</span>
            </button>
            <p v-if="!filteredJumpActions.length" class="jump-empty">没有匹配的页面或指令</p>
          </div>
        </n-modal>
      </n-dialog-provider>
    </n-message-provider>
  </n-config-provider>
</template>

<script setup lang="ts">
import { computed, onBeforeUnmount, onMounted, ref } from 'vue'
import { useRoute, useRouter } from 'vue-router'
import type { GlobalThemeOverrides } from 'naive-ui'
import {
  NConfigProvider,
  NDialogProvider,
  NInput,
  NMessageProvider,
  NModal,
  darkTheme,
  dateZhCN,
  zhCN,
} from 'naive-ui'
import { Icon } from '@iconify/vue'
import { routes } from '@/router'
import { useBridge } from '@/composables/useBridge'
import {
  applySakikoDocumentAttrs,
  useSakikoTheme,
} from '@/composables/useSakikoTheme'
import SakikoDecorModal from '@/components/SakikoDecorModal.vue'
import sakikoChibi from '@/assets/sakiko-chibi.webp'

const route = useRoute()
const router = useRouter()
const { init } = useBridge()
const {
  themeMode,
  sakikoDensity,
  customVisual,
  currentQuote,
  toggleTheme,
  toggleDensity,
  nextQuote,
  playMoonlightArpeggio,
} = useSakikoTheme()

const showDecorModal = ref(false)
const showQuickJump = ref(false)
const jumpQuery = ref('')

// v4.8.0 审计修正：懒加载 chunk 拉取期间的轻量提示。
const routeLoading = ref(false)
let routeLoadingTimer: ReturnType<typeof setTimeout> | null = null
router.beforeEach(() => {
  if (routeLoadingTimer) clearTimeout(routeLoadingTimer)
  routeLoadingTimer = setTimeout(() => {
    routeLoading.value = true
  }, 120)
})
router.afterEach(() => {
  if (routeLoadingTimer) {
    clearTimeout(routeLoadingTimer)
    routeLoadingTimer = null
  }
  routeLoading.value = false
})

const navItems = routes
  .filter(r => r.meta?.title)
  .map(r => ({
    path: r.path,
    title: r.meta!.title as string,
    icon: (r.meta?.icon as string) || 'lucide:dot',
    group: (r.meta?.group as string) || '其他',
    subtitle: (r.meta?.subtitle as string) || '',
  }))

// v4.8.0 / v4.3.13：导航按功能分组（中性短词），路由与后端 API 完全不变。
const NAV_GROUPS = ['核心', '规则', '主动', '系统']
const navGroups = NAV_GROUPS.map(name => ({
  name,
  items: navItems.filter(item => item.group === name),
})).filter(group => group.items.length > 0)

const currentTitle = computed(() => (route.meta?.title as string) || '')
const currentSubtitle = computed(() => (route.meta?.subtitle as string) || '')

const jumpActions = computed(() => [
  ...navItems.map(it => ({
    key: `route:${it.path}`,
    title: it.title,
    sub: it.subtitle || `前往「${it.group}」分组`,
    run: () => router.push(it.path),
  })),
  {
    key: 'action:theme',
    title: themeMode.value === 'night' ? '切换为「白昼琴房（日间）」' : '切换为「月夜剧场（Oblivionis）」',
    sub: '晴瓷冰蓝 ⇄ 深蓝天鹅绒镀金剧场',
    run: () => toggleTheme(),
  },
  {
    key: 'action:density',
    title: sakikoDensity.value === 'rich' ? '切换为「雅致安静模式」' : '切换为「满浓度祥子版」',
    sub: '一键收起或展开剧场幕布、星尘与便签语录',
    run: () => toggleDensity(),
  },
  {
    key: 'action:decor',
    title: '打开祥子剧场装饰与自定义看板图',
    sub: '上传本地立绘/壁纸，或弹奏琴房迷你键盘',
    run: () => {
      showDecorModal.value = true
    },
  },
  {
    key: 'action:arpeggio',
    title: '演奏一段月光琶音 ♪',
    sub: '本地 Web Audio 钢琴音效彩蛋',
    run: () => playMoonlightArpeggio(),
  },
])

const filteredJumpActions = computed(() => {
  const q = jumpQuery.value.trim().toLowerCase()
  if (!q) return jumpActions.value
  return jumpActions.value.filter(
    a => a.title.toLowerCase().includes(q) || a.sub.toLowerCase().includes(q),
  )
})

function runJumpAction(act: { run: () => void }) {
  showQuickJump.value = false
  jumpQuery.value = ''
  act.run()
}

function onGlobalKeydown(ev: KeyboardEvent) {
  if ((ev.ctrlKey || ev.metaKey) && ev.key.toLowerCase() === 'k') {
    ev.preventDefault()
    showQuickJump.value = !showQuickJump.value
    if (showQuickJump.value) jumpQuery.value = ''
  }
}

// v4.3.14 丰川祥子主题（日间·白昼琴房）：晴瓷冰蓝 × 象牙白卡片 × 香槟金雕花。
// placeholderColor '#5b6f8c' 对 '#fffdf7' 对比度 4.97:1（WCAG AA ≥ 4.5）。
const sakikoDayOverrides: GlobalThemeOverrides = {
  common: {
    primaryColor: '#2f66a3',
    primaryColorHover: '#3e77b8',
    primaryColorPressed: '#245185',
    primaryColorSuppl: '#4882c2',
    infoColor: '#4882c2',
    infoColorHover: '#5b94d1',
    infoColorPressed: '#3469a3',
    successColor: '#3b7d6e',
    successColorHover: '#499483',
    successColorPressed: '#2e6558',
    warningColor: '#b5862e',
    warningColorHover: '#c9983b',
    warningColorPressed: '#946c20',
    errorColor: '#b84c68',
    errorColorHover: '#cc5d7a',
    errorColorPressed: '#973a53',
    bodyColor: 'transparent',
    cardColor: '#ffffff',
    modalColor: '#ffffff',
    popoverColor: '#ffffff',
    textColorBase: '#1b2a42',
    textColor1: '#1b2a42',
    textColor2: '#435773',
    textColor3: '#4f627d',
    placeholderColor: '#5b6f8c',
    dividerColor: 'rgba(66, 114, 174, 0.16)',
    borderColor: 'rgba(66, 114, 174, 0.24)',
    borderRadius: '10px',
    borderRadiusSmall: '8px',
    fontWeightStrong: '600',
    boxShadow1: '0 4px 14px rgba(34, 68, 118, 0.08)',
    boxShadow2: '0 8px 24px rgba(34, 68, 118, 0.12)',
    boxShadow3: '0 18px 42px rgba(34, 68, 118, 0.16)',
  },
  Card: {
    borderRadius: '16px',
    color: 'rgba(255, 255, 255, 0.90)',
    colorEmbedded: '#eaf2fb',
    titleFontWeightMedium: '600',
    titleFontSizeMedium: '16.5px',
    borderColor: 'rgba(66, 114, 174, 0.17)',
  },
  Button: {
    borderRadius: '9999px',
    borderRadiusSmall: '9999px',
    borderRadiusLarge: '9999px',
    fontWeight: '500',
  },
  Input: {
    borderRadius: '10px',
    color: '#ffffff',
    colorDisabled: '#eaf2fb',
    border: '1px solid rgba(66, 114, 174, 0.24)',
    borderHover: '1px solid rgba(72, 130, 194, 0.45)',
    borderFocus: '1px solid #4882c2',
    borderActive: '1px solid #4882c2',
    borderSelected: '1px solid #4882c2',
    boxShadowFocus: '0 0 0 3px rgba(72, 130, 194, 0.16)',
    placeholderColor: '#5b6f8c',
  },
  Select: {
    peers: {
      InternalSelection: {
        borderRadius: '10px',
        color: '#ffffff',
        border: '1px solid rgba(66, 114, 174, 0.24)',
        borderHover: '1px solid rgba(72, 130, 194, 0.45)',
        borderActive: '1px solid #4882c2',
        borderFocus: '1px solid #4882c2',
      },
      InternalSelectMenu: {
        color: '#ffffff',
        optionTextColor: '#1b2a42',
        optionTextColorActive: '#2f66a3',
        optionColorPending: '#eaf2fb',
        optionColorActive: 'rgba(72, 130, 194, 0.12)',
      },
    },
  },
  DataTable: {
    thColor: '#eaf2fb',
    thTextColor: '#4f627d',
    thFontWeight: '600',
    tdColor: '#ffffff',
    tdColorHover: 'rgba(72, 130, 194, 0.06)',
    borderColor: 'rgba(66, 114, 174, 0.14)',
  },
  Tag: { borderRadius: '9999px' },
  Tabs: {
    barColor: '#4882c2',
    tabTextColorLine: '#4f627d',
    tabTextColorActiveLine: '#1b2a42',
    tabTextColorHoverLine: '#2f66a3',
    tabFontMedium: '14.5px',
    tabFontWeightActive: '600',
  },
  Form: {
    labelTextColor: '#1b2a42',
    labelFontWeight: '500',
  },
  Switch: {
    railColorActive: '#4882c2',
  },
  Radio: {
    dotColorActive: '#4882c2',
    boxShadowActive: 'inset 0 0 0 1px #4882c2',
    boxShadowFocus: 'inset 0 0 0 1px #4882c2, 0 0 0 2px rgba(72, 130, 194, 0.2)',
  },
  Slider: {
    fillColor: '#4882c2',
    fillColorHover: '#3a73b3',
  },
  Popover: { borderRadius: '14px' },
  Modal: { borderRadius: '16px', color: '#ffffff' },
  Drawer: { color: '#ffffff' },
  Tooltip: { borderRadius: '8px' },
}

// v4.3.14 月夜剧场（Oblivionis）—— 完整补齐 Select/Tabs/Switch/Form/Modal/Radio/Drawer 夜间覆盖
const sakikoNightOverrides: GlobalThemeOverrides = {
  ...sakikoDayOverrides,
  common: {
    ...sakikoDayOverrides.common,
    primaryColor: '#82bef7',
    primaryColorHover: '#9dcefa',
    primaryColorPressed: '#63a6e8',
    primaryColorSuppl: '#4f8ed1',
    infoColor: '#82bef7',
    infoColorHover: '#9dcefa',
    infoColorPressed: '#63a6e8',
    successColor: '#6bc4ad',
    successColorHover: '#82d3be',
    successColorPressed: '#53ae97',
    warningColor: '#e2bc6d',
    warningColorHover: '#ecd08c',
    warningColorPressed: '#cca350',
    errorColor: '#de7d9f',
    errorColorHover: '#e895b2',
    errorColorPressed: '#c96286',
    bodyColor: 'transparent',
    cardColor: '#151d32',
    modalColor: '#151d32',
    popoverColor: '#1c2744',
    textColorBase: '#eaf2ff',
    textColor1: '#eaf2ff',
    textColor2: '#b8cae6',
    textColor3: '#8fa6c9',
    placeholderColor: '#7a92b8',
    dividerColor: 'rgba(138, 194, 248, 0.16)',
    borderColor: 'rgba(138, 194, 248, 0.24)',
    boxShadow1: '0 4px 16px rgba(0, 0, 0, 0.36)',
    boxShadow2: '0 10px 28px rgba(0, 0, 0, 0.48)',
    boxShadow3: '0 18px 46px rgba(0, 0, 0, 0.62)',
  },
  Card: {
    ...sakikoDayOverrides.Card,
    color: 'rgba(21, 29, 50, 0.88)',
    colorEmbedded: '#1e2a48',
    borderColor: 'rgba(138, 194, 248, 0.16)',
  },
  Input: {
    ...sakikoDayOverrides.Input,
    color: '#1b2642',
    colorDisabled: '#131b30',
    textColor: '#eaf2ff',
    border: '1px solid rgba(138, 194, 248, 0.22)',
    borderHover: '1px solid rgba(226, 188, 109, 0.45)',
    borderFocus: '1px solid #82bef7',
    borderActive: '1px solid #82bef7',
    borderSelected: '1px solid #82bef7',
    boxShadowFocus: '0 0 0 3px rgba(130, 190, 247, 0.20)',
    placeholderColor: '#7a92b8',
  },
  Select: {
    peers: {
      InternalSelection: {
        borderRadius: '10px',
        color: '#1b2642',
        textColor: '#eaf2ff',
        placeholderColor: '#7a92b8',
        border: '1px solid rgba(138, 194, 248, 0.22)',
        borderHover: '1px solid rgba(226, 188, 109, 0.45)',
        borderActive: '1px solid #82bef7',
        borderFocus: '1px solid #82bef7',
      },
      InternalSelectMenu: {
        color: '#18223c',
        optionTextColor: '#eaf2ff',
        optionTextColorActive: '#e2bc6d',
        optionColorPending: '#243357',
        optionColorActive: 'rgba(130, 190, 247, 0.16)',
      },
    },
  },
  DataTable: {
    ...sakikoDayOverrides.DataTable,
    thColor: '#1b2642',
    thTextColor: '#b8cae6',
    tdColor: '#151d32',
    tdColorHover: 'rgba(130, 190, 247, 0.10)',
    borderColor: 'rgba(138, 194, 248, 0.14)',
  },
  Tabs: {
    ...sakikoDayOverrides.Tabs,
    barColor: '#e2bc6d',
    tabTextColorLine: '#8fa6c9',
    tabTextColorActiveLine: '#eaf2ff',
    tabTextColorHoverLine: '#e2bc6d',
  },
  Form: {
    ...sakikoDayOverrides.Form,
    labelTextColor: '#eaf2ff',
  },
  Switch: {
    railColor: 'rgba(138, 194, 248, 0.24)',
    railColorActive: '#4f8ed1',
  },
  Radio: {
    dotColorActive: '#82bef7',
    boxShadowActive: 'inset 0 0 0 1px #82bef7',
    boxShadowFocus: 'inset 0 0 0 1px #82bef7, 0 0 0 2px rgba(130, 190, 247, 0.22)',
    textColor: '#eaf2ff',
  },
  Slider: {
    fillColor: '#82bef7',
    fillColorHover: '#e2bc6d',
  },
  Modal: {
    borderRadius: '16px',
    color: '#151d32',
    textColor: '#eaf2ff',
  },
  Drawer: {
    color: '#151d32',
    textColor: '#eaf2ff',
  },
}

const activeOverrides = computed(() =>
  themeMode.value === 'night' ? sakikoNightOverrides : sakikoDayOverrides,
)

onMounted(async () => {
  applySakikoDocumentAttrs()
  window.addEventListener('keydown', onGlobalKeydown)
  await init()
})

onBeforeUnmount(() => {
  window.removeEventListener('keydown', onGlobalKeydown)
})
</script>

<style scoped>
/* ===== 满浓度顶饰幕布 + 漂浮星尘 + 自定义看板/壁纸层 ===== */
.sk-curtain-bar {
  position: fixed;
  top: 0;
  left: 0;
  right: 0;
  height: 3px;
  background: var(--hz-curtain);
  z-index: 200;
  pointer-events: none;
}

.sk-ambient {
  position: fixed;
  inset: 0;
  pointer-events: none;
  overflow: hidden;
  z-index: 0;
}
.sk-particle {
  position: absolute;
  width: 15px;
  height: 15px;
  animation: sk-float 13s ease-in-out infinite;
}
.sk-particle.p1 {
  left: 16%;
  top: 6%;
  color: var(--hz-pink);
  animation-delay: 0s;
}
.sk-particle.p2 {
  left: 56%;
  top: 4%;
  width: 12px;
  height: 12px;
  color: var(--hz-gold);
  animation-delay: 4.2s;
}
.sk-particle.p3 {
  left: 84%;
  top: 10%;
  color: var(--hz-pink);
  animation-delay: 8.1s;
}

.sk-wallpaper {
  position: fixed;
  inset: 0;
  background-size: cover;
  background-position: center;
  pointer-events: none;
  z-index: 0;
}

.sk-corner-standee {
  position: fixed;
  right: 18px;
  bottom: 12px;
  max-height: 46vh;
  object-fit: contain;
  pointer-events: none;
  z-index: 2;
  filter: drop-shadow(0 10px 22px rgba(20, 40, 78, 0.18));
}
@media (max-width: 720px) {
  .sk-corner-standee {
    display: none;
  }
}

/* ===== 外壳布局：宽屏左侧玻璃侧边栏，中窄屏自动切为吸顶横条 ===== */
.hz-shell {
  position: relative;
  z-index: 5;
  display: flex;
  min-height: 100vh;
  min-width: 0;
}

.hz-nav {
  position: sticky;
  top: 0;
  z-index: 100;
  width: var(--hz-sidebar-w);
  height: 100vh;
  flex: 0 0 var(--hz-sidebar-w);
  background: var(--hz-nav-bg);
  -webkit-backdrop-filter: blur(20px) saturate(145%);
  backdrop-filter: blur(20px) saturate(145%);
  border-right: 1px solid var(--hz-hairline);
  box-sizing: border-box;
}

.hz-nav-inner {
  height: 100%;
  padding: 20px 14px 16px;
  display: flex;
  flex-direction: column;
  gap: 14px;
  min-width: 0;
  box-sizing: border-box;
  overflow-y: auto;
}

.brand {
  display: flex;
  align-items: center;
  gap: 10px;
  text-decoration: none;
  padding: 4px 6px;
  flex: 0 0 auto;
}
.brand-tile {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  width: 42px;
  height: 42px;
  border-radius: 50%;
  padding: 2px;
  background: linear-gradient(135deg, #7799cc, var(--hz-gold));
  box-shadow: 0 4px 12px rgba(119, 153, 204, 0.28);
  flex-shrink: 0;
  overflow: hidden;
}
.brand-avatar {
  width: 100%;
  height: 100%;
  border-radius: 50%;
  object-fit: cover;
  display: block;
}
.brand-meta {
  display: flex;
  flex-direction: column;
  min-width: 0;
}
.brand-text {
  font-size: 14.5px;
  font-weight: 600;
  color: var(--hz-text);
  white-space: nowrap;
  letter-spacing: 0.02em;
}
.brand-sub {
  font-size: 11px;
  color: var(--hz-gold);
  white-space: nowrap;
  overflow: hidden;
  text-overflow: ellipsis;
}

.hz-menu {
  display: flex;
  flex-direction: column;
  gap: 10px;
  min-width: 0;
  flex: 1 1 auto;
  overflow-y: auto;
  scrollbar-width: none;
}
.hz-menu::-webkit-scrollbar {
  display: none;
}

.nav-group {
  display: flex;
  flex-direction: column;
  gap: 3px;
}
.nav-group-label {
  padding: 2px 10px;
  font-size: 11px;
  font-weight: 600;
  letter-spacing: 0.06em;
  color: var(--hz-text-3);
  user-select: none;
}

.nav-item {
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 8px 12px;
  border-radius: 11px;
  font-size: 13.5px;
  color: var(--hz-text-2);
  text-decoration: none;
  white-space: nowrap;
  border: 1px solid transparent;
  transition: color 0.2s var(--hz-ease), background 0.2s var(--hz-ease),
    border-color 0.2s var(--hz-ease);
}
.nav-item:hover {
  color: var(--hz-text);
  background: var(--hz-pink-soft);
}
.nav-item.active {
  color: var(--hz-text);
  font-weight: 600;
  background: var(--hz-nav-active);
  border-color: var(--hz-gold-border);
}
.nav-icon {
  font-size: 15px;
  color: var(--hz-text-3);
  transition: color 0.2s var(--hz-ease);
}
.nav-item:hover .nav-icon,
.nav-item.active .nav-icon {
  color: var(--hz-pink);
}

/* 侧边栏琴房便签 */
.sidebar-quote {
  flex: 0 0 auto;
  padding: 11px 12px;
  border-radius: 12px;
  background: var(--hz-card);
  border: 1px solid var(--hz-hairline);
}
.sq-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 6px;
}
.sq-who {
  display: inline-flex;
  align-items: center;
  gap: 6px;
}
.sq-mini-avatar {
  width: 24px;
  height: 24px;
  border-radius: 50%;
  object-fit: cover;
  border: 1px solid var(--hz-gold-border);
}
.sq-label {
  font-size: 11.5px;
  font-weight: 600;
  color: var(--hz-gold);
}
.sq-next {
  border: none;
  background: var(--hz-pink-soft);
  color: var(--hz-pink);
  font-size: 11px;
  padding: 2px 7px;
  border-radius: 999px;
  cursor: pointer;
}
.sq-text {
  margin: 0;
  font-size: 12px;
  line-height: 1.6;
  color: var(--hz-text-2);
}

/* 底部/顶部控制按钮组 */
.nav-actions {
  display: flex;
  flex-wrap: wrap;
  gap: 6px;
  flex: 0 0 auto;
  padding-top: 8px;
  border-top: 1px solid var(--hz-hairline);
}
.theme-toggle,
.decor-toggle,
.cmd-toggle {
  padding: 6px 10px;
  border-radius: var(--hz-radius-pill);
  border: 1px solid var(--hz-hairline);
  background: var(--hz-card);
  color: var(--hz-text-2);
  font-size: 12px;
  cursor: pointer;
  white-space: nowrap;
  transition: color 0.2s var(--hz-ease), border-color 0.2s var(--hz-ease),
    background 0.2s var(--hz-ease);
}
.theme-toggle:hover,
.decor-toggle:hover,
.cmd-toggle:hover {
  color: var(--hz-text);
  border-color: var(--hz-gold-border);
  background: var(--hz-pink-soft);
}
.cmd-toggle kbd {
  font-family: var(--hz-mono);
  font-size: 11px;
}

/* ===== 主内容区 ===== */
.hz-main {
  flex: 1 1 auto;
  min-width: 0;
  max-width: var(--hz-content-w);
  margin: 0 auto;
  padding: 32px 28px 64px;
  min-height: 100vh;
  box-sizing: border-box;
  display: flex;
  flex-direction: column;
  overflow-x: clip;
}

.page-head {
  margin-bottom: 24px;
}
.page-head-row {
  display: flex;
  align-items: flex-start;
  justify-content: space-between;
  gap: 16px;
}
.page-bow {
  width: 44px;
  height: 24px;
  flex-shrink: 0;
  margin-top: 8px;
  opacity: 0.85;
}
.page-title {
  font-size: 30px;
  font-weight: 600;
  letter-spacing: 0.01em;
  margin: 0;
  color: var(--hz-text);
}
.page-sub {
  font-size: 14px;
  color: var(--hz-text-2);
  margin: 8px 0 0;
  max-width: 680px;
  line-height: 1.65;
}

.hz-footer {
  margin-top: auto;
  padding-top: 52px;
  text-align: center;
  font-size: 12px;
  color: var(--hz-text-3);
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 8px;
  flex-wrap: wrap;
}
.footer-sep {
  opacity: 0.5;
}

/* ===== 中窄屏（< 1080px，包括 AstrBot 窄 iframe 与手机）：切换为吸顶横栏 ===== */
@media (max-width: 1079px) {
  .hz-shell {
    flex-direction: column;
  }
  .hz-nav {
    width: 100%;
    height: var(--hz-nav-h);
    flex: 0 0 auto;
    border-right: none;
    border-bottom: 1px solid var(--hz-hairline);
  }
  .hz-nav-inner {
    height: var(--hz-nav-h);
    padding: 0 16px;
    flex-direction: row;
    align-items: center;
    justify-content: space-between;
    gap: 10px;
    overflow: hidden;
  }
  .brand-sub,
  .sidebar-quote,
  .cmd-toggle {
    display: none;
  }
  .hz-menu {
    flex-direction: row;
    align-items: center;
    gap: 4px;
    overflow-x: auto;
    overflow-y: hidden;
    -webkit-overflow-scrolling: touch;
  }
  .nav-group {
    flex-direction: row;
    align-items: center;
    gap: 2px;
    white-space: nowrap;
  }
  .nav-group + .nav-group {
    margin-left: 4px;
    padding-left: 8px;
    border-left: 1px solid var(--hz-border);
  }
  .nav-group-label {
    display: none;
  }
  .nav-item {
    padding: 6px 10px;
    border-radius: var(--hz-radius-pill);
    font-size: 13px;
  }
  .nav-actions {
    padding-top: 0;
    border-top: none;
    flex-wrap: nowrap;
  }
  .hz-main {
    width: 100%;
    min-height: calc(100vh - var(--hz-nav-h));
    padding: 24px 16px 56px;
  }
}

@media (max-width: 720px) {
  .brand-text {
    display: none;
  }
  .nav-group + .nav-group {
    margin-left: 0;
    padding-left: 0;
    border-left: 0;
  }
  .hz-menu {
    mask-image: linear-gradient(to right, #000 calc(100% - 16px), transparent);
    -webkit-mask-image: linear-gradient(to right, #000 calc(100% - 16px), transparent);
  }
}

/* 页面切换动效 */
.page-enter-active,
.page-leave-active {
  transition: opacity 0.22s var(--hz-ease), transform 0.22s var(--hz-ease);
}
.page-enter-from {
  opacity: 0;
  transform: translateY(8px);
}
.page-leave-to {
  opacity: 0;
}

.route-loading {
  position: fixed;
  top: 16px;
  left: 50%;
  transform: translateX(-50%);
  z-index: 120;
  display: inline-flex;
  align-items: center;
  gap: 8px;
  padding: 7px 14px;
  border-radius: 999px;
  background: var(--hz-card-solid);
  border: 1px solid var(--hz-gold-border);
  box-shadow: var(--hz-shadow-card);
  color: var(--hz-text-2);
  font-size: 12.5px;
  pointer-events: none;
}
.route-loading::before {
  content: '';
  width: 12px;
  height: 12px;
  border-radius: 50%;
  border: 2px solid var(--hz-hairline);
  border-top-color: var(--hz-pink);
  animation: route-spin 0.8s linear infinite;
}
@keyframes route-spin {
  to {
    transform: rotate(360deg);
  }
}

/* 快捷跳转弹窗 */
.quick-jump-modal {
  max-width: 520px;
  width: 92vw;
}
.jump-list {
  margin-top: 12px;
  display: flex;
  flex-direction: column;
  gap: 6px;
  max-height: 52vh;
  overflow-y: auto;
}
.jump-item {
  width: 100%;
  text-align: left;
  padding: 10px 12px;
  border-radius: 10px;
  border: 1px solid var(--hz-hairline);
  background: var(--hz-card-2);
  cursor: pointer;
  display: flex;
  flex-direction: column;
  gap: 2px;
  transition: border-color 0.18s ease, background 0.18s ease;
}
.jump-item:hover {
  border-color: var(--hz-gold-border);
  background: var(--hz-pink-soft);
}
.jump-title {
  font-size: 13.5px;
  font-weight: 600;
  color: var(--hz-text);
}
.jump-sub {
  font-size: 12px;
  color: var(--hz-text-3);
}
.jump-empty {
  text-align: center;
  font-size: 12.5px;
  color: var(--hz-text-3);
  padding: 14px 0;
  margin: 0;
}
</style>
