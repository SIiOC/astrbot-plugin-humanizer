<template>
  <n-modal
    :show="show"
    preset="card"
    title="丰川祥子 · 剧场装饰与自定义图源"
    :style="{ width: '660px', maxWidth: '92vw' }"
    @update:show="$emit('update:show', $event)"
  >
    <div class="decor-body">
      <!-- ① 主题与厨力浓度 -->
      <div class="decor-block">
        <div class="decor-head">
          <span class="decor-title sk-serif">剧场演出模式</span>
          <span class="decor-sub">全部偏好与图片仅保存在你的浏览器本地</span>
        </div>
        <div class="decor-row">
          <n-button
            size="small"
            :type="themeMode === 'light' ? 'primary' : 'default'"
            :ghost="themeMode !== 'light'"
            @click="setThemeMode('light')"
          >
            ☀️ 白昼琴房（晴瓷冰蓝）
          </n-button>
          <n-button
            size="small"
            :type="themeMode === 'night' ? 'primary' : 'default'"
            :ghost="themeMode !== 'night'"
            @click="setThemeMode('night')"
          >
            🌙 月夜剧场（Oblivionis）
          </n-button>
          <n-button
            size="small"
            :type="sakikoDensity === 'rich' ? 'primary' : 'default'"
            :ghost="sakikoDensity !== 'rich'"
            @click="setDensity('rich')"
          >
            🎭 满浓度祥子版
          </n-button>
          <n-button
            size="small"
            :type="sakikoDensity === 'refined' ? 'primary' : 'default'"
            :ghost="sakikoDensity !== 'refined'"
            @click="setDensity('refined')"
          >
            🎹 雅致安静模式
          </n-button>
        </div>
      </div>

      <!-- ② 替换祥子主视觉：白昼横幅 / 月夜横幅 / 侧边栏头像 / 看板壁纸 -->
      <div class="decor-block">
        <div class="decor-head">
          <span class="decor-title sk-serif">替换祥子图片（支持官方卡面 / 立绘 / 本地文件）</span>
          <n-button
            v-if="hasAnyCustomImage"
            size="tiny"
            quaternary
            type="error"
            @click="onClearAll"
          >
            全部恢复默认
          </n-button>
        </div>

        <n-radio-group v-model:value="activeSlot" size="small">
          <n-radio value="dayBanner">☀️ 白昼横幅</n-radio>
          <n-radio value="nightBanner">🌙 月夜横幅</n-radio>
          <n-radio value="avatar">🎀 侧边栏头像</n-radio>
          <n-radio value="standee">🖼️ 看板/壁纸</n-radio>
        </n-radio-group>

        <div class="decor-row">
          <input
            ref="fileInput"
            type="file"
            accept="image/*"
            class="hidden-file"
            @change="onPickFile"
          />
          <n-button size="small" type="primary" @click="fileInput?.click()">
            上传本地图片
          </n-button>
          <n-input
            v-model:value="urlDraft"
            size="small"
            placeholder="或粘贴图片直链（https://...），回车立即替换"
            style="flex: 1; min-width: 180px"
            @keyup.enter="applyUrl"
          />
          <n-button size="small" tertiary :disabled="!urlDraft.trim()" @click="applyUrl">
            应用链接
          </n-button>
          <n-button
            v-if="currentSlotSrc"
            size="small"
            quaternary
            type="error"
            @click="clearCurrentSlot"
          >
            恢复此项
          </n-button>
        </div>

        <!-- 当前槽位预览与构图微调 -->
        <div v-if="currentSlotSrc" class="visual-controls">
          <img :src="currentSlotSrc" alt="当前槽位预览" class="visual-thumb" />
          <div class="visual-sliders">
            <template v-if="activeSlot === 'dayBanner' || activeSlot === 'nightBanner'">
              <div class="slider-row">
                <span class="ctrl-label">纵向构图 {{ bannerPosY }}%</span>
                <n-slider
                  :value="bannerPosY"
                  :min="0"
                  :max="100"
                  :step="2"
                  @update:value="onUpdateBannerPosY"
                />
              </div>
              <span class="decor-sub">调小（如 0%~20%）可防止裁到祥子头顶；调大可展示下半身或键盘。</span>
            </template>

            <template v-else-if="activeSlot === 'avatar'">
              <span class="decor-sub">已替换左侧导航顶部的圆形小祥头像，切任意页面均会展示。</span>
            </template>

            <template v-else>
              <div class="decor-row">
                <span class="ctrl-label">显示位置</span>
                <n-radio-group
                  :value="customVisual.mode"
                  size="small"
                  @update:value="v => saveCustomVisual({ mode: v })"
                >
                  <n-radio value="corner">右下角看板</n-radio>
                  <n-radio value="wallpaper">全页淡雅壁纸</n-radio>
                  <n-radio value="both">两者同时</n-radio>
                </n-radio-group>
              </div>
              <div class="slider-row">
                <span class="ctrl-label">透明度 {{ Math.round(customVisual.opacity * 100) }}%</span>
                <n-slider
                  :value="Math.round(customVisual.opacity * 100)"
                  :min="10"
                  :max="95"
                  :step="5"
                  @update:value="v => saveCustomVisual({ opacity: Number(v) / 100 })"
                />
              </div>
              <div v-if="customVisual.mode !== 'wallpaper'" class="slider-row">
                <span class="ctrl-label">看板宽度 {{ customVisual.size }}px</span>
                <n-slider
                  :value="customVisual.size"
                  :min="120"
                  :max="320"
                  :step="10"
                  @update:value="v => saveCustomVisual({ size: Number(v) })"
                />
              </div>
            </template>
          </div>
        </div>
      </div>

      <!-- ③ 剧场八音盒彩蛋（完整原曲前奏合成 + 支持自定义本地原曲音频） -->
      <div class="decor-block">
        <div class="decor-head">
          <span class="decor-title sk-serif">♪ 剧场八音盒彩蛋</span>
          <span class="decor-sub">默认内置 B 大调 6/8 原曲前奏合成；也可导入本地原曲音频片段</span>
        </div>
        <div class="decor-row">
          <n-button size="small" tertiary @click="onPlayArpeggio">
            {{ playingTrack === 'moonlight' ? '⏹ 停止月光' : '♪ 试听月光琶音' }}
          </n-button>
          <n-button size="small" tertiary type="warning" @click="onPlayHaruhikage">
            {{ playingTrack === 'haruhikage' ? '⏹ 停止春日影' : '⚠ 演奏春日影（禁曲）' }}
          </n-button>
          <span v-if="lastNote !== '—'" class="note-pill">{{ lastNote }}</span>
        </div>
        <div class="decor-row">
          <input
            ref="audioInput"
            type="file"
            accept="audio/*"
            class="hidden-file"
            @change="onPickAudio"
          />
          <n-button size="tiny" tertiary @click="audioInput?.click()">
            导入本地原曲音频（MP3/OGG/WAV）
          </n-button>
          <span v-if="customAudioName" class="decor-sub">当前音频：{{ customAudioName }}</span>
          <n-button
            v-if="customAudioName"
            size="tiny"
            quaternary
            type="error"
            @click="onClearAudio"
          >
            恢复内置合成
          </n-button>
        </div>
      </div>
    </div>
  </n-modal>
