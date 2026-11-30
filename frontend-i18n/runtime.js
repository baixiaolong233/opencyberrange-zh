/**
 * OpenCyberRange 中文语言包运行时
 * ---------------------------------------------------------------------------
 * 平台前端没有 i18n 层，全部文案硬编码在 .vue 模板与脚本里。这里提供一个
 * 非侵入式汉化层：
 *
 *   1. 词典查表（精确 → 归一化 → 占位符模式 → 词元兜底）
 *   2. DOM 翻译：文本节点 + 可见属性（placeholder/title/aria-label…）
 *   3. MutationObserver：路由切换、异步渲染后自动补译
 *   4. 语言切换：localStorage 持久化，zh-CN（默认）/ en 可切回
 *
 * 不改动任何业务组件，与上游保持可合并。
 */
import { zhCN } from './dict.js'

const STORAGE_KEY = 'ocr.locale'
const SOURCE_LOCALE = 'en'
const TARGET_LOCALE = 'zh-CN'

const SKIP_TAGS = new Set([
  'SCRIPT', 'STYLE', 'NOSCRIPT', 'CODE', 'PRE', 'KBD', 'SAMP', 'TEXTAREA',
  'SVG', 'PATH', 'CIRCLE', 'LINE', 'RECT', 'POLYGON', 'POLYLINE', 'G', 'DEFS',
])

const COPY_ATTRS = [
  'placeholder', 'title', 'aria-label', 'alt', 'label',
  'data-tooltip', 'data-title',
]

/* ------------------------------------------------------------------ */
/* 索引                                                                */
/* ------------------------------------------------------------------ */

const exact = new Map()        // 原文 → 译文
const normalized = new Map()   // 归一化原文 → 译文
const patterns = []            // {re, slots, tpl}

const PLACEHOLDER_RE = /\{[a-zA-Z0-9_]+\}|%[sd]|%\([a-zA-Z0-9_]+\)s/g

function normalizeKey(s) {
  return s
    .replace(/\s+/g, ' ')
    .replace(/[\u2018\u2019]/g, "'")
    .replace(/[\u201c\u201d]/g, '"')
    .trim()
    .toLowerCase()
}

function escapeRe(s) {
  return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
}

