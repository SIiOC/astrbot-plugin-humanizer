import { computed, ref } from 'vue'

export type ThemeMode = 'light' | 'night'
export type SakikoDensity = 'rich' | 'refined'
export type VisualDisplayMode = 'corner' | 'wallpaper' | 'both'

export interface CustomVisualConfig {
  src: string
  mode: VisualDisplayMode
  opacity: number
  size: number
  /** 自定义白昼横幅主图（留空则用内置图） */
  dayBanner: string
  dayBannerPosY: number
  /** 自定义月夜 Oblivionis 横幅主图（留空则用内置图） */
  nightBanner: string
  nightBannerPosY: number
  /** 自定义侧边栏头像（留空则用内置 Q 版小祥） */
  avatar: string
}

const THEME_KEY = 'humanizer-console-theme'
const DENSITY_KEY = 'humanizer-sakiko-density'
const VISUAL_KEY = 'humanizer-sakiko-visual'
const AUDIO_META_KEY = 'humanizer-sakiko-audio-meta'
const AUDIO_DB_NAME = 'humanizer-sakiko-media'
const AUDIO_STORE_NAME = 'audio'
const AUDIO_RECORD_KEY = 'haruhikage'

const DEFAULT_VISUAL: CustomVisualConfig = {
  src: '',
  mode: 'corner',
  opacity: 0.72,
  size: 200,
  dayBanner: '',
  dayBannerPosY: 12,
  nightBanner: '',
  nightBannerPosY: 12,
  avatar: '',
}

const QUOTES_DAY = [
  '「ごきげんよう。你这个人，满脑子都只想着调参数呢。」',
  '「『客服 S』在线值守中。再乱动开关，就只能用礼貌的敬语敷衍你了哦。」',
  '「为什么要演奏春日影？！……算了，先把今天的说话风格调好吧。」',
  '「祝你幸福。（……不过主动聊天和润色去痕还是别乱关比较好。）」',
  '「わたくし可是很忙的，既然托付给我，就请把对话节律安心交出来吧。」',
]

const QUOTES_NIGHT = [
  '「欢迎来到迷子的乐园。今夜的对话，由 Key. Oblivionis 接管。」',
  '「Ave Mujica 是背负着各自人生的乐队——每一轮回复的节拍，就由わたくし来背负吧。」',
  '「忘却过往的机械 AI 腔吧……在假面之下，只留下最拟人的回响。」',
  '「既然已经踏上舞台，就请做好觉悟，不要半途而废。」',
  '「齿轮转动，蓝玫瑰盛放——今夜的演出绝不允许半点敷衍。」',
]

function loadTheme(): ThemeMode {
  try {
    return localStorage.getItem(THEME_KEY) === 'night' ? 'night' : 'light'
  } catch {
    return 'light'
  }
}

function loadDensity(): SakikoDensity {
  try {
    return localStorage.getItem(DENSITY_KEY) === 'refined' ? 'refined' : 'rich'
  } catch {
    return 'rich'
  }
}

function loadVisual(): CustomVisualConfig {
  try {
    const raw = localStorage.getItem(VISUAL_KEY)
    if (!raw) return { ...DEFAULT_VISUAL }
    const parsed = JSON.parse(raw)
    return {
      src: typeof parsed.src === 'string' ? parsed.src : '',
      mode: ['corner', 'wallpaper', 'both'].includes(parsed.mode) ? parsed.mode : 'corner',
      opacity:
        typeof parsed.opacity === 'number' && parsed.opacity >= 0.08 && parsed.opacity <= 1
          ? parsed.opacity
          : DEFAULT_VISUAL.opacity,
      size:
        typeof parsed.size === 'number' && parsed.size >= 110 && parsed.size <= 340
          ? parsed.size
          : DEFAULT_VISUAL.size,
      dayBanner: typeof parsed.dayBanner === 'string' ? parsed.dayBanner : '',
      dayBannerPosY:
        typeof parsed.dayBannerPosY === 'number' && parsed.dayBannerPosY >= 0 && parsed.dayBannerPosY <= 100
          ? parsed.dayBannerPosY
          : DEFAULT_VISUAL.dayBannerPosY,
      nightBanner: typeof parsed.nightBanner === 'string' ? parsed.nightBanner : '',
      nightBannerPosY:
        typeof parsed.nightBannerPosY === 'number' && parsed.nightBannerPosY >= 0 && parsed.nightBannerPosY <= 100
          ? parsed.nightBannerPosY
          : DEFAULT_VISUAL.nightBannerPosY,
      avatar: typeof parsed.avatar === 'string' ? parsed.avatar : '',
    }
  } catch {
    return { ...DEFAULT_VISUAL }
  }
}