</template>

<script setup lang="ts">
import { computed, ref, watch } from 'vue'
import { NButton, NInput, NModal, NRadio, NRadioGroup, NSlider, useMessage } from 'naive-ui'
import { useSakikoTheme } from '@/composables/useSakikoTheme'

type ImageSlot = 'dayBanner' | 'nightBanner' | 'avatar' | 'standee'

const props = defineProps<{ show: boolean }>()
defineEmits<{ (e: 'update:show', v: boolean): void }>()

const message = useMessage()
const {
  themeMode,
  sakikoDensity,
  customVisual,
  customAudioName,
  playingTrack,
  lastNote,
  setThemeMode,
  setDensity,
  saveCustomVisual,
  clearCustomVisual,
  saveCustomHaruhikageAudio,
  clearCustomHaruhikageAudio,
  playMoonlightArpeggio,
  playHaruhikageSnippet,
} = useSakikoTheme()

const fileInput = ref<HTMLInputElement | null>(null)
const audioInput = ref<HTMLInputElement | null>(null)
const activeSlot = ref<ImageSlot>('dayBanner')
const urlDraft = ref('')

const currentSlotSrc = computed(() => {
  if (activeSlot.value === 'dayBanner') return customVisual.value.dayBanner
  if (activeSlot.value === 'nightBanner') return customVisual.value.nightBanner
  if (activeSlot.value === 'avatar') return customVisual.value.avatar
  return customVisual.value.src
})

