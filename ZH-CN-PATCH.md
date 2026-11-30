# OpenCyberRange 中文补丁（zh-CN）

上游项目：<https://github.com/syntaxoverride/OpenCyberRange>
补丁基线：`main` @ `597bc41`（2026-09-04）
适用版本：`platform/frontend` v2.0.0

---

## 1. 这是什么

一个**非侵入式**的简体中文补丁。平台前端（Vue 3 SPA）本身没有 i18n 层，
约 1000 条界面文案硬编码在 61 个 `.vue` 组件与脚本里。本补丁不改造这些
组件，而是在应用启动时挂一层**运行时汉化层**：

| 能力 | 说明 |
|------|------|
| 词典查表 | 1414 条中英对照，覆盖前端文案 + 后端 `detail=` 错误提示 |
| 匹配策略 | 精确 → 归一化（大小写/空白/引号）→ 占位符模式 → 词元兜底 |
| DOM 翻译 | 文本节点 + `placeholder`/`title`/`aria-label`/`alt` 等属性 |
| 动态补译 | `MutationObserver` 覆盖路由切换、异步渲染、组件重渲染 |
| 语言切换 | 右下角按钮，`localStorage` 持久化，可随时切回英文 |
| 代码保护 | `<pre>`/`<code>`/`textarea`/`svg`/`data-no-i18n` 一律不译 |
| 文档站 | 5 个 mkdocs 站点名/描述 + `language: zh` 界面中文化 |

**默认语言为中文**；首次访问即为中文界面，点右上角 `EN` 可切回英文。

---

## 2. 改动了哪些文件

```
mkdocs-linpt.yml                    site_name/site_description → 中文, language: zh
mkdocs-manual-lite.yml              同上
mkdocs-netfor.yml                   同上
mkdocs-webpt.yml                    同上
mkdocs-winpt.yml                    同上
platform/frontend/index.html        <title> 中文化 + 首帧前锁定语言（防英文闪烁）
platform/frontend/src/main.js       启动时 bootstrap 汉化层 + 挂载语言切换按钮
platform/frontend/src/i18n/         ★ 新增模块
  ├── runtime.js                    查表 / DOM 翻译 / Observer / 语言状态
  ├── dict.js                       词典（自动生成，1414 条）
  ├── index.js                      词典入口（支持运行时注入补充词条）
  └── toggle.js                     右下角语言切换按钮
i18n_zh/                            译稿源文件（part_00/01/02 + core + patch）
tools_zh/                           提取/合并/校验工具与测试
```

业务组件（`views/`、`components/`）**零改动**，因此上游更新时可干净合并。

---

## 3. 验证结果

| 项目 | 结果 |
|------|------|
| `npm run build` | ✅ 通过（7.1s，无新增告警） |
| `npx eslint src/i18n` | ✅ 无告警 |
| 词典离线校验 `tools_i18n_test.mjs` | ✅ 14/14 通过，1414 条词条 |
| DOM 端到端 `tools_i18n_e2e.mjs` | ✅ 23/23 通过（jsdom 真实渲染） |
| 占位符完整性 | ✅ 零丢失（`{}` / `%s`） |
| 源码文案覆盖率 | 930/1020（91.2%），其余为代码噪声 |

端到端覆盖的关键行为：

- 默认 `html lang=zh-CN`，界面文案变中文
- `placeholder`、`title` 等属性同步汉化
- `<pre><code>nmap -sV 10.10.14.0/24</code></pre>` 原样保留
- `/etc/passwd`、`10.0.0.1`、URL 不被误译
- 切到 `en` 后完整还原英文；再切回 `zh-CN` 重新汉化

---

## 4. 使用方法

### 4.1 直接使用（已改好的工作副本）

本目录 `ocr/` 即打好补丁的完整项目：

```bash
cd platform/frontend
npm install
npm run build          # 产物在 dist/
```

Docker 部署走原有流程，无需额外步骤：