function loadAudioName(): string {
  try {
    return localStorage.getItem(AUDIO_META_KEY) || ''
  } catch {
    return ''
  }
}

function openAudioDb(): Promise<IDBDatabase> {
  return new Promise((resolve, reject) => {
    const req = indexedDB.open(AUDIO_DB_NAME, 1)
    req.onupgradeneeded = () => {
      const db = req.result
      if (!db.objectStoreNames.contains(AUDIO_STORE_NAME)) {
        db.createObjectStore(AUDIO_STORE_NAME)
      }
    }
    req.onsuccess = () => resolve(req.result)
    req.onerror = () => reject(req.error || new Error('IndexedDB unavailable'))
  })
}

async function putAudioBlob(blob: Blob): Promise<void> {
  const db = await openAudioDb()
  try {
    await new Promise<void>((resolve, reject) => {
      const tx = db.transaction(AUDIO_STORE_NAME, 'readwrite')
      tx.objectStore(AUDIO_STORE_NAME).put(blob, AUDIO_RECORD_KEY)
      tx.oncomplete = () => resolve()
      tx.onerror = () => reject(tx.error || new Error('IndexedDB write failed'))
    })
  } finally {
    db.close()
  }
}

async function getAudioBlob(): Promise<Blob | null> {
  try {
    const db = await openAudioDb()
    try {
      return await new Promise<Blob | null>((resolve, reject) => {
        const tx = db.transaction(AUDIO_STORE_NAME, 'readonly')
        const req = tx.objectStore(AUDIO_STORE_NAME).get(AUDIO_RECORD_KEY)
        req.onsuccess = () => resolve(req.result instanceof Blob ? req.result : null)
        req.onerror = () => reject(req.error)
      })
    } finally {
      db.close()
    }
  } catch {
    return null
  }
}

async function deleteAudioBlob(): Promise<void> {
  try {
    const db = await openAudioDb()
    try {
      await new Promise<void>((resolve, reject) => {
        const tx = db.transaction(AUDIO_STORE_NAME, 'readwrite')
        tx.objectStore(AUDIO_STORE_NAME).delete(AUDIO_RECORD_KEY)
        tx.oncomplete = () => resolve()
        tx.onerror = () => reject(tx.error)
      })
    } finally {
      db.close()
    }
  } catch {
    /* 忽略 */
  }
}

const themeMode = ref<ThemeMode>(loadTheme())
const sakikoDensity = ref<SakikoDensity>(loadDensity())
const customVisual = ref<CustomVisualConfig>(loadVisual())
const customAudioName = ref<string>(loadAudioName())
const playingTrack = ref<'haruhikage' | 'moonlight' | null>(null)
const quoteIndex = ref(0)
const lastNote = ref('—')

let audioCtx: AudioContext | null = null
let reverbNode: ConvolverNode | null = null
let playbackGeneration = 0
const activeTimers: number[] = []
const activeGains: GainNode[] = []
let activeHtmlAudio: HTMLAudioElement | null = null
let activeObjectUrl = ''

function midiToFreq(midi: number): number {
  return 440 * Math.pow(2, (midi - 69) / 12)
}

function getAudioContext(): AudioContext | null {
  try {
    const Ctx = window.AudioContext || (window as any).webkitAudioContext
    if (!Ctx) return null
    if (!audioCtx) audioCtx = new Ctx()
    if (audioCtx.state === 'suspended') audioCtx.resume()
    return audioCtx
  } catch {
    return null
  }
}

/** 生成 1.7s 柔美立体声琴房混响脉冲，零外部依赖 */
function getReverbBus(ctx: AudioContext): ConvolverNode | null {
  try {
    if (reverbNode && reverbNode.context === ctx) return reverbNode
    const seconds = 1.7
    const rate = ctx.sampleRate
    const len = Math.floor(rate * seconds)
    const ir = ctx.createBuffer(2, len, rate)
    for (let ch = 0; ch < 2; ch++) {
      const data = ir.getChannelData(ch)
      for (let i = 0; i < len; i++) {
        const t = i / len
        const decay = Math.pow(1 - t, 2.8)
        data[i] = (Math.random() * 2 - 1) * decay * 0.42
      }
    }
    const conv = ctx.createConvolver()
    conv.buffer = ir
    const wetGain = ctx.createGain()
    wetGain.gain.value = 0.28
    const wetLp = ctx.createBiquadFilter()
    wetLp.type = 'lowpass'
    wetLp.frequency.value = 3200
    conv.connect(wetLp)
    wetLp.connect(wetGain)
    wetGain.connect(ctx.destination)
    reverbNode = conv
    return conv
  } catch {
    return null
  }
}