/** 明显是代码/路径/命令的字符串不翻译 */
function looksLikeCode(s) {
  if (!s) return true
  if (!/[A-Za-z]{2,}/.test(s)) return true
  if (/^(https?:\/\/|\/|\.\/|#|\$|~\/)/.test(s)) return true
  if (/[{}<>]|=>|::|\|\||&&/.test(s) && !/\s/.test(s)) return true
  if (/^[a-z0-9_.-]+\.(js|vue|py|sh|json|yml|yaml|png|svg|css|html|conf|md)$/i.test(s)) return true
  if (/^[\w.-]+@[\w.-]+$/.test(s)) return true
  if (/^\d+(\.\d+)?(px|em|rem|%|s|ms)$/.test(s)) return true
  return false
}

function compilePattern(src, dst) {
  const slots = []
  let rx = ''
  let last = 0
  for (const m of src.matchAll(PLACEHOLDER_RE)) {
    rx += escapeRe(src.slice(last, m.index))
    slots.push(m[0])
    rx += '(.+?)'
    last = m.index + m[0].length
  }
  rx += escapeRe(src.slice(last))
  if (!slots.length) return null
  return { re: new RegExp('^' + rx + '$'), slots, tpl: dst }
}

/* ------------------------------------------------------------------ */
/* 词元兜底                                                            */
/* ------------------------------------------------------------------ */

const TERMS = [
  [/\bDashboard\b/g, '仪表板'],
  [/\bExercises\b/g, '练习'],
  [/\bExercise\b/g, '练习'],
  [/\bLabs\b/g, '实验'],
  [/\bLab\b/g, '实验'],
  [/\bTracks\b/g, '赛道'],
  [/\bTrack\b/g, '赛道'],
  [/\bLevels\b/g, '关卡'],
  [/\bLevel\b/g, '关卡'],
  [/\bCourses\b/g, '课程'],
  [/\bCourse\b/g, '课程'],
  [/\bInstructor\b/g, '教师'],
  [/\bStudents\b/g, '学生'],
  [/\bStudent\b/g, '学生'],
  [/\bAdmin\b/g, '管理员'],
  [/\bHints\b/g, '提示'],
  [/\bHint\b/g, '提示'],
  [/\bScoreboard\b/g, '排行榜'],
  [/\bAchievements\b/g, '成就'],
  [/\bBadges\b/g, '徽章'],
  [/\bSettings\b/g, '设置'],
  [/\bProfile\b/g, '个人资料'],
  [/\bUsername\b/g, '用户名'],
  [/\bPassword\b/g, '密码'],
  [/\bEmail\b/g, '邮箱'],
  [/\bSearch\b/g, '搜索'],
  [/\bSave\b/g, '保存'],
  [/\bCancel\b/g, '取消'],
  [/\bDelete\b/g, '删除'],
  [/\bEdit\b/g, '编辑'],
  [/\bCreate\b/g, '创建'],
  [/\bAdd\b/g, '添加'],
  [/\bRemove\b/g, '移除'],
  [/\bSubmit\b/g, '提交'],
  [/\bClose\b/g, '关闭'],
  [/\bBack\b/g, '返回'],
  [/\bNext\b/g, '下一步'],
  [/\bPrevious\b/g, '上一步'],
  [/\bContinue\b/g, '继续'],
  [/\bLoading\b/g, '加载中'],
  [/\bRefresh\b/g, '刷新'],
  [/\bStatus\b/g, '状态'],
  [/\bActions\b/g, '操作'],
  [/\bAction\b/g, '操作'],
  [/\bDescription\b/g, '描述'],
  [/\bName\b/g, '名称'],
  [/\bDate\b/g, '日期'],
  [/\bTime\b/g, '时间'],
  [/\bEnabled\b/g, '已启用'],
  [/\bDisabled\b/g, '已禁用'],
  [/\bActive\b/g, '进行中'],
  [/\bCompleted\b/g, '已完成'],
  [/\bPending\b/g, '待处理'],
  [/\bApproved\b/g, '已批准'],
  [/\bRejected\b/g, '已拒绝'],
]

function termFallback(s) {
  let out = s
  let hit = false
  for (const [re, zh] of TERMS) {
    re.lastIndex = 0
    if (re.test(out)) {
      re.lastIndex = 0
      out = out.replace(re, zh)
      hit = true
    }
  }
  return hit ? out : null
}

/* ------------------------------------------------------------------ */
/* 初始化                                                              */
/* ------------------------------------------------------------------ */

let ready = false

export function initDictionary(extra) {
  if (extra && typeof extra === 'object') Object.assign(zhCN, extra)
  if (ready) return
  for (const [src, dst] of Object.entries(zhCN)) {
    if (!src || typeof dst !== 'string' || !dst) continue
    exact.set(src, dst)
    normalized.set(normalizeKey(src), dst)
    const pat = compilePattern(src, dst)
    if (pat) patterns.push(pat)
  }
  // 长模式优先，避免短串先抢
  patterns.sort((a, b) => b.re.source.length - a.re.source.length)
  ready = true
}

/** 翻译单条字符串；无译文返回 null */
export function translateString(input) {
  if (!input) return null
  const raw = input
  const trimmed = raw.trim()
  if (!trimmed || looksLikeCode(trimmed)) return null

  // 1. 精确
  let hit = exact.get(trimmed)
  if (hit) return preserveSpace(raw, hit)

  // 2. 归一化
  hit = normalized.get(normalizeKey(trimmed))
  if (hit) return preserveSpace(raw, hit)

  // 3. 占位符模式
  for (const p of patterns) {
    const m = trimmed.match(p.re)
    if (!m) continue
    let i = 1
    const filled = p.tpl.replace(PLACEHOLDER_RE, () => m[i++] ?? '')
    return preserveSpace(raw, filled)
  }

  // 4. 词元兜底
  const fb = termFallback(trimmed)
  if (fb) return preserveSpace(raw, fb)

  return null
}

function preserveSpace(raw, translated) {
  const lead = raw.match(/^\s*/)[0]
  const trail = raw.match(/\s*$/)[0]
  return lead + translated + trail
}

/* ------------------------------------------------------------------ */
/* DOM 翻译                                                            */
/* ------------------------------------------------------------------ */

let enabled = true

function shouldSkip(el) {
  for (let n = el; n && n.nodeType === 1; n = n.parentElement) {
    if (SKIP_TAGS.has(n.tagName)) return true
    if (n.hasAttribute && n.hasAttribute('data-no-i18n')) return true
    if (n.isContentEditable) return true
  }
  return false
}

function translateTextNode(node) {
  const raw = node.nodeValue
  if (!raw || !/[A-Za-z]{2,}/.test(raw)) return
  const parent = node.parentElement
  if (!parent) return
  if (parent.closest && parent.closest('[data-no-i18n]')) return
  if (shouldSkip(parent)) return

  if (!node.__ocrOrig) node.__ocrOrig = raw
  const zh = translateString(raw)
  if (zh != null && zh !== raw) node.nodeValue = zh
}

function translateAttributes(el) {
  if (!el.getAttribute) return
  if (el.closest && el.closest('[data-no-i18n]')) return
  if (shouldSkip(el)) return
  for (const attr of COPY_ATTRS) {
    if (!el.hasAttribute(attr)) continue
    const val = el.getAttribute(attr)
    if (!val || !/[A-Za-z]{2,}/.test(val)) continue
    const zh = translateString(val)
    if (zh != null && zh !== val) {
      if (!el.__ocrAttrOrig) el.__ocrAttrOrig = {}
      if (!(attr in el.__ocrAttrOrig)) el.__ocrAttrOrig[attr] = val
      el.setAttribute(attr, zh)
    }
  }
}

function walk(root) {
  if (!root) return
  if (root.nodeType === 3) {
    translateTextNode(root)
    return
  }
  if (root.nodeType !== 1 && root.nodeType !== 11) return

  if (root.nodeType === 1) translateAttributes(root)

  const walker = document.createTreeWalker(
    root,
    NodeFilter.SHOW_TEXT | NodeFilter.SHOW_ELEMENT,
    {
      acceptNode(n) {
        if (n.nodeType === 1 && SKIP_TAGS.has(n.tagName)) return NodeFilter.FILTER_REJECT
        if (n.nodeType === 1 && n.hasAttribute('data-no-i18n')) return NodeFilter.FILTER_REJECT
        return NodeFilter.FILTER_ACCEPT
      },
    }
  )
  let n
  while ((n = walker.nextNode())) {
    if (n.nodeType === 3) translateTextNode(n)
    else translateAttributes(n)
  }
}

let observer = null

function startObserver() {
  if (observer) return
  observer = new MutationObserver((records) => {
    if (!enabled) return
    for (const r of records) {
      if (r.type === 'childList') {
        for (const n of r.addedNodes) walk(n)
      } else if (r.type === 'characterData') {
        translateTextNode(r.target)
      } else if (r.type === 'attributes') {
        translateAttributes(r.target)
      }
    }
  })
  observer.observe(document.documentElement, {
    childList: true,
    subtree: true,
    characterData: true,
    attributes: true,
    attributeFilter: COPY_ATTRS,
  })
}

/* ------------------------------------------------------------------ */
/* 语言状态                                                            */
/* ------------------------------------------------------------------ */

const listeners = new Set()

export function getLocale() {
  const saved = localStorage.getItem(STORAGE_KEY)
  return saved === SOURCE_LOCALE ? SOURCE_LOCALE : TARGET_LOCALE
}

export function onLocaleChange(fn) {
  listeners.add(fn)
  return () => listeners.delete(fn)
}

function setDocLang(locale) {
  document.documentElement.lang = locale === SOURCE_LOCALE ? 'en' : 'zh-CN'
  document.documentElement.setAttribute('data-ocr-locale', locale)
}

function restoreOriginal() {
  const walker = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT, null)
  let n
  while ((n = walker.nextNode())) {
    if (n.__ocrOrig) n.nodeValue = n.__ocrOrig
  }
  for (const el of document.querySelectorAll('*')) {
    if (!el.__ocrAttrOrig) continue
    for (const [k, v] of Object.entries(el.__ocrAttrOrig)) el.setAttribute(k, v)
  }
}

export function setLocale(locale) {
  const next = locale === SOURCE_LOCALE ? SOURCE_LOCALE : TARGET_LOCALE
  localStorage.setItem(STORAGE_KEY, next)
  setDocLang(next)
  if (next === SOURCE_LOCALE) {
    enabled = false
    restoreOriginal()
  } else {
    enabled = true
    walk(document.body)
  }
  for (const fn of listeners) fn(next)
  return next
}

export function toggleLocale() {
  return setLocale(getLocale() === TARGET_LOCALE ? SOURCE_LOCALE : TARGET_LOCALE)
}

export function bootstrap() {
  initDictionary()
  const locale = getLocale()
  setDocLang(locale)
  if (locale === TARGET_LOCALE) {
    enabled = true
    const run = () => {
      walk(document.body)
      startObserver()
    }
    if (document.readyState === 'loading') {
      document.addEventListener('DOMContentLoaded', run, { once: true })
    } else {
      run()
    }
  } else {
    enabled = false
  }
  return locale
}
