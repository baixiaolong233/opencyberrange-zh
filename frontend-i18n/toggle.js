/**
 * 在页面右下角注入语言切换按钮（与主题切换按钮并排）。
 * 纯 DOM 实现，不进入 Vue 组件树，避免与上游组件冲突。
 */
import { getLocale, toggleLocale, onLocaleChange } from './runtime.js'

const BTN_ID = 'ocr-locale-toggle'

const STYLE = `
#${BTN_ID} {
  position: fixed;
  top: 18px;
  right: 68px;
  z-index: 9998;
  display: inline-flex;
  align-items: center;
  gap: 6px;
  height: 34px;
  padding: 0 12px;
  border-radius: 8px;
  border: 1px solid var(--border-color, rgba(148,163,184,.35));
  background: var(--card-bg, rgba(17,24,39,.72));
  color: var(--text-primary, #e5e7eb);
  font-size: 13px;
  font-weight: 600;
  line-height: 1;
  cursor: pointer;
  backdrop-filter: blur(6px);
  transition: background .15s ease, border-color .15s ease, transform .1s ease;
}
#${BTN_ID}:hover {
  border-color: var(--accent, #38bdf8);
  background: var(--card-bg-hover, rgba(30,41,59,.9));
}
#${BTN_ID}:active { transform: scale(.97); }
#${BTN_ID} .ocr-locale-dot {
  width: 7px; height: 7px; border-radius: 50%;
  background: var(--accent, #38bdf8);
}
@media (max-width: 640px) {
  #${BTN_ID} { top: 12px; right: 60px; height: 30px; padding: 0 9px; font-size: 12px; }
}
`

function label() {
  return getLocale() === 'en' ? '中文' : 'EN'
}

function title() {
  return getLocale() === 'en'
    ? '切换到中文界面'
    : 'Switch to English interface'
}

function ensureStyle() {
  if (document.getElementById(BTN_ID + '-style')) return
  const s = document.createElement('style')
  s.id = BTN_ID + '-style'
  s.textContent = STYLE
  document.head.appendChild(s)
}

function ensureButton() {
  if (document.getElementById(BTN_ID)) return document.getElementById(BTN_ID)
  const btn = document.createElement('button')
  btn.id = BTN_ID
  btn.type = 'button'
  btn.setAttribute('data-no-i18n', '')
  btn.innerHTML = `<span class="ocr-locale-dot"></span><span class="ocr-locale-label"></span>`
  btn.addEventListener('click', (e) => {
    e.preventDefault()
    e.stopPropagation()
    toggleLocale()
  })
  document.body.appendChild(btn)
  return btn
}

function sync(btn) {
  btn.querySelector('.ocr-locale-label').textContent = label()
  btn.setAttribute('title', title())
  btn.setAttribute('aria-label', title())
}

export function mountLocaleToggle() {
  const install = () => {
    ensureStyle()
    const btn = ensureButton()
    sync(btn)
    onLocaleChange(() => sync(btn))
  }
  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', install, { once: true })
  } else {
    install()
  }
}