export function stopSakikoAudio() {
  playbackGeneration += 1
  playingTrack.value = null
  while (activeTimers.length) {
    const id = activeTimers.pop()
    if (id !== undefined) window.clearTimeout(id)
  }
  if (activeHtmlAudio) {
    try {
      activeHtmlAudio.pause()
      activeHtmlAudio.currentTime = 0
    } catch {
      /* 忽略 */
    }
    activeHtmlAudio = null
  }
  if (activeObjectUrl) {
    try {
      URL.revokeObjectURL(activeObjectUrl)
    } catch {
      /* 忽略 */
    }
    activeObjectUrl = ''
  }
  const ctx = audioCtx
  while (activeGains.length) {
    const g = activeGains.pop()
    if (!g || !ctx) continue
    try {
      const now = ctx.currentTime
      g.gain.cancelScheduledValues(now)
      g.gain.setTargetAtTime(0.0001, now, 0.018)
    } catch {
      /* 忽略 */
    }
  }
}

function schedulePianoVoice(
  ctx: AudioContext,
  freq: number,
  startAt: number,
  durationSec: number,
  velocity = 0.13,
  sendReverb = true,
) {
  const filter = ctx.createBiquadFilter()
  filter.type = 'lowpass'
  const brightCut = Math.min(freq * 5.0, 5800)
  const warmCut = Math.min(freq * 1.85, 1900)
  filter.frequency.setValueAtTime(brightCut, startAt)
  filter.frequency.exponentialRampToValueAtTime(
    warmCut,
    startAt + Math.min(0.6, Math.max(0.15, durationSec * 0.72)),
  )

  const env = ctx.createGain()
  env.gain.setValueAtTime(0.0001, startAt)
  env.gain.linearRampToValueAtTime(velocity, startAt + 0.009)
  const releaseEnd = startAt + Math.max(0.32, durationSec) + 0.42
  env.gain.exponentialRampToValueAtTime(
    Math.max(0.0008, velocity * 0.3),
    startAt + Math.max(0.16, durationSec * 0.85),
  )
  env.gain.exponentialRampToValueAtTime(0.0001, releaseEnd)

  const partials: Array<{ type: OscillatorType; mult: number; level: number }> = [
    { type: 'triangle', mult: 1, level: 0.72 },
    { type: 'sine', mult: 2, level: 0.22 },
    { type: 'sine', mult: 3, level: 0.06 },
  ]

  filter.connect(env)
  env.connect(ctx.destination)
  if (sendReverb) {
    const rev = getReverbBus(ctx)
    if (rev) env.connect(rev)
  }
  activeGains.push(env)

  for (const p of partials) {
    const osc = ctx.createOscillator()
    const pGain = ctx.createGain()
    osc.type = p.type
    osc.frequency.setValueAtTime(freq * p.mult, startAt)
    pGain.gain.setValueAtTime(p.level, startAt)
    osc.connect(pGain)
    pGain.connect(filter)
    osc.start(startAt)
    osc.stop(releaseEnd + 0.05)
  }
}

/** 柔和弦乐/风琴垫底，还原 CRYCHIC 第 2~4 遍前奏的情绪铺陈 */
function scheduleWarmPad(
  ctx: AudioContext,
  midis: number[],
  startAt: number,
  durationSec: number,
  velocity = 0.022,
) {
  const filter = ctx.createBiquadFilter()
  filter.type = 'lowpass'
  filter.frequency.setValueAtTime(1150, startAt)

  const env = ctx.createGain()
  env.gain.setValueAtTime(0.0001, startAt)
  env.gain.linearRampToValueAtTime(velocity, startAt + Math.min(0.42, durationSec * 0.3))
  env.gain.setValueAtTime(velocity * 0.9, startAt + Math.max(0.45, durationSec * 0.75))
  env.gain.exponentialRampToValueAtTime(0.0001, startAt + durationSec + 0.45)

  filter.connect(env)
  env.connect(ctx.destination)
  const rev = getReverbBus(ctx)
  if (rev) env.connect(rev)
  activeGains.push(env)

  for (const m of midis) {
    const baseFreq = midiToFreq(m)
    for (const detune of [-4, 4]) {
      const osc = ctx.createOscillator()
      osc.type = 'sine'
      osc.frequency.setValueAtTime(baseFreq, startAt)
      osc.detune.setValueAtTime(detune, startAt)
      osc.connect(filter)
      osc.start(startAt)
      osc.stop(startAt + durationSec + 0.5)
    }
  }
}