const hasAnyCustomImage = computed(
  () =>
    !!(
      customVisual.value.dayBanner ||
      customVisual.value.nightBanner ||
      customVisual.value.avatar ||
      customVisual.value.src
    ),
)

const bannerPosY = computed(() =>
  activeSlot.value === 'nightBanner'
    ? customVisual.value.nightBannerPosY
    : customVisual.value.dayBannerPosY,
)

function syncUrlDraft() {
  const s = currentSlotSrc.value
  urlDraft.value = s && s.startsWith('http') ? s : ''
}

watch(
  () => [props.show, activeSlot.value],
  ([open]) => {
    if (open) syncUrlDraft()
  },
)

function patchSlot(val: string): boolean {
  if (activeSlot.value === 'dayBanner') return saveCustomVisual({ dayBanner: val })
  if (activeSlot.value === 'nightBanner') return saveCustomVisual({ nightBanner: val })
  if (activeSlot.value === 'avatar') return saveCustomVisual({ avatar: val })
  return saveCustomVisual({ src: val })
}

function onUpdateBannerPosY(v: number) {
  if (activeSlot.value === 'nightBanner') {
    saveCustomVisual({ nightBannerPosY: Number(v) })
  } else {
    saveCustomVisual({ dayBannerPosY: Number(v) })
  }
}

function onPlayArpeggio() {
  playMoonlightArpeggio()
}

function onPlayHaruhikage() {
  const started = playHaruhikageSnippet()
  if (started) {
    message.warning('「为什么要演奏春日影？！」 —— 丰川祥子', { duration: 3600 })
  }
}

async function onPickAudio(ev: Event) {
  const input = ev.target as HTMLInputElement
  const file = input.files?.[0]
  input.value = ''
  if (!file) return
  if (!file.type.startsWith('audio/')) {
    message.warning('请选择音频文件（MP3 / OGG / WAV / M4A）')
    return
  }
  if (file.size > 15 * 1024 * 1024) {
    message.warning('音频文件超过 15 MB，建议截取前奏片段再导入')
    return
  }
  const ok = await saveCustomHaruhikageAudio(file)
  if (ok) {
    message.success(`已导入「${file.name}」（仅保存在本地浏览器，点演奏即可试听）`)
  } else {
    message.error('本地音频存储失败，请检查浏览器存储权限')
  }
}

async function onClearAudio() {
  await clearCustomHaruhikageAudio()
  message.info('已恢复为内置原曲前奏合成')
}

function applyUrl() {
  const u = urlDraft.value.trim()
  if (!u) return
  if (!/^https?:\/\//i.test(u)) {
    message.warning('请输入 http:// 或 https:// 开头的图片直链')
    return
  }
  if (patchSlot(u)) {
    message.success('已替换当前槽位图片')
  } else {
    message.error('浏览器本地存储不可用')
  }
}

