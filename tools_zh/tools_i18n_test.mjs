/**
 * 离线验证汉化层：不依赖浏览器，用最小 DOM 桩跑 translateString / walk。
 * 运行：node tools_i18n_test.mjs
 */
import { readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { dirname, join } from 'node:path'

const here = dirname(fileURLToPath(import.meta.url))
const proj = join(here, '..')
const dictSrc = readFileSync(
  join(proj, 'platform/frontend/src/i18n/dict.js'), 'utf8')

const body = dictSrc.split('export const zhCN = ')[1].replace(/;\s*$/, '')
const zhCN = JSON.parse(body)

/* ---- 与 runtime.js 保持一致的最小实现（仅用于验证词典与匹配策略） ---- */

const exact = new Map(Object.entries(zhCN))
const normalized = new Map(
  Object.entries(zhCN).map(([k, v]) => [
    k.replace(/\s+/g, ' ').replace(/[\u2018\u2019]/g, "'").replace(/[\u201c\u201d]/g, '"').trim().toLowerCase(),
    v,
  ])
)

const PLACEHOLDER_RE = /\{[a-zA-Z0-9_]+\}|%[sd]|%\([a-zA-Z0-9_]+\)s/g

function escapeRe(s) {
  return s.replace(/[.*+?^${}()|[\]\\]/g, '\\$&')
}

const patterns = []
for (const [src, dst] of Object.entries(zhCN)) {
  if (!PLACEHOLDER_RE.test(src)) continue
  PLACEHOLDER_RE.lastIndex = 0
  let rx = ''
  let last = 0
  for (const m of src.matchAll(PLACEHOLDER_RE)) {
    rx += escapeRe(src.slice(last, m.index))
    rx += '(.+?)'
    last = m.index + m[0].length
  }
  rx += escapeRe(src.slice(last))
  patterns.push({ re: new RegExp('^' + rx + '$'), tpl: dst })
}
patterns.sort((a, b) => b.re.source.length - a.re.source.length)

function looksLikeCode(s) {
  if (!s) return true
  if (!/[A-Za-z]{2,}/.test(s)) return true
  if (/^(https?:\/\/|\/|\.\/|#|\$|~\/)/.test(s)) return true
  if (/[{}<>]|=>|::|\|\||&&/.test(s) && !/\s/.test(s)) return true
  if (/^[a-z0-9_.-]+\.(js|vue|py|sh|json|yml|yaml|png|svg|css|html|conf|md)$/i.test(s)) return true
  if (/^[\w.-]+@[\w.-]+$/.test(s)) return true
  return false
}

function translateString(input) {
  if (!input) return null
  const trimmed = input.trim()
  if (!trimmed || looksLikeCode(trimmed)) return null
  if (exact.has(trimmed)) return exact.get(trimmed)
  const nk = trimmed.replace(/\s+/g, ' ').trim().toLowerCase()
  if (normalized.has(nk)) return normalized.get(nk)
  for (const p of patterns) {
    const m = trimmed.match(p.re)
    if (!m) continue
    let i = 1
    return p.tpl.replace(PLACEHOLDER_RE, () => m[i++] ?? '')
  }
  return null
}

/* ------------------------------- 断言 ------------------------------- */

const cases = [
  ['Sign In', '登录'],
  ['Welcome back', '欢迎回来'],
  ['Dashboard', '仪表板'],
  ['Change Password', '修改密码'],
  ['Submit Flag', '提交 Flag'],
  ['Pending Review', '待处理审核'],
  ['Enter your username', '请输入用户名'],
]

let pass = 0
let fail = 0
const failures = []

console.log('=== 词典覆盖抽样 ===')
for (const [en, expectZh] of cases) {
  const got = translateString(en)
  const ok = got && /[\u4e00-\u9fff]/.test(got)
  if (ok) {
    pass++
    console.log(`  PASS  ${JSON.stringify(en)} -> ${JSON.stringify(got)}`)
  } else {
    fail++
    failures.push([en, got])
    console.log(`  MISS  ${JSON.stringify(en)} -> ${JSON.stringify(got)}`)
  }
}

// 代码必须原样放过
console.log('\n=== 代码不应被翻译 ===')
const codeSamples = [
  'nmap -sV 10.10.14.0/24',
  'http://example.com/path',
  '/etc/passwd',
  'app.py',
  '10.0.0.1',
  'user@example.com',
]
for (const s of codeSamples) {
  const got = translateString(s)
  if (got === null || got === s) {
    pass++
    console.log(`  PASS  ${JSON.stringify(s)} left as-is`)
  } else {
    fail++
    failures.push([s, got])
    console.log(`  FAIL  ${JSON.stringify(s)} -> ${JSON.stringify(got)}`)
  }
}

// 全部词条：值必须含中文（除白名单）
console.log('\n=== 全量校验 ===')
const KEEP_AS_IS = new Set([
  'ATT&CK for ICS', 'Docker Compose', 'Docker Compose YAML', 'Mac App Store',
  'RTNETLINK answers: Operation not permitted', 'ocr init --user new',
  'ocr ~ setup', 'llm.form.label =', 'llm.msg =',
  // Flag 是 CTF 通行术语，保留原文
  'Flag', 'Flags',
  // shell 命令与路径：翻译反而错误
  'root@ocr ~', 'sudo wg show', 'sudo wg-quick down ocr-vpn',
  'sudo wg-quick up ocr-vpn', 'wiki/range/ /CH.../page/',
  '[#] ip link add ocr-vpn type wireguard [#] /bin/bash -c \'...\' '
  + '[#] wg setconf ocr-vpn /dev/fd/63 [#] ip -4 address add 10.0.0.X/24 '
  + 'dev ocr-vpn [#] ip link set mtu ... up dev ocr-vpn '
  + '[#] ip -4 route add 10.100.0.0/16 dev ocr-vpn',
])
let noCjk = []
for (const [k, v] of Object.entries(zhCN)) {
  if (KEEP_AS_IS.has(k)) continue
  if (!/[\u4e00-\u9fff]/.test(v)) noCjk.push([k, v])
}
console.log(`  无中文的条目（白名单外）：${noCjk.length}`)
for (const [k, v] of noCjk.slice(0, 20)) console.log(`    ${JSON.stringify(k)} -> ${JSON.stringify(v)}`)
if (noCjk.length === 0) pass++
else { fail += noCjk.length; failures.push(...noCjk) }

// 占位符完整性
console.log('\n=== 占位符完整性 ===')
const PH = /\{[a-zA-Z0-9_]+\}|%[sd]|%\([a-zA-Z0-9_]+\)s/g
let phBad = []
for (const [k, v] of Object.entries(zhCN)) {
  const a = (k.match(PH) || []).length
  const b = (v.match(PH) || []).length
  if (a !== b) phBad.push([k, v, a, b])
}
console.log(`  占位符数量不一致：${phBad.length}`)
for (const [k, v, a, b] of phBad.slice(0, 15)) {
  console.log(`    ${JSON.stringify(k)} (${a}) -> ${JSON.stringify(v)} (${b})`)
}

console.log(`\n结果：pass=${pass} fail=${fail} 词条数=${Object.keys(zhCN).length}`)
process.exit(fail === 0 ? 0 : 1)