export function applySakikoDocumentAttrs() {
  try {
    document.documentElement.dataset.theme = themeMode.value
    document.documentElement.dataset.density = sakikoDensity.value
  } catch {
    /* SSR/受限环境忽略 */
  }
}

export function playPianoNote(freq: number, noteLabel?: string) {
  const ctx = getAudioContext()
  if (ctx) {
    try {
      if (activeGains.length > 64) activeGains.splice(0, activeGains.length - 32)
      schedulePianoVoice(ctx, freq, ctx.currentTime + 0.005, 0.9, 0.14)
    } catch {
      /* 浏览器自动播放受限或不支持 AudioContext 时静默忽略 */
    }
  }
  if (noteLabel) {
    lastNote.value = `${noteLabel} (${freq.toFixed(1)} Hz)`
  }
}

export function playMoonlightArpeggio(onStep?: (note: string) => void): boolean {
  if (playingTrack.value === 'moonlight') {
    stopSakikoAudio()
    return false
  }
  stopSakikoAudio()
  const ctx = getAudioContext()
  if (!ctx) return false
  const gen = playbackGeneration
  playingTrack.value = 'moonlight'
  const t0 = ctx.currentTime + 0.04

  // 贝多芬《月光奏鸣曲》第一乐章 C# 小调三连音琶音
  const stepSec = 0.27
  const bass: Array<{ midi: number; at: number; dur: number }> = [
    { midi: 49, at: 0, dur: stepSec * 6 },
    { midi: 47, at: stepSec * 6, dur: stepSec * 6 },
  ]
  const arp: Array<{ note: string; midi: number }> = [
    { note: 'G#3', midi: 56 },
    { note: 'C#4', midi: 61 },
    { note: 'E4', midi: 64 },
    { note: 'G#3', midi: 56 },
    { note: 'C#4', midi: 61 },
    { note: 'E4', midi: 64 },
    { note: 'G#3', midi: 56 },
    { note: 'C#4', midi: 61 },
    { note: 'E4', midi: 64 },
    { note: 'A3', midi: 57 },
    { note: 'C#4', midi: 61 },
    { note: 'E4', midi: 64 },
  ]

  for (const b of bass) {
    schedulePianoVoice(ctx, midiToFreq(b.midi), t0 + b.at, b.dur, 0.085)
  }
  arp.forEach((item, idx) => {
    const startSec = idx * stepSec
    schedulePianoVoice(ctx, midiToFreq(item.midi), t0 + startSec, stepSec * 1.9, 0.11)
    const tid = window.setTimeout(() => {
      if (gen !== playbackGeneration) return
      lastNote.value = `月光 · ${item.note}`
      if (onStep) onStep(item.note)
    }, Math.round(startSec * 1000))
    activeTimers.push(tid)
  })
  const doneTid = window.setTimeout(() => {
    if (gen === playbackGeneration) {
      playingTrack.value = null
      activeGains.length = 0
      activeTimers.length = 0
    }
  }, Math.round((arp.length * stepSec + 1.0) * 1000))
  activeTimers.push(doneTid)
  return true
}

