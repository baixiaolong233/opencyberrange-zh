# 文档翻译规范（OpenCyberRange 中文版）

所有批次必须严格遵守本规范。目标：**技术准确、术语统一、Markdown 结构零损伤**。

## 一、输出的 JSON 格式

对输入 `docs_i18n/segments/batch_XX.json`：

```json
{ "files": [ { "path": "Manual-Lite/02_Student_Guide/04_Launching_a_Lab.md",
               "segments": [ {"i":0,"text":"Launching a Lab","kind":"heading"}, ... ] } ] }
```

输出到 `docs_i18n/zh/batch_XX.json`，结构为：

```json
{ "Manual-Lite/02_Student_Guide/04_Launching_a_Lab.md": {
    "0": "启动实验",
    "1": "启动实验会拉起其运行环境并打开「活动实验」面板……",
    "...": "..."
} }
```

- 外层键 = `path` 原样（含 `/` 与 `.md`）。
- 内层键 = 段落的 `i` 数字**字符串形式**。
- 值 = 该段的简体中文译文。

**必须覆盖输入中的每一个 `i`。** 漏一个，回填时该行保留英文。

## 二、结构与行内标记（最高优先级）

1. **行内代码反引号 `...` 内容原样保留**：`/exercises/<slug>`、`ocr-frontend`、
   `10.10.14.0/24`、`admin@ocr.local`、`docker compose up -d` 全部不译、不改写。
2. **Markdown 链接保留目标和方括号**：
   `[Connecting via VPN](05_Connecting_via_VPN.md)` → `[通过 VPN 连接](05_Connecting_via_VPN.md)`
   只译方括号里的文字，圆括号里的路径/锚点一字不动。
3. **加粗/斜体标记保留**：`**Launch**` → `**启动**`，`*italic*` → `*强调*`。
4. **图片语法整体保留**：`![alt](img/x.png)` 的路径不动；alt 文本可译。
5. **标题保留 `#` 层级与数量**：`## Prerequisites` → `## 前置条件`。
   若原文标题带 `{#anchor}`，锚点原样保留在末尾。
6. **行内 HTML** 原样保留：`<figcaption>`、`<figure markdown>`、`<br>`、`<kbd>` 等标签
   不译不改；标签之间的文字要译。
7. **不要新增或删除行首缩进**：列表项 `- `、`1. ` 的缩进层级保持原样对齐。

## 三、不翻译的内容

- 命令、路径、文件名、IP、域名、端口、URL、环境变量、代码标识符、JSON/YAML 键
- 产品与技术专名：`OpenCyberRange`、`RangeBox`、`UbuntuBox`、`WireGuard`、`Docker`、
  `Docker Compose`、`Kali`、`nginx`、`PostgreSQL`、`FastAPI`、`Vue.js`、`Vite`、
  `systemd`、`iptables`、`gobuster`、`nmap`、`wireshark`、`tcpdump`、`hydra`、`sqlmap`、
  `ssh`、`smbclient`、`crackmapexec`、`impacket`、`Responder`、`BloodHound`、`Mimikatz`、
  `PowerShell`、`Active Directory`、`SMB`、`RDP`、`WinRM`、`MSSQL`、`LDAP`、`Kerberos`、
  `NTLM`、`DNS`、`HTTP(S)`、`FTP`、`SMTP`、`PCAP`、`VPN`、`TLS`、`SSH`、`API`、`JWT`、
  `ATT&CK`、`ICS`、`Zeek`、`Wireshark`、`ffuf`、`curl`、`bash`、`sudo`、
  `Linux`、`Windows`、`macOS`、`Ubuntu`、`Debian`、`Chrome`、`Firefox`
- **Flag 值原样保留**，如 `OCR{...}`、`flag{...}`
- 章节编号原样：`Lab W1.1:`、`Chapter 3`、`Step 2`

## 四、术语表（强制统一）