```bash
cd platform && docker compose up -d --build frontend
```

### 4.2 应用到干净的上游副本

```bash
git clone https://github.com/syntaxoverride/opencyberrange.git
cd opencyberrange
git apply /path/to/opencyberrange-zh.patch
cd platform/frontend && npm install && npm run build
```

### 4.3 语言切换

- 默认中文。右上角按钮显示 `EN`，点击切英文；再点（显示`中文`）切回中文。
- 选择存在 `localStorage['ocr.locale']`，值为 `zh-CN` 或 `en`。
- 想强制默认英文：清掉该键后设为 `en`，或改 `runtime.js` 中 `getLocale()` 的默认返回。

### 4.4 改词 / 加词

**推荐流程（可重复构建）：**

```bash
# 1. 编辑译稿（任一分片，或新增 i18n_zh/part_97_xxx.json）
vim i18n_zh/part_98_patch.json

# 2. 重新生成 dict.js
python tools_zh/tools_i18n_build.py

# 3. 校验
node tools_zh/tools_i18n_test.mjs
cd platform/frontend && node tools_i18n_e2e.mjs && npm run build
```

**临时加词（不改构建）：** 在 `runtime.js` 调用 `initDictionary({ 'Some English': '某些中文' })`。

**某块区域不想被翻译：** 给容器加 `data-no-i18n` 属性即可。

---

## 5. 已知边界

1. **不在词典里的文案保持英文。** 词元兜底只覆盖高频界面词（Dashboard、Exercises、Save…），
   长句未命中就原样显示。补法见 4.4。
2. **后端返回的文案**只有 `detail="..."` 形式被收录（约 200 条）。拼接生成的动态消息
   （如 `f"Lab {slug} not found"`）已去除变量后收录模板，运行时按原串匹配；
   若后端文案带变量且未收录，会显示英文。
3. **文档正文（205 篇 Markdown，约 22.7 万词）未翻译**，只做了站点框架中文化。
   这是刻意取舍：正文改动量极大且会让上游合并变困难。需要正文中文化时按
   `Manual-Lite/` 分册单独处理，术语参照第 6 节。
4. **`Flag`、`RangeBox`、`ATT&CK`、shell 命令、路径、IP 保持原文**，这是有意为之。
5. **日期/数字格式**未本地化（仍是 `en-US` 习惯），需要时可加 `Intl` 包装。

---

## 6. 术语表（统一译法）

| English | 中文 | English | 中文 |
|---------|------|---------|------|
| exercise | 练习 | lab | 实验 |
| track | 赛道 | level | 关卡 |
| course | 课程 | curriculum | 课程体系 |
| instructor | 教师 | student | 学生 |
| admin | 管理员 | flag | Flag（不译） |
| hint | 提示 | workbook | 练习册 |
| dashboard | 仪表板 | scoreboard | 排行榜 |
| achievement | 成就 | badge | 徽章 |
| enrollment | 选课 | assignment | 作业 |
| submission | 提交 | session | 会话 |
| peer | 对端 | health | 健康状态 |
| deployment | 部署 | prerequisites | 前置条件 |
| review | 审核 | pending | 待处理 |

保留原文：`OpenCyberRange`、`RangeBox`、`UbuntuBox`、`WireGuard`、`Docker`、
`Kali`、`nginx`、`PostgreSQL`、`FastAPI`、`Vue.js`、`Vite`、`systemd`、
`iptables`、`SSH`、`VPN`、`TLS`、`HTTP(S)`、`SQL`、`XSS`、`CSRF`、`SSRF`、
`RCE`、`IDOR`、`JWT`、`MFA`、`TOTP`、`API`、`URL`、`JSON`、`YAML`、`CSV`、`PDF`。

---

## 7. 维护提示

- `dict.js` 是**生成物**，不要手改；改 `i18n_zh/*.json` 后重跑合并脚本。
- `tools_zh/build_part_*.py` 是各批译稿的生成器（按键位配对，保证键字节一致），
  保留用于追溯；日常改词走 4.4 的流程即可。