function playHaruhikageSynth(onStep?: (note: string) => void): boolean {
  const ctx = getAudioContext()
  if (!ctx) {
    playingTrack.value = null
    return false
  }
  const gen = playbackGeneration
  playingTrack.value = 'haruhikage'
  const t0 = ctx.currentTime + 0.04

  // 《春日影》（CRYCHIC / MyGO!!!!!）原曲完整 4 遍前奏（B 大调 · 6/8 拍 · 97 BPM，约 15 秒）
  // 和声走向严格采用原曲 | B | Emaj7 |，主旋律还原原曲高音区 D#6 - C#6 - B5 - C#6 - D#6 · E6 - D#6 - C#6
  const eighth = 0.30928
  const barLen = eighth * 6 // 1.8557s
  const phraseLen = barLen * 2 // 3.7113s

  const motif: Array<{ note: string; midi: number; at: number; dur: number }> = [
    { note: 'D#6', midi: 87, at: 0.0, dur: 0.59 },
    { note: 'C#6', midi: 85, at: 0.619, dur: 0.3 },
    { note: 'B5', midi: 83, at: 0.928, dur: 0.59 },
    { note: 'C#6', midi: 85, at: 1.546, dur: 0.3 },
    { note: 'D#6', midi: 87, at: 1.856, dur: 0.44 },
    { note: 'E6', midi: 88, at: 2.32, dur: 0.15 },
    { note: 'D#6', midi: 87, at: 2.474, dur: 0.3 },
    { note: 'C#6', midi: 85, at: 2.784, dur: 0.88 },
  ]

  // 6/8 拍流动分解和弦：第 1 小节 Badd9，第 2 小节 Emaj7
  const arpBarB = [47, 54, 59, 63, 66, 59] // B2, F#3, B3, D#4, F#4, B3
  const arpBarE = [40, 47, 52, 56, 59, 63] // E2, B2, E3, G#3, B3, D#4

  for (let rep = 0; rep < 4; rep++) {
    const base = rep * phraseLen
    const dynamic = rep === 0 ? 0.82 : rep === 1 ? 0.92 : rep === 2 ? 1.05 : 1.0

    // 左手 6/8 流动钢琴琶音
    arpBarB.forEach((m, step) => {
      const accent = step === 0 ? 1.15 : step === 3 ? 0.95 : 0.72
      schedulePianoVoice(
        ctx,
        midiToFreq(m),
        t0 + base + step * eighth,
        eighth * (step === 0 ? 3.2 : 1.75),
        0.056 * dynamic * accent,
      )
    })
    arpBarE.forEach((m, step) => {
      const accent = step === 0 ? 1.15 : step === 3 ? 0.95 : 0.72
      schedulePianoVoice(
        ctx,
        midiToFreq(m),
        t0 + base + barLen + step * eighth,
        eighth * (step === 0 ? 3.2 : 1.75),
        0.056 * dynamic * accent,
      )
    })

    // 第 2~4 遍加入温暖弦乐/风琴长音铺底（B → Emaj7）
    if (rep >= 1) {
      const padVol = rep === 1 ? 0.016 : 0.025
      scheduleWarmPad(ctx, [59, 63, 66], t0 + base, barLen, padVol)
      scheduleWarmPad(ctx, [52, 56, 59, 63], t0 + base + barLen, barLen, padVol)
    }

    // 第 3~4 遍补入低八度深沉根音（B1 / E2），情绪推进到满格
    if (rep >= 2) {
      schedulePianoVoice(ctx, midiToFreq(35), t0 + base, barLen * 0.95, 0.07) // B1
      schedulePianoVoice(ctx, midiToFreq(40), t0 + base + barLen, barLen * 0.95, 0.075) // E2
    }

    // 右手标志性高音清澈钢琴主旋律（叠加极轻低八度增加琴体共鸣）
    for (const item of motif) {
      const startSec = base + item.at
      schedulePianoVoice(ctx, midiToFreq(item.midi), t0 + startSec, item.dur, 0.095 * dynamic)
      schedulePianoVoice(
        ctx,
        midiToFreq(item.midi - 12),
        t0 + startSec,
        item.dur * 1.1,
        0.048 * dynamic,
      )
      const tid = window.setTimeout(() => {
        if (gen !== playbackGeneration) return
        lastNote.value = `春日影 · 第 ${rep + 1}/4 遍 · ${item.note}`
        if (onStep) onStep(item.note)
      }, Math.round(startSec * 1000))
      activeTimers.push(tid)
    }
  }

  // 第 4 遍结束温柔收束在 Badd9 主和弦
  const endAt = phraseLen * 4
  ;[47, 54, 59, 61, 63, 66, 71].forEach((m, i) => {
    schedulePianoVoice(
      ctx,
      midiToFreq(m),
      t0 + endAt + i * 0.042,
      1.65,
      i === 6 ? 0.09 : 0.055,
    )
  })
  const endTid = window.setTimeout(() => {
    if (gen !== playbackGeneration) return
    lastNote.value = '春日影 · Badd9'
    if (onStep) onStep('B')
  }, Math.round(endAt * 1000))
  activeTimers.push(endTid)

  const doneTid = window.setTimeout(() => {
    if (gen === playbackGeneration) {
      playingTrack.value = null
      activeGains.length = 0
      activeTimers.length = 0
    }
  }, Math.round((endAt + 2.0) * 1000))
  activeTimers.push(doneTid)
  return true
}

