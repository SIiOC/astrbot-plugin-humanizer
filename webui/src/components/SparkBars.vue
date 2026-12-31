<template>
  <template v-if="nums.length">
    <!-- 缓存命中：固定比例圆角胶囊灯珠列（最新在右，不会被拉宽变形） -->
    <div v-if="hitMode" class="spark-leds" role="img" :aria-label="aria">
      <span
        v-for="(v, i) in nums"
        :key="i"
        class="spark-led"
        :class="[
          v > 0 ? 'is-hit' : 'is-miss',
          { 'is-latest': i === nums.length - 1 },
        ]"
        :title="`第 ${i + 1} 次检索 · ${v > 0 ? '缓存命中' : '未命中'}`"
      ></span>
    </div>

    <!-- 注入字符趋势：SVG 平滑面积折线 + 均值虚线 + 末端高亮圆点 -->
    <div v-else class="spark-chart-wrap" role="img" :aria-label="aria">
      <span v-if="activePoint" class="spark-tooltip">
        第 {{ activePoint.idx + 1 }} 轮 · {{ activePoint.v }} 字
      </span>
      <svg
        class="spark-svg"
        :viewBox="`0 0 ${W} ${H}`"
        preserveAspectRatio="xMidYMid meet"
      >
        <defs>
          <linearGradient :id="gradId" x1="0" y1="0" x2="0" y2="1">
            <stop offset="0%" stop-color="var(--hz-pink-solid)" stop-opacity="0.28" />
            <stop offset="100%" stop-color="var(--hz-pink-solid)" stop-opacity="0.01" />
          </linearGradient>
        </defs>

        <!-- 底部极细基线 -->
        <line
          :x1="PAD_L"
          :x2="W - PAD_R"
          :y1="BASE_Y"
          :y2="BASE_Y"
          class="spark-baseline"
        />

        <!-- 均值虚线 -->
        <line
          :x1="PAD_L"
          :x2="W - PAD_R"
          :y1="meanY"
          :y2="meanY"
          class="spark-mean-line"
        >
          <title>均值 {{ meanVal }} 字</title>
        </line>

        <!-- 面积渐变填充与平滑折线（2 个点及以上） -->
        <path v-if="areaPath" :d="areaPath" :fill="`url(#${gradId})`" />
        <path v-if="linePath" :d="linePath" class="spark-line" />

        <!-- 悬停垂直参考线 -->
        <line
          v-if="activePoint"
          :x1="activePoint.x"
          :x2="activePoint.x"
          :y1="PAD_T"
          :y2="BASE_Y"
          class="spark-crosshair"
        />

        <!-- 数据节点与交互热区 -->
        <g v-for="pt in points" :key="pt.idx" class="spark-pt-group">
          <circle
            v-if="isFocus(pt.idx)"
            :cx="pt.x"
            :cy="pt.y"
            r="7.2"
            class="spark-dot-halo"
          />
          <circle
            :cx="pt.x"
            :cy="pt.y"
            :r="isFocus(pt.idx) ? 3.5 : 2.1"
            class="spark-dot"
            :class="{ 'is-focus': isFocus(pt.idx) }"
          />
          <circle
            :cx="pt.x"
            :cy="pt.y"
            r="11"
            fill="transparent"
            class="spark-hit"
            @mouseenter="hoveredIdx = pt.idx"
            @mouseleave="hoveredIdx = null"
          >
            <title>第 {{ pt.idx + 1 }} 轮 · {{ pt.v }} 字符</title>
          </circle>
        </g>
      </svg>
    </div>
  </template>
  <p v-else class="spark-empty">暂无数据，产生一次回复后出现</p>
</template>

<script lang="ts">
let _uidSeed = 0
</script>

<script setup lang="ts">
import { computed, ref } from 'vue'

const uid = ++_uidSeed

const props = defineProps<{
  values: (number | boolean)[]
  hitMode?: boolean
}>()

