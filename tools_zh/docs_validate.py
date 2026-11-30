#!/usr/bin/env python3
"""校验中文回填后的 Markdown 结构完整性。"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
# 同时识别普通围栏与块引用围栏（> ```）
FENCE = re.compile(r"^\s*>?\s*(```|~~~)")


def main() -> int:
    files = sorted((ROOT / "Manual-Lite").rglob("*.md")) + \
            sorted((ROOT / "Workbook").rglob("*.md"))
    issues = []

    for f in files:
        rel = str(f.relative_to(ROOT)).replace("\\", "/")
        lines = f.read_text(encoding="utf-8").splitlines()
        in_fence = False
        fence_marker = None
        for n, line in enumerate(lines, 1):
            m = FENCE.match(line)
            if m:
                marker = m.group(1)
                if not in_fence:
                    in_fence, fence_marker = True, marker
                elif marker == fence_marker:
                    in_fence, fence_marker = False, None
                continue
            if in_fence:
                continue

            # 行内代码反引号必须成对
            bt = line.count("`") - line.count("\\`")
            if bt % 2 != 0:
                issues.append((rel, n, f"odd backticks({bt})", line[:70]))

            # 链接目标不得含中文
            for m2 in re.finditer(r"\]\(([^)]+)\)", line):
                if re.search(r"[\u4e00-\u9fff]", m2.group(1)):
                    issues.append((rel, n, "CJK in link", m2.group(1)[:50]))

            # 图片路径不得含中文
            for m2 in re.finditer(r"!\[[^\]]*\]\(([^)]+)\)", line):
                if re.search(r"[\u4e00-\u9fff]", m2.group(1)):
                    issues.append((rel, n, "CJK in image path", m2.group(1)[:50]))

            # 加粗标记成对（原文允许跨行，故按文档累计而非按行）
            pass

        if in_fence:
            issues.append((rel, 0, "unclosed code fence", ""))

        # 全文档 ** 总数必须为偶数（原文允许跨行加粗）
        body = f.read_text(encoding="utf-8")
        if body.count("**") % 2 != 0:
            issues.append((rel, 0, "odd ** across document", ""))

    print(f"files checked: {len(files)}")
    print(f"issues: {len(issues)}")
    for i in issues[:25]:
        print(f"  {i[0]}:{i[1]}  {i[2]}  {i[3]}")
    return 1 if issues else 0


if __name__ == "__main__":
    sys.exit(main())
