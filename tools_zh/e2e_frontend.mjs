/**
 * 绔埌绔獙璇侊細鍦?jsdom 閲岀湡瀹炲姞杞?runtime.js + dict.js锛岀‘璁?DOM 琚眽鍖栥€? * 璇█鍒囨崲鍙敤銆佷唬鐮佸潡涓嶈璇瘧銆? *
 * 杩愯锛堝湪 platform/frontend 鐩綍涓嬶級锛歯ode tools_i18n_e2e.mjs
 */
import { JSDOM } from 'jsdom'
import { readFileSync, mkdirSync, writeFileSync, rmSync } from 'node:fs'
import { fileURLToPath, pathToFileURL } from 'node:url'
import { dirname, join } from 'node:path'

const here = join(dirname(fileURLToPath(import.meta.url)), '..', 'platform', 'frontend')

const HTML = [
  '<!DOCTYPE html><html lang="en"><head><title>t</title></head><body>',
  '<div id="app">',
  '<h1 class="brand-title">OpenCyberRange</h1>',
  '<p class="brand-subtitle">Welcome back</p>',
  '<p class="form-subtext">Sign in to continue your training</p>',
  '<form>',
  '<label for="username" class="form-label">Username</label>',
  '<input id="username" placeholder="Enter your username" />',
  '<label for="password" class="form-label">Password</label>',
  '<input id="password" placeholder="Enter your password" />',
  '<button type="submit" title="Sign In">Sign In</button>',
  '</form>',
  '<p class="register-text">Don\'t have an account? <a href="/register">Register here</a></p>',
  '<nav class="sidebar"><a>Dashboard</a><a>Exercises</a><a>Labs</a><a>Tracks</a>',
  '<a>Courses</a><a>Scoreboard</a><a>Settings</a><button>Sign Out</button></nav>',
  '<section class="hint-panel"><h2>Hints</h2><p>Submit Flag</p><p>Pending Review</p></section>',
  '<pre><code>nmap -sV 10.10.14.0/24</code></pre>',
  '<code class="inline">/etc/passwd</code>',
  '<p class="ip">10.0.0.1</p>',
  '<span data-no-i18n>Custom Name Keep Me</span>',
  '</div></body></html>',
].join('\n')

const dom = new JSDOM(HTML, {
  url: 'https://localhost/',
  runScripts: 'outside-only',
  pretendToBeVisual: true,
})

const { window } = dom
globalThis.window = window
globalThis.document = window.document
globalThis.localStorage = window.localStorage
globalThis.NodeFilter = window.NodeFilter
globalThis.MutationObserver = window.MutationObserver
globalThis.Node = window.Node
globalThis.HTMLElement = window.HTMLElement

const runtimeSrc = readFileSync(join(here, 'src/i18n/runtime.js'), 'utf8')
const dictSrc = readFileSync(join(here, 'src/i18n/dict.js'), 'utf8')

const tmpDir = join(here, '.tmp_e2e')
mkdirSync(tmpDir, { recursive: true })
writeFileSync(join(tmpDir, 'dict.mjs'), dictSrc)
writeFileSync(
  join(tmpDir, 'runtime.mjs'),
  runtimeSrc.replace("from './dict.js'", "from './dict.mjs'"),
)

const { bootstrap, getLocale, setLocale, translateString } =
  await import(pathToFileURL(join(tmpDir, 'runtime.mjs')).href)

let pass = 0
let fail = 0
const fails = []
function check(name, cond, detail = '') {
  if (cond) {
    pass++
    console.log(`  PASS  ${name}`)
  } else {
    fail++
    fails.push(name)
    console.log(`  FAIL  ${name} ${detail}`)
  }
}

const q = (sel) => window.document.querySelector(sel)?.textContent?.trim()
const bodyText = () => window.document.body.textContent

console.log('=== 1. 榛樿璇█搴斾负涓枃 ===')
const loc = bootstrap()
check('bootstrap 杩斿洖 zh-CN', loc === 'zh-CN', `got ${loc}`)
check('html lang=zh-CN', window.document.documentElement.lang === 'zh-CN',
  window.document.documentElement.lang)

console.log('\n=== 2. DOM 鏂囨湰鑺傜偣姹夊寲 ===')
check('brand-subtitle', q('.brand-subtitle') === '娆㈣繋鍥炴潵', q('.brand-subtitle'))
check('form-subtext 鍚腑鏂?, /[\u4e00-\u9fff]/.test(q('.form-subtext') || ''), q('.form-subtext'))
check('nav Dashboard', /浠〃鏉?.test(bodyText()))
check('nav Exercises', /缁冧範/.test(bodyText()))
check('nav Scoreboard', /鎺掕姒?.test(bodyText()))
check('Sign Out 宸茶瘧', /閫€鍑虹櫥褰?.test(bodyText()))
check('Submit Flag 宸茶瘧', /鎻愪氦/.test(q('.hint-panel') || ''), q('.hint-panel'))

console.log('\n=== 3. 灞炴€ф眽鍖?===')
const u = window.document.querySelector('#username')
check('placeholder 姹夊寲', /[\u4e00-\u9fff]/.test(u.getAttribute('placeholder') || ''),
  u.getAttribute('placeholder'))
check('title 姹夊寲', /[\u4e00-\u9fff]/.test(
  window.document.querySelector('button[type=submit]').getAttribute('title') || ''))

console.log('\n=== 4. 浠ｇ爜/璺緞蹇呴』鍘熸牱淇濈暀 ===')
check('pre>code 鏈缈昏瘧', q('pre code') === 'nmap -sV 10.10.14.0/24', q('pre code'))
check('inline code 鏈缈昏瘧', q('code.inline') === '/etc/passwd', q('code.inline'))
check('IP 鏈缈昏瘧', q('.ip') === '10.0.0.1', q('.ip'))
check('data-no-i18n 淇濇寔鍘熸枃', q('[data-no-i18n]') === 'Custom Name Keep Me',
  q('[data-no-i18n]'))

console.log('\n=== 5. 鍒囧洖鑻辨枃鍙繕鍘?===')
setLocale('en')
check('locale=en', getLocale() === 'en', getLocale())
check('brand-subtitle 杩樺師鑻辨枃', q('.brand-subtitle') === 'Welcome back', q('.brand-subtitle'))
check('html lang=en', window.document.documentElement.lang === 'en')

console.log('\n=== 6. 鍒囧洖涓枃 ===')
setLocale('zh-CN')
check('brand-subtitle 鍐嶆姹夊寲', q('.brand-subtitle') === '娆㈣繋鍥炴潵', q('.brand-subtitle'))

console.log('\n=== 7. 缈昏瘧鍑芥暟杈圭晫 ===')
check('绌轰覆杩斿洖 null', translateString('') === null)
check('鍛戒护涓嶈繃璇?,
  translateString('sudo wg show') === null || translateString('sudo wg show') === 'sudo wg show')
check('URL 涓嶈繃璇?, translateString('https://x.test/a') === null)
check('甯︽暟瀛楃殑鐣岄潰鏂囨鍙瘧',
  /[\u4e00-\u9fff]/.test(translateString('Delete Level') || ''),
  translateString('Delete Level'))

rmSync(tmpDir, { recursive: true, force: true })

console.log(`\n缁撴灉锛歱ass=${pass} fail=${fail}`)
if (fail) {
  console.log('澶辫触椤癸細' + fails.join(', '))
  process.exit(1)
}