const W = 360
const H = 86
const PAD_L = 10
const PAD_R = 10
const PAD_T = 12
const PAD_B = 12
const INNER_W = W - PAD_L - PAD_R
const INNER_H = H - PAD_T - PAD_B
const BASE_Y = H - PAD_B

const gradId = `hz-spark-grad-${uid}`
const hoveredIdx = ref<number | null>(null)

const nums = computed(() =>
  (props.values || []).map((v) => (typeof v === 'boolean' ? (v ? 1 : 0) : Number(v) || 0)),
)
const aria = computed(() => (props.hitMode ? '最近检索缓存命中序列' : '最近注入字符趋势'))

const meanVal = computed(() => {
  if (!nums.value.length) return 0
  const sum = nums.value.reduce((a, b) => a + b, 0)
  return Math.round(sum / nums.value.length)
})

interface ChartPoint {
  idx: number
  v: number
  x: number
  y: number
}

const scale = computed(() => {
  const arr = nums.value
  if (!arr.length) return { low: 0, high: 1, flat: true }
  const minV = Math.min(...arr)
  const maxV = Math.max(...arr)
  const span = maxV - minV
  if (span === 0) return { low: 0, high: Math.max(1, maxV * 2), flat: true }
  const pad = Math.max(span * 0.24, maxV * 0.08)
  return {
    low: Math.max(0, minV - pad),
    high: maxV + pad * 0.42,
    flat: false,
  }
})

function yFor(v: number): number {
  const s = scale.value
  if (s.flat) return PAD_T + INNER_H * 0.48
  const ratio = (v - s.low) / Math.max(1e-6, s.high - s.low)
  return Math.round((PAD_T + (1 - Math.min(1, Math.max(0, ratio))) * INNER_H) * 10) / 10
}

const points = computed<ChartPoint[]>(() => {
  const arr = nums.value
  const n = arr.length
  if (!n) return []
  if (n === 1) {
    return [{ idx: 0, v: arr[0], x: W / 2, y: yFor(arr[0]) }]
  }
  return arr.map((v, idx) => ({
    idx,
    v,
    x: Math.round((PAD_L + (idx / (n - 1)) * INNER_W) * 10) / 10,
    y: yFor(v),
  }))
})

const meanY = computed(() => yFor(meanVal.value))

/** Fritsch-Carlson 单调三次样条，避免过冲或折线生硬 */
function buildSmoothLine(pts: ChartPoint[]): string {
  const n = pts.length
  if (n < 2) return ''
  if (n === 2) return `M ${pts[0].x} ${pts[0].y} L ${pts[1].x} ${pts[1].y}`

  const dx: number[] = []
  const slope: number[] = []
  for (let i = 0; i < n - 1; i++) {
    const d = pts[i + 1].x - pts[i].x
    dx.push(d)
    slope.push(d ? (pts[i + 1].y - pts[i].y) / d : 0)
  }

  const m: number[] = new Array(n).fill(0)
  m[0] = slope[0]
  m[n - 1] = slope[n - 2]
  for (let i = 1; i < n - 1; i++) {
    if (slope[i - 1] * slope[i] <= 0) {
      m[i] = 0
    } else {
      const avg = (slope[i - 1] + slope[i]) / 2
      const limit = 2.6 * Math.min(Math.abs(slope[i - 1]), Math.abs(slope[i]))
      m[i] = Math.sign(avg) * Math.min(Math.abs(avg), limit)
    }
  }

  let d = `M ${pts[0].x} ${pts[0].y}`
  for (let i = 0; i < n - 1; i++) {
    const step = dx[i] / 3
    const cp1x = Math.round((pts[i].x + step) * 10) / 10
    const cp1y = Math.round((pts[i].y + m[i] * step) * 10) / 10
    const cp2x = Math.round((pts[i + 1].x - step) * 10) / 10
    const cp2y = Math.round((pts[i + 1].y - m[i + 1] * step) * 10) / 10
    d += ` C ${cp1x} ${cp1y}, ${cp2x} ${cp2y}, ${pts[i + 1].x} ${pts[i + 1].y}`
  }
  return d
}

