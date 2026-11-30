/**
 * 端到端验证：在 jsdom 里真实加载 runtime.js + dict.js，确认 DOM 被汉化、
 * 语言切换可用、代码块不被误译。
 *
 * 运行：node tools_i18n_e2e.mjs
 */
import { JSDOM } from 'jsdom'
import { readFileSync } from 'node:fs'
import { fileURLToPath } from 'node:url'
import { dirname, join } from 'node:path'

const here = dirname(fileURLToPath(import.meta.url))
const fe = join(here, 'platform/frontend')

// 用真实的 login 页面骨架做样本（含文案、placeholder、代码块）
const html = `<!DOCTYPE html><html lang="en"><head><title>t</title></head><body>
  <div id="app">
    <h1 class="brand-title">OpenCyberRange</h1>
    <p class="brand-subtitle">Welcome back</p>
    <p class="form-subtext">Sign in to continue your training</p>
    <form>
      <label for="username" class="form-label">Username</label>
      <input id="username" placeholder="Enter your username" />
      <label for="password" class="form-label">Password</label>
      <input id="password" placeholder="Enter your password" />
      <button type="submit" title="Sign In">Sign In</button>
    </form>
    <p class="register-text">Don't have an account? <a href="/register">Register here</a></p>

    <nav class="sidebar">
      <a>Dashboard</a><a>Exercises</a><a>Labs</a><a>Tracks</a>
      <a>Courses</a><a>Scoreboard</a><a>Settings</a>
      <button>Sign Out</button>
    </nav>

    <section class="hint-panel">
      <h2>Hints</h2>
      <p>Submit Flag</p>
      <p>Pending Review</p>
    </section>

    <!-- 以下必须原样保留 -->
    <pre><code>nmap -sV 10.10.14.0/24</code></pre>
    <code class="inline">/etc/passwd</code>
    <p class="ip">10.0.0.1</p>
    <span data-no-i18n>Custom Name Keep Me</span>
  </div>
</body></html>`

const dom = new JSDOM(html, {
  url: 'https://localhost/',
  runScripts: 'outside-only',
  pretendToBeVisual: true,
})

// 把 jsdom 的全局对象暴露给模块作用域
const { window } = dom
globalThis.window = window
globalThis.document = window.document
globalThis.localStorage = window.localStorage
globalThis.NodeFilter = window.NodeFilter
globalThis.MutationObserver = window.MutationObserver
globalThis.Node = window.Node
globalThis.HTMLElement = window.HTMLElement

// 把 ESM 源码转成可直接 import 的临时模块（替换 import 路径为相对真实文件）
const runtimeSrc = readFileSync(join(fe, 'src/i18n/runtime.js'), 'utf8')
const dictSrc = readFileSync(join(fe, 'src/i18n/dict.js'), 'utf8')

const tmpDir = join(here, '.tmp_e2e')
const { mkdirSync, writeFileSync, rmSync } = await import('node:fs')
mkdirSync(tmpDir, { recursive: true })
writeFileSync(join(tmpDir, 'dict.mjs'), dictSrc)
writeFileSync(
  join(tmpDir, 'runtime.mjs'),
  runtimeSrc.replace("from './dict.js'", "from './dict.mjs'"),
)

const { bootstrap, getLocale, setLocale, toggleLocale, translateString } =
  await import(join(tmpDir, 'runtime.mjs'))

let pass = 0, fail = 0
const fails = []
function check(name, cond, detail = '') {
  if (cond) { pass++; console.log(`  PASS  ${name}`) }
  else { fail++; fails.push(name); console.log(`  FAIL  ${name} ${detail}`) }
}

console.log('=== 1. 默认语言应为中文 ===')
const loc = bootstrap()
check('bootstrap 返回 zh-CN', loc === 'zh-CN', `got ${loc}`)
check('html lang=zh-CN', window.document.documentElement.lang === 'zh-CN',
  window.document.documentElement.lang)

console.log('\n=== 2. DOM 文本节点汉化 ===')
const q = (sel) => window.document.querySelector(sel)?.textContent?.trim()
check('brand-subtitle', q('.brand-subtitle') === '欢迎回来', q('.brand-subtitle'))
check('form-subtext 含中文', /[\u4e00-\u9fff]/.test(q('.form-subtext') || ''), q('.form-subtext'))
check('nav Dashboard', /仪表板/.test(window.document.body.textContent), '')
check('nav Exercises', /练习/.test(window.document.body.textContent), '')
check('nav Scoreboard', /排行榜/.test(window.document.body.textContent), '')
check('Sign Out 已译', /退出登录/.test(window.document.body.textContent), '')
check('Submit Flag 已译', /提交/.test(q('.hint-panel') || ''), q('.hint-panel'))

console.log('\n=== 3. 属性汉化 ===')
const u = window.document.querySelector('#username')
check('placeholder 汉化', /[\u4e00-\u9fff]/.test(u.getAttribute('placeholder') || ''),
  u.getAttribute('placeholder'))
check('title 汉化', /[\u4e00-\u9fff]/.test(
  window.document.querySelector('button[type=submit]').getAttribute('title') || ''), '')

console.log('\n=== 4. 代码/路径必须原样保留 ===')
check('pre>code 未被翻译',
  q('pre code') === 'nmap -sV 10.10.14.0/24', q('pre code'))
check('inline code 未被翻译',
  q('code.inline') === '/etc/passwd', q('code.inline'))
check('IP 未被翻译', q('.ip') === '10.0.0.1', q('.ip'))
check('data-no-i18n 保持原文',
  q('[data-no-i18n]') === 'Custom Name Keep Me', q('[data-no-i18n]'))

console.log('\n=== 5. 切回英文可还原 ===')
setLocale('en')
check('locale=en', getLocale() === 'en', getLocale())
check('brand-subtitle 还原英文',
  q('.brand-subtitle') === 'Welcome back', q('.brand-subtitle'))
check('html lang=en', window.document.documentElement.lang === 'en', '')

console.log('\n=== 6. 切回中文 ===')
setLocale('zh-CN')
check('brand-subtitle 再次汉化',
  q('.brand-subtitle') === '欢迎回来', q('.brand-subtitle'))

console.log('\n=== 7. 翻译函数边界 ===')
check('空串返回 null', translateString('') === null, '')
check('命令不过译', translateString('sudo wg show') === null || translateString('sudo wg show') === 'sudo wg show', '')
check('URL 不过译', translateString('https://x.test/a') === null, '')
check('占位符模式可用', /[\u4e00-\u9fff]/.test(translateString('Delete Level') || ''), translateString('Delete Level'))

rmSync(tmpDir, { recursive: true, force: true })

console.log(`\n结果：pass=${pass} fail=${fail}`)
if (fail) { console.log('失败项：', fails.join(', ')); process.exit(1) }