- 上游若新增界面文案，重跑一次提取即可得到差集：

```bash
python tools_zh/tools_i18n_extract.py     # 重新扫描 src/
python tools_zh/tools_i18n_backlog.py     # 生成待译分片
python tools_zh/tools_i18n_build.py       # 合并（会列出 untranslated）
```

---

## 8. 文档正文中文化

205 篇 Markdown（Manual-Lite 8 册 + Workbook 23 章）、约 22.7 万词已全部译为简体中文。

### 8.1 做法：分段提取 + 索引回填

整篇重写 27 KB 的技术文档极易损伤结构，因此采用**分段管线**：

```
docs_extract.py   按行提取「散文段落」，围栏代码块/表格/链接定义不提取
      ↓          产出 docs_i18n/segments/batch_XX.json（45 批，10115 段）
子代理并行翻译     每批独立翻译，产出 docs_i18n/zh/batch_XX.json
      ↓
docs_apply.py     按 (文件路径, 段落序号) 精确回填；未提取的行逐字节保留
```

回填时校验**代码围栏指纹**与**行数**，两者变化即为结构损伤的信号。实测
205 篇全部 `segments missing: 0`、`line-count change: 0`。

### 8.2 结构完整性实测

| 校验项 | 结果 |
|---|---|
| 普通 + 块引用代码围栏内容 vs 上游基线 | 3276 行逐字节比对，仅 100 行占位提示语被译 |
| 行内代码反引号配对 | 0 处不成对 |
| 链接目标 / 图片路径含中文 | 0 处 ε 污染 |
| 围栏闭合 | 0 处未闭合 |
| `mkdocs build`（5 册全部） | 全部成功 |

代码里的 `nmap -p <port> -sV <target_ip>`、`/etc/passwd`、`10.10.14.0/24`、
`OCR{...}` 全部原样保留；只有「（把你的输出粘贴到这里）」这类占位提示被翻译。

### 8.3 术语一致性

首轮 45 批并行翻译后审计出 **12 组术语混用**，已规范化：

| 原混用 | 统一为 | 修正段数 |
|---|---|---|
| exercise → 练习 / 实验 | 练习 | 690+ |
| level → 关卡 / 级别 | 关卡（权限级别等保留） | 37 |
| brute force → 爆破 / 暴力破解 / 穷举 | 爆破 | 28 |
| credential → 凭据 / 凭证 | 凭据 | 13 |
| lab → 实验 / 靶场 / 靶机 | 实验 | 9 |
| dashboard → 仪表板 / 仪表盘 | 仪表板 | 8 |
| instructor → 教师 / 讲师 | 教师 | 3 |
| track → 赛道 / 训练路径 | 赛道 | 1 |

同时同步了 **72 处 UI 元素名**（`**Launch**`→`**启动**`、`**Submit Flag**`→
`**提交 Flag**`、`**Tracks & Levels**`→`**赛道与关卡**` 等），使文档与已汉化的
界面一致。导航菜单 **210 条**标题全部中文化。

语气与标点实测：使用「您」0 处、半角逗号/句号 0 处、弯引号 0 处、
「」358 处。

### 8.4 文档维护

```bash
cd ocr
python tools_zh/docs_extract.py        # 提取段落（上游更新后重跑）
python tools_zh/docs_apply.py          # 回填译文
python tools_zh/docs_validate.py       # 结构校验（应为 issues: 0）
python tools_zh/docs_verify_code.py    # 代码围栏完整性比对
python tools_zh/docs_normalize.py      # 术语规范化
python tools_zh/docs_nav_zh.py         # 导航中文化
python tools_zh/docs_audit.py          # 质量审计
```

改动某段译文：编辑 `docs_i18n/zh/batch_XX.json` 对应键，重跑 `docs_apply.py`。
