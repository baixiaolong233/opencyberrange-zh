#!/usr/bin/env python3
"""把文档中的 UI 元素名同步为界面中文，保留状态值/章节名/专名。

只处理高置信度项：这些词在前端界面里已被补丁汉化，文档必须一致，
否则用户按文档找不到按钮。
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ZH = ROOT / "docs_i18n" / "zh"

# 高置信度：界面按钮/菜单名 → 中文（与前端 dict.js 保持一致）
UI_MAP = {
    "Launch": "启动",
    "Submit Flag": "提交 Flag",
    "Tracks & Levels": "赛道与关卡",
    "Curriculum Management": "课程体系管理",
    "Disk Management": "磁盘管理",
    "Sign In": "登录",
    "Sign Out": "退出登录",
    "View As": "以他人身份查看",
    "Download VPN Config": "下载 VPN 配置",
    "Start Exercise": "开始练习",
    "Stop Lab": "停止实验",
    "Change Password": "修改密码",
    "Admin Panel": "管理面板",
    "Platform Settings": "平台设置",
    "System Health": "系统健康状态",
    "Course Settings": "课程设置",
    "Pending Approvals": "待处理审批",
    "Student Dashboard": "学生仪表板",
    "Instructor Dashboard": "教师仪表板",
    "Learning Paths": "学习赛道",
    "Manage Labs": "管理实验",
    "Enroll Students": "学生选课",
}

# 保留原样：状态值、章节标题片段、专名、命令
KEEP = {
    "Running", "Completed", "Available", "Registered", "Activate", "Custom",
    "Next", "Submit", "open", "Setup token", "Username", "Password",
    "Latest handshake", "+1 Hour", "Settings", "Exercises", "Monitoring",
    "Windows", "Linux", "Web", "VERSION", "SERVICE", "STATE", "PORT",
    "Sarah Chen", "James Mitchell", "Ctrl+C", "IPC$",
}

BOLD = re.compile(r"\*\*([^*]{2,60})\*\*")


def main():
    stats = Counter()
    files = 0

    for f in sorted(ZH.glob("batch_*.json")):
        data = json.loads(f.read_text(encoding="utf-8"))
        touched = False
        for path, mapping in data.items():
            for k, v in list(mapping.items()):
                if not isinstance(v, str) or "**" not in v:
                    continue

                def repl(m):
                    label = m.group(1).strip()
                    if label in KEEP:
                        return m.group(0)
                    if label in UI_MAP:
                        stats[label] += 1
                        return f"**{UI_MAP[label]}**"
                    return m.group(0)

                new = BOLD.sub(repl, v)
                if new != v:
                    mapping[k] = new
                    touched = True
        if touched:
            f.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
            files += 1

    print(f"files updated: {files}")
    for k, n in stats.most_common():
        print(f"  **{k}** -> **{UI_MAP[k]}**   ×{n}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
