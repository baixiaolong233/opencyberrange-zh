# OpenCyberRange 简体中文补丁

[Upstream](https://github.com/syntaxoverride/OpenCyberRange) 的简体中文补丁，
基线 `main` @ `597bc41`。

**默认中文界面 + 205 篇文档全译**（约 22.7 万词 / 23.8 万汉字）。

---

## 这个仓库里有什么

| 路径 | 说明 |
|---|---|
| `opencyberrange-zh.patch` | 完整补丁，7 MB，可直接 `git apply` |
| `ZH-CN-PATCH.md` | 补丁说明：做法、验证结果、维护流程 |
| `frontend-i18n/` | 前端汉化层源码（直接复制到 `platform/frontend/src/i18n/`） |
| `i18n_zh/` | 界面词典译稿源（1414 条） |
| `docs_i18n/` | 文档译稿（译文 + 翻译规范） |
| `tools_zh/` | 提取、合并、校验工具 |

---

## 快速使用

### 方式一：打补丁（推荐）

```bash
git clone https://github.com/syntaxoverride/opencyberrange.git
cd opencyberrange
git apply /path/to/opencyberrange-zh.patch
```

之后按上游文档正常部署即可。前端在 Docker 构建阶段会自动把汉化层打包进去。

### 方式二：手动放置汉化层

如果上游已更新、补丁无法直接应用，只移植界面汉化：

```bash
cp -r frontend-i18n/* <上游>/platform/frontend/src/i18n/
```

然后修改 `<上游>/platform/frontend/src/main.js`，在 `createApp` 前加入：

```js
import { bootstrap } from './i18n/runtime.js'
import { mountLocaleToggle } from './i18n/toggle.js'

bootstrap()
mountLocaleToggle()
```

### 语言切换

界面右上角按钮：显示 `EN` 点一下切英文，显示 `中文` 则当前为英文。
选择存于 `localStorage['ocr.locale']`。

---

## 补丁做了什么

### 界面汉化

平台前端（Vue 3 SPA）本身没有 i18n 层，约 1000 条文案硬编码在 61 个组件里。
本补丁**不改造业务组件**，而是挂一层运行时汉化层：

- 词典查表：精确 → 归一化 → 占位符模式 → 词元兜底
- DOM 翻译：文本节点 + `placeholder` / `title` / `aria-label` 等属性
- `MutationObserver` 覆盖路由切换与异步渲染
- `<pre>` / `<code>` / `textarea` / `svg` / `data-no-i18n` 一律不译
- 中英双向切换，`localStorage` 持久化

**业务组件零改动**，上游更新时可干净合并。

### 文档全译

205 篇 Markdown 全部译为简体中文。采用**分段提取 + 索引回填**：

```
docs_extract.py  按行提取散文段落（代码块/表格/链接定义不提取）
      ↓          45 批 / 10115 段
并行翻译
      ↓
docs_apply.py    按 (文件路径, 段落序号) 精确定位回填
                 未提取的行逐字节保留
```

回填时校验代码围栏指纹与行数，两者变化即为结构损伤信号。

---

## 验证结果

| 项目 | 结果 |
|---|---|
| `npm run build` | 通过 |
| `eslint src/i18n` | 无告警 |
| 词典离线校验 | 14/14，1414 条词条 |
| DOM 端到端（jsdom） | 23/23 |
| 205 篇文档结构校验 | 0 问题 |
| 代码围栏 vs 上游基线 | 3276 行逐字节比对，仅 100 行占位提示被译 |
| `mkdocs build` 五册 | 全部成功 |

语气与标点实测：「您」0 处、半角逗号/句号 0 处、弯引号 0 处、「」358 处。

---

## 术语表

| English | 中文 | English | 中文 |
|---|---|---|---|
| exercise | 练习 | lab | 实验 |
| track | 赛道 | level | 关卡 |
| course | 课程 | instructor | 教师 |
| student | 学生 | admin | 管理员 |
| flag | Flag（不译） | hint | 提示 |
| workbook | 练习册 | dashboard | 仪表板 |
| scoreboard | 排行榜 | achievement | 成就 |
| session | 会话 | peer | 对端 |
| credential | 凭据 | brute force | 爆破 |
| enumeration | 枚举 | exploitation | 利用 |
| privilege escalation | 提权 | exfiltration | 外传 |

保留原文：`OpenCyberRange`、`RangeBox`、`WireGuard`、`Docker`、`Kali`、`nginx`、
`PostgreSQL`、`SSH`、`VPN`、`TLS`、`HTTP(S)`、`SQL`、`XSS`、`CSRF`、`SSRF`、`RCE`、
`IDOR`、`JWT`、`MFA`、`API`、`ATT&CK`、`ICS` 等；命令、路径、IP、Flag 值一律不译。

---

## 已知边界

1. **词典外的长句保持英文。** 词元兜底只覆盖高频界面词；补词见下。
2. **文档正文的代码块、命令、输出、Flag 值保留原文**，这是有意为之。
3. **后端拼接生成的动态消息**（`f"Lab {slug} not found"`）已剥离变量收录模板；
   未收录的会显示英文。
4. **日期/数字格式**未本地化，仍是 `en-US` 习惯。

---

## 修改译文

**界面文案**

```bash
# 编辑 i18n_zh/*.json
python tools_zh/tools_i18n_build.py     # 重新生成 dict.js
cd platform/frontend && npm run build
```

**文档正文**

```bash
# 编辑 docs_i18n/zh/batch_XX.json 对应键
python tools_zh/docs_apply.py           # 回填
python tools_zh/docs_validate.py        # 结构校验，应为 issues: 0
```

**校验工具**

```bash
python tools_zh/docs_audit.py           # 术语一致性 / 语气 / 标点审计
python tools_zh/docs_verify_code.py     # 代码围栏完整性比对
python tools_zh/tools_i18n_test.mjs     # 词典校验（node）
```

---

## 许可

补丁遵循上游的 PolyForm Noncommercial 1.0.0。翻译内容同样适用。