| English | 中文 | English | 中文 |
|---|---|---|---|
| exercise | 练习 | lab | 实验 |
| track | 赛道 | level | 关卡 |
| course | 课程 | curriculum | 课程体系 |
| instructor | 教师 | student | 学生 |
| admin / administrator | 管理员 | flag | Flag（不译）|
| hint | 提示 | workbook | 练习册 |
| dashboard | 仪表板 | scoreboard | 排行榜 |
| achievement | 成就 | badge | 徽章 |
| enrollment / enrol | 选课 | assignment | 作业 |
| submission / submit | 提交 | session | 会话 |
| peer | 对端 | health | 健康状态 |
| deployment / deploy | 部署 | prerequisites | 前置条件 |
| review | 审核 | pending | 待处理 |
| spawn / spin up | 拉起 / 启动 | container | 容器 |
| target | 目标 | scenario | 场景 |
| objective | 目标 | walkthrough | 操作步骤 |
| finding | 发现项 | vulnerability | 漏洞 |
| enumeration | 枚举 | exploitation | 利用 |
| reconnaissance / recon | 侦察 | privilege escalation | 提权 |
| credential | 凭据 | payload | 载荷 |
| wordlist | 字典 | brute force | 爆破 |
| firewall | 防火墙 | log | 日志 |
| forensics | 取证 | exfiltration | 外传 |
| attack chain | 攻击链 | lateral movement | 横向移动 |
| active lab | 活动实验 | session timer | 会话计时器 |
| self-signed certificate | 自签名证书 | subnet | 子网 |

**易混淆，注意区分：**

- `lab`（实验）vs `target`（目标）vs `attack box`（靶机）
- `level`（关卡，赛道内）vs `privilege level`（权限级别）vs `severity level`（严重级别）
- `manual`（手册，指 User Manual）vs `workbook`（练习册）
- `flag`（Flag，不译）vs `mark / flag as`（标记，动词）

## 五、语气与风格

1. 面向学习者，用**简体中文技术文档口吻**：简洁、指令明确、不用敬语堆砌。
2. 第二人称用「你」（不用「您」），与产品 UI 一致。
3. 祈使句直接译：`Click **Launch**.` → `点击**启动**。`
4. 中文标点：句号「。」、逗号「，」、冒号「：」、问号「？」、括号「（）」、
   顿号「、」。**引号用「」**（避免与 Markdown 的 `"` 混淆）。
5. 中英文之间不加空格（如「使用 Docker 部署」）。
6. `**What you should see:**` 这类引导语译为 `**你应当看到：**`。
7. 列表项结尾标点与原文一致：原文无句号则译文也不加。
8. 保持段落语义完整，不要合并或拆分句子到不同段落。

## 六、UI 元素名必须与界面一致

界面已被补丁汉化，文档里提到按钮/菜单时必须用中文，否则用户找不到：

| 原文 | 中文 |
|---|---|
| **Launch** | **启动** |
| **Submit Flag** | **提交 Flag** |
| **Tracks & Levels** | **赛道与关卡** |
| **Curriculum Management** | **课程体系管理** |
| **Disk Management** | **磁盘管理** |
| **Sign In** | **登录** |
| **View As** | **以他人身份查看** |
| **Download VPN Config** | **下载 VPN 配置** |
| **Start Exercise** | **开始练习** |
| **Learning Paths** | **学习赛道** |

状态值（`Running`、`Completed`、`Available`、`Registered`）与专名保留原文。

## 七、质量红线

- 不得遗漏任何 `i`。
- 不得改动行内代码、链接目标、图片路径、HTML 标签。
- 不得增删 Markdown 标记（`#`、`-`、`**`、`` ` ``、`![]()`）。
- 不得输出解释性文字、注释或译者按。
- 输出必须是合法 JSON（UTF-8，无 BOM）。

## 八、自检清单

提交前逐条确认：

1. 输出 JSON 可解析，键数 = 输入段数
2. 每个键都能在输入里逐字找到
3. 行内代码与链接目标未被改动
4. 无「您」、无半角逗号句号、无弯引号 `“”`
5. 术语符合第四节
6. UI 元素名符合第六节
