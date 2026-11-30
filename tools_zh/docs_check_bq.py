#!/usr/bin/env python3
"""检查块引用（blockquote）内的代码围栏是否被误译。"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

BQ_FENCE = re.compile(r"^>\s*(```|~~~)")
CJK = re.compile(r"[\u4e00-\u9fff]")


def main() -> int:
    files = sorted((ROOT / "Manual-Lite").rglob("*.md")) + \
            sorted((ROOT / "Workbook").rglob("*.md"))
    bad = []
    fence_count = 0

    for f in files:
        rel = str(f.relative_to(ROOT)).replace("\\", "/")
        lines = f.read_text(encoding="utf-8").splitlines()
        in_bq_fence = False
        marker = None
        for n, line in enumerate(lines, 1):
            m = BQ_FENCE.match(line)
            if m:
                mk = m.group(1)
                if not in_bq_fence:
                    in_bq_fence, marker = True, mk
                    fence_count += 1
                elif mk == marker:
                    in_bq_fence, marker = False, None
                continue
            if in_bq_fence and CJK.search(line):
                bad.append((rel, n, line.strip()[:70]))

    print(f"blockquote code fences found: {fence_count}")
    print(f"lines inside them containing Chinese: {len(bad)}")
    for b in bad[:30]:
        print(f"  {b[0]}:{b[1]}  {b[2]}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