function clearCurrentSlot() {
  patchSlot('')
  urlDraft.value = ''
  message.info('已恢复此槽位为内置图')
}

function onClearAll() {
  clearCustomVisual()
  urlDraft.value = ''
  message.info('已全部恢复为内置祥子图')
}

function onPickFile(ev: Event) {
  const input = ev.target as HTMLInputElement
  const file = input.files?.[0]
  input.value = ''
  if (!file) return
  if (!file.type.startsWith('image/')) {
    message.warning('请选择图片文件（PNG / JPG / WebP）')
    return
  }
  const reader = new FileReader()
  reader.onload = () => {
    const rawDataUrl = String(reader.result || '')
    if (!rawDataUrl) return
    const img = new Image()
    img.onload = () => {
      try {
        const maxSide = activeSlot.value === 'avatar' ? 384 : 1280
        let w = img.naturalWidth || img.width
        let h = img.naturalHeight || img.height
        const scale = Math.min(1, maxSide / Math.max(w, h, 1))
        w = Math.max(1, Math.round(w * scale))
        h = Math.max(1, Math.round(h * scale))
        const canvas = document.createElement('canvas')
        canvas.width = w
        canvas.height = h
        const ctx = canvas.getContext('2d')
        if (!ctx) throw new Error('no ctx')
        ctx.drawImage(img, 0, 0, w, h)
        let out =
          activeSlot.value === 'standee' && file.type === 'image/png'
            ? canvas.toDataURL('image/png')
            : canvas.toDataURL('image/webp', 0.86)
        if (out.length > 1_800_000) {
          out = canvas.toDataURL('image/webp', 0.78)
        }
        if (patchSlot(out)) {
          message.success('已载入自定义祥子图片（仅保存在本地浏览器）')
        } else {
          message.error('图片超出浏览器本地配额，请改用图片链接或稍小一点的图片')
        }
      } catch {
        if (patchSlot(rawDataUrl)) {
          message.success('已载入自定义祥子图片')
        } else {
          message.error('图片超出本地存储配额')
        }
      }
    }
    img.src = rawDataUrl
  }
  reader.readAsDataURL(file)
}
</script>

<style scoped>
.decor-body {
  display: flex;
  flex-direction: column;
  gap: 16px;
}
.decor-block {
  padding: 14px 16px;
  border-radius: 12px;
  background: var(--hz-card-2);
  border: 1px solid var(--hz-hairline);
  display: flex;
  flex-direction: column;
  gap: 10px;
}
.decor-head {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 10px;
  flex-wrap: wrap;
}
.decor-title {
  font-size: 14.5px;
  color: var(--hz-text);
}
.decor-sub {
  font-size: 12px;
  color: var(--hz-text-3);
}
.decor-row {
  display: flex;
  align-items: center;
  gap: 8px;
  flex-wrap: wrap;
}
.hidden-file {
  display: none;
}
.visual-controls {
  display: flex;
  align-items: flex-start;
  gap: 14px;
  margin-top: 4px;
  flex-wrap: wrap;
}
.visual-thumb {
  width: 96px;
  height: 76px;
  object-fit: cover;
  border-radius: 10px;
  background: var(--hz-card-solid);
  border: 1px solid var(--hz-gold-border);
}
.visual-sliders {
  flex: 1;
  min-width: 220px;
  display: flex;
  flex-direction: column;
  gap: 8px;
}
.ctrl-label {
  font-size: 12px;
  color: var(--hz-text-2);
  white-space: nowrap;
}
.slider-row {
  display: grid;
  grid-template-columns: 108px 1fr;
  align-items: center;
  gap: 10px;
}
.note-pill {
  margin-left: auto;
  font-size: 11.5px;
  font-family: var(--hz-mono);
  padding: 2px 9px;
  border-radius: 999px;
  background: var(--hz-gold-soft);
  color: var(--hz-gold);
}
</style>
