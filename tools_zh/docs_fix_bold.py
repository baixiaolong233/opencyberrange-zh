#!/usr/bin/env python3
"""修复跨行加粗导致的行内标记错位。

问题：原文中 **加粗** 跨越多行（软换行），逐段翻译后 ** 被分到两行，
导致奇数个 ** 出现在单行，Markdown 渲染断裂。

策略：以「行」为单位重新平衡 **，把多余的 ** 与相邻行合并成单行，
或在不影响语义时补齐到行内闭合。
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FENCE = re.compile(r"^\s*>?\s*(```|~~~)")


def balanced_join(path: Path) -> int:
    """把跨行的加粗段合并为单行；返回修复处数。"""
    lines = path.read_text(encoding="utf-8").splitlines()
    out = []
    in_fence = False
    marker = None
    fixed = 0
    i = 0

    while i < len(lines):
        raw = lines[i]
        m = FENCE.match(raw)
        if m:
            if not in_fence:
                in_fence, marker = True, m.group(1)
            elif m.group(1) == marker:
                in_fence, marker = False, None
            out.append(raw)
            i += 1
            continue
        if in_fence:
            out.append(raw)
            i += 1
            continue

        stripped = raw.strip()
        # 行内 ** 为奇数，且本行不是标题/表格/列表起始符号
        if stripped.count("**") % 2 == 1 and i + 1 < len(lines):
            nxt = lines[i + 1]
            nxt_s = nxt.strip()
            if (nxt_s
                    and not FENCE.match(nxt)
                    and not nxt_s.startswith(("|", "!!!", "#", "- ", "* ", ">"))
                    and nxt_s.count("**") % 2 == 1):
                # 合并两行，保留原行首缩进
                indent = raw[: len(raw) - len(raw.lstrip())]
                merged = indent + stripped + nxt_s
                if merged.count("**") % 2 == 0:
                    out.append(merged)
                    fixed += 1
                    i += 2
                    continue

        out.append(raw)
        i += 1

    if fixed:
        path.write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    return fixed


def main() -> int:
    files = sorted((ROOT / "Manual-Lite").rglob("*.md")) + \
            sorted((ROOT / "Workbook").rglob("*.md"))
    total = 0
    touched = 0
    for f in files:
        n = balanced_join(f)
        if n:
            total += n
            touched += 1
            print(f"{f.relative_to(ROOT)}: {n} joins")
    print(f"\nfiles touched: {touched}, joins: {total}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
