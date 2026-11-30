#!/usr/bin/env python3
"""最终校验：确认代码围栏（普通 + 块引用）内容与上游逐字节一致，
只有「占位提示语」允许被翻译。

以 git HEAD（上游基线）为参照。
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CJK = re.compile(r"[\u4e00-\u9fff]")

PLACEHOLDER = re.compile(
    r"^\s*[>(]?\s*(paste|enter|type|insert|write|your)\b"
    r"|\(\s*(paste|enter|type|insert)[^)]*\)"
    r"|^\s*[\w\s.:-]{0,40}(output|command|result|response)s?\s*:?\s*$",
    re.I,
)


def baseline(rel):
    try:
        r = subprocess.run(["git", "show", f"HEAD:{rel}"],
                           cwd=ROOT, capture_output=True, check=True)
        return r.stdout.decode("utf-8").splitlines()
    except subprocess.CalledProcessError:
        return None


def fence_intervals(lines):
    """返回所有代码围栏（含 > ``` 形式）内部的 (start, end) 行号。"""
    out = []
    open_at = None
    marker = None
    for n, line in enumerate(lines):
        m = re.match(r"^\s*>?\s*(```|~~~)", line)
        if m:
            if open_at is None:
                open_at, marker = n, m.group(1)
            elif m.group(1) == marker:
                out.append((open_at, n))
                open_at = None
    return out


def main():
    files = sorted((ROOT / "Manual-Lite").rglob("*.md")) + \
            sorted((ROOT / "Workbook").rglob("*.md"))

    code_lines_checked = 0
    placeholders = 0
    problems = []

    for f in files:
        rel = str(f.relative_to(ROOT)).replace("\\", "/")
        cur = f.read_text(encoding="utf-8").splitlines()
        base = baseline(rel)
        if base is None:
            problems.append((rel, 0, "no baseline", ""))
            continue
        if len(base) != len(cur):
            problems.append((rel, 0, "line count differs", f"{len(base)} vs {len(cur)}"))
            continue

        for (a, b) in fence_intervals(cur):
            for i in range(a + 1, b):
                code_lines_checked += 1
                if base[i] == cur[i]:
                    continue
                if PLACEHOLDER.search(base[i]):
                    placeholders += 1
                    continue
                problems.append((rel, i + 1, "CODE CONTENT CHANGED",
                                 f"{base[i].strip()[:45]} -> {cur[i].strip()[:45]}"))

    print(f"code-fence lines compared : {code_lines_checked}")
    print(f"placeholder lines localized: {placeholders}")
    print(f"REAL CODE CHANGED          : {len(problems)}")
    for p in problems[:20]:
        print(f"  {p[0]}:{p[1]}  {p[2]}  {p[3]}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