const linePath = computed(() => buildSmoothLine(points.value))
const areaPath = computed(() => {
  const pts = points.value
  if (pts.length < 2 || !linePath.value) return ''
  const first = pts[0]
  const last = pts[pts.length - 1]
  return `${linePath.value} L ${last.x} ${BASE_Y} L ${first.x} ${BASE_Y} Z`
})

const activePoint = computed(() => {
  if (hoveredIdx.value === null) return null
  return points.value[hoveredIdx.value] || null
})

function isFocus(idx: number): boolean {
  if (hoveredIdx.value !== null) return hoveredIdx.value === idx
  return idx === points.value.length - 1
}
</script>

<style scoped>
/* 面积折线图 */
.spark-chart-wrap {
  position: relative;
  margin: 2px 0 4px;
}
.spark-svg {
  display: block;
  width: 100%;
  height: auto;
  max-height: 104px;
  overflow: visible;
}
.spark-baseline {
  stroke: var(--hz-hairline);
  stroke-width: 1;
}
.spark-mean-line {
  stroke: var(--hz-gold);
  stroke-width: 1;
  stroke-dasharray: 3 4;
  stroke-opacity: 0.56;
}
.spark-line {
  fill: none;
  stroke: var(--hz-pink);
  stroke-width: 2;
  stroke-linecap: round;
  stroke-linejoin: round;
}
.spark-crosshair {
  stroke: var(--hz-hairline-strong);
  stroke-width: 1;
  stroke-dasharray: 2 2;
  pointer-events: none;
}
.spark-dot-halo {
  fill: var(--hz-pink-solid);
  fill-opacity: 0.22;
  pointer-events: none;
}
.spark-dot {
  fill: var(--hz-pink);
  fill-opacity: 0.62;
  transition: r 0.16s var(--hz-ease), fill-opacity 0.16s var(--hz-ease);
  pointer-events: none;
}
.spark-dot.is-focus {
  fill: var(--hz-pink-solid);
  fill-opacity: 1;
  stroke: var(--hz-card-solid);
  stroke-width: 1.6;
}
.spark-hit {
  cursor: pointer;
}
.spark-tooltip {
  position: absolute;
  top: 0;
  right: 2px;
  padding: 2px 8px;
  border-radius: 999px;
  font-size: 11px;
  font-variant-numeric: tabular-nums;
  color: var(--hz-pink);
  background: var(--hz-pink-soft);
  border: 1px solid var(--hz-hairline);
  pointer-events: none;
  z-index: 2;
}

/* 固定宽度胶囊灯珠列 */
.spark-leds {
  display: flex;
  flex-wrap: wrap;
  align-items: center;
  gap: 6px;
  min-height: 44px;
  padding: 10px 2px 8px;
}
.spark-led {
  flex: 0 0 auto;
  width: 12px;
  height: 24px;
  border-radius: 999px;
  box-sizing: border-box;
  transition: transform 0.2s var(--hz-ease), box-shadow 0.2s var(--hz-ease), opacity 0.2s var(--hz-ease);
}
.spark-led:hover {
  transform: translateY(-2px);
}
.spark-led.is-hit {
  background: var(--hz-olive);
  border: 1px solid transparent;
  box-shadow: 0 0 8px rgba(59, 125, 110, 0.36);
}
:global(:root[data-theme="night"]) .spark-led.is-hit {
  box-shadow: 0 0 10px rgba(107, 196, 173, 0.45);
}
.spark-led.is-miss {
  background: var(--hz-card-2);
  border: 1.5px solid var(--hz-hairline-strong);
  opacity: 0.85;
}
.spark-led.is-latest {
  outline: 2px solid var(--hz-pink-soft);
  outline-offset: 2px;
}
.spark-led.is-latest.is-hit {
  box-shadow: 0 0 12px rgba(59, 125, 110, 0.55);
}

.spark-empty {
  margin: 8px 0 4px;
  font-size: 12px;
  color: var(--hz-text-3);
}
</style>
