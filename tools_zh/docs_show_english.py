#!/usr/bin/env python3
"""列出仍为英文且较长的正文行，区分真残留与代码/专名。"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CJK = re.compile(r"[\u4e00-\u9fff]")
FENCE = re.compile(r"^\s*>?\s*(```|~~~)")


def main():
    files = sorted((ROOT / "Manual-Lite").rglob("*.md")) + \
            sorted((ROOT / "Workbook").rglob("*.md"))
    hits = []
    for f in files:
        rel = str(f.relative_to(ROOT)).replace("\\", "/")
        in_fence = False
        for n, line in enumerate(f.read_text(encoding="utf-8").splitlines(), 1):
            if FENCE.match(line):
                in_fence = not in_fence
                continue
            if in_fence:
                continue
            t = line.strip()
            if len(t) < 60 or CJK.search(t):
                continue
            if not re.match(r"^[A-Za-z]", t):
                continue
            if t.startswith(("-", "*", "|", ">", "#", "`", "!")):
                continue
            # 排除明显是命令/路径的行
            if re.search(r"(^|\s)(sudo|docker|nmap|apt|curl|ssh|git|npm|cd|cat|ls)\s", t):
                continue
            if t.count("/") >= 2 or t.count("\\") >= 1:
                continue
            hits.append((rel, n, t))

    print(f"英文长行：{len(hits)}\n")
    for rel, n, t in hits[:40]:
        print(f"{rel}:{n}")
        print(f"  {t[:150]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