export function playHaruhikageSnippet(onStep?: (note: string) => void): boolean {
  if (playingTrack.value === 'haruhikage') {
    stopSakikoAudio()
    return false
  }
  stopSakikoAudio()
  const gen = playbackGeneration
  playingTrack.value = 'haruhikage'

  if (customAudioName.value) {
    lastNote.value = `原曲 · ${customAudioName.value}`
    let fellBack = false
    const fallbackToSynth = () => {
      if (fellBack || gen !== playbackGeneration) return
      fellBack = true
      if (activeHtmlAudio) {
        try {
          activeHtmlAudio.pause()
        } catch {
          /* 忽略 */
        }
        activeHtmlAudio = null
      }
      if (activeObjectUrl) {
        try {
          URL.revokeObjectURL(activeObjectUrl)
        } catch {
          /* 忽略 */
        }
        activeObjectUrl = ''
      }
      playHaruhikageSynth(onStep)
    }
    getAudioBlob()
      .then(blob => {
        if (gen !== playbackGeneration) return
        if (!blob) {
          fallbackToSynth()
          return
        }
        const url = URL.createObjectURL(blob)
        activeObjectUrl = url
        const el = new Audio(url)
        el.volume = 0.85
        activeHtmlAudio = el
        el.onended = () => {
          if (gen === playbackGeneration) stopSakikoAudio()
        }
        el.onerror = fallbackToSynth
        el.play().catch(fallbackToSynth)
      })
      .catch(fallbackToSynth)
    return true
  }

  return playHaruhikageSynth(onStep)
}

export async function saveCustomHaruhikageAudio(file: File): Promise<boolean> {
  try {
    await putAudioBlob(file)
    customAudioName.value = file.name
    try {
      localStorage.setItem(AUDIO_META_KEY, file.name)
    } catch {
      /* 忽略 */
    }
    return true
  } catch {
    return false
  }
}

export async function clearCustomHaruhikageAudio(): Promise<void> {
  if (playingTrack.value === 'haruhikage') stopSakikoAudio()
  await deleteAudioBlob()
  customAudioName.value = ''
  try {
    localStorage.removeItem(AUDIO_META_KEY)
  } catch {
    /* 忽略 */
  }
}

export function useSakikoTheme() {
  const currentQuote = computed(() => {
    const list = themeMode.value === 'night' ? QUOTES_NIGHT : QUOTES_DAY
    return list[quoteIndex.value % list.length]
  })

  function setThemeMode(mode: ThemeMode) {
    themeMode.value = mode
    try {
      localStorage.setItem(THEME_KEY, mode)
    } catch {
      /* 忽略 */
    }
    applySakikoDocumentAttrs()
  }

  function toggleTheme() {
    setThemeMode(themeMode.value === 'night' ? 'light' : 'night')
  }

  function setDensity(density: SakikoDensity) {
    sakikoDensity.value = density
    try {
      localStorage.setItem(DENSITY_KEY, density)
    } catch {
      /* 忽略 */
    }
    applySakikoDocumentAttrs()
  }

  function toggleDensity() {
    setDensity(sakikoDensity.value === 'rich' ? 'refined' : 'rich')
  }

  function nextQuote() {
    quoteIndex.value += 1
  }

  function saveCustomVisual(patch: Partial<CustomVisualConfig>): boolean {
    const next = { ...customVisual.value, ...patch }
    try {
      localStorage.setItem(VISUAL_KEY, JSON.stringify(next))
      customVisual.value = next
      return true
    } catch {
      return false
    }
  }

  function clearCustomVisual() {
    customVisual.value = { ...DEFAULT_VISUAL }
    try {
      localStorage.removeItem(VISUAL_KEY)
    } catch {
      /* 忽略 */
    }
  }

  return {
    themeMode,
    sakikoDensity,
    customVisual,
    customAudioName,
    playingTrack,
    currentQuote,
    lastNote,
    setThemeMode,
    toggleTheme,
    setDensity,
    toggleDensity,
    nextQuote,
    saveCustomVisual,
    clearCustomVisual,
    saveCustomHaruhikageAudio,
    clearCustomHaruhikageAudio,
    playPianoNote,
    playMoonlightArpeggio,
    playHaruhikageSnippet,
    stopSakikoAudio,
  }
}
