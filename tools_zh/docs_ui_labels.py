#!/usr/bin/env python3
"""找出文档中残留的英文 UI 元素名。

这些应当与已汉化的界面保持一致。只报告，不改动——是否翻译需按语境判断
（例如 **Tracks & Levels** 既是按钮名，也可能出现在代码/纯标识语境）。
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ZH = ROOT / "docs_i18n" / "zh"

# 已知的 UI 元素（来自前端词典中的高置信项）
UI_LABELS = [
    "Tracks & Levels", "Curriculum Management", "Launch", "Start Exercise",
    "Download VPN Config", "Submit Flag", "Sign In", "Sign Out", "Log In",
    "Change Password", "Student Dashboard", "Instructor Dashboard",
    "Admin Panel", "System Health", "Platform Settings", "Course Settings",
    "Add Level", "Add exercises", "Create Course", "Create Exercise",
    "Create Track", "Upload Exercise", "Pending Approvals", "Manage",
    "Enroll", "Assignments", "Scoreboard", "Achievements", "Impersonation",
    "Disk Management", "View As", "Workbook", "Active Lab", "Stop Lab",
]
BOLD = re.compile(r"\*\*([^*]{2,60})\*\*")


def main():
    rows = []
    for f in sorted(ZH.glob("batch_*.json")):
        data = json.loads(f.read_text(encoding="utf-8"))
        for path, mapping in data.items():
            for k, v in mapping.items():
                if not isinstance(v, str):
                    continue
                for m in BOLD.finditer(v):
                    label = m.group(1).strip()
                    if re.search(r"[A-Za-z]{3,}", label) and not re.search(r"[\u4e00-\u9fff]", label):
                        rows.append((path, k, label))

    counter = Counter(r[2] for r in rows)
    print(f"加粗的纯英文标签：{len(rows)} 处，去重 {len(counter)} 个\n")

    known = [c for c in counter if any(u.lower() == c.lower() for u in UI_LABELS)]
    print(f"其中匹配已知 UI 元素名：{len(known)} 个\n")
    print("— 已知 UI 元素（建议随界面汉化）—")
    for c in sorted(known, key=lambda x: -counter[x]):
        print(f"  {c:<32} ×{counter[c]}")

    others = [c for c in counter if c not in known]
    print(f"\n— 其他英文标签（多为命令/专名/Flag，通常保留）—")
    for c in sorted(others, key=lambda x: -counter[x])[:30]:
        print(f"  {c:<32} ×{counter[c]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
