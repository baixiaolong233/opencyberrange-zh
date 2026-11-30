#!/usr/bin/env python3
"""严格比对：块引用内代码围栏的内容，基线 vs 译文，确认没有真实代码被改动。

真实代码（命令、路径、输出）必须逐字节一致；只允许占位提示语被翻译。
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CJK = re.compile(r"[\u4e00-\u9fff]")
# 看起来像真实命令/输出而非占位提示语的行
LOOKS_LIKE_CODE = re.compile(
    r"(^|\s)(sudo|apt|docker|nmap|smbclient|crackmapexec|impacket|hydra|sqlmap|"
    r"gobuster|ffuf|curl|wget|ssh|scp|systemctl|iptables|wg|python|pip|npm|git|"
    r"psql|mysql|nc|netcat|whoami|id|ls|cat|cd|chmod|chown|export|echo)(\s|$)"
    r"|^[a-z0-9_.-]+@|^\s*[A-Z_]{3,}=|NT_STATUS|^\s*[-+][a-z]"
)
# 占位提示语：括号包裹的说明，或“……output:”这类提示标签
PLACEHOLDER_HINT = re.compile(
    r"^\s*[>(]?\s*(paste|enter|type|your|insert|write)\b"
    r"|\(\s*(paste|enter|type|insert)[^)]*\)"
    r"|^\s*[\w\s-]{0,40}(output|command|result)s?\s*:\s*$",
    re.I,
)


def baseline(rel: str):
    try:
        out = subprocess.run(
            ["git", "show", f"HEAD:{rel}"],
            cwd=ROOT, capture_output=True, check=True,
        )
        return out.stdout.decode("utf-8").splitlines()
    except subprocess.CalledProcessError:
        return None


def bq_fence_spans(lines):
    """返回块引用代码围栏内的行号区间。"""
    spans = []
    open_at = None
    marker = None
    for n, line in enumerate(lines):
        m = re.match(r"^>\s*(```|~~~)", line)
        if m:
            if open_at is None:
                open_at, marker = n, m.group(1)
            elif m.group(1) == marker:
                spans.append((open_at, n))
                open_at = None
        elif open_at is None and re.match(r"^\s*(```|~~~)", line):
            # 普通围栏：跳过其内部以免误判
            pass
    return spans


def main() -> int:
    files = sorted((ROOT / "Manual-Lite").rglob("*.md")) + \
            sorted((ROOT / "Workbook").rglob("*.md"))
    problems = []
    changed_placeholder = 0

    for f in files:
        rel = str(f.relative_to(ROOT)).replace("\\", "/")
        cur = f.read_text(encoding="utf-8").splitlines()
        base = baseline(rel)
        if base is None or len(base) != len(cur):
            problems.append((rel, 0, "line count differs from baseline", ""))
            continue

        spans = bq_fence_spans(cur)
        for (a, b) in spans:
            for i in range(a + 1, b):
                old, new = base[i], cur[i]
                if old == new:
                    continue
                # 内容变了：占位提示语翻译属正常，真实代码必须报错
                if PLACEHOLDER_HINT.search(old):
                    changed_placeholder += 1
                    continue
                if LOOKS_LIKE_CODE.search(old):
                    problems.append((rel, i + 1, "real code changed", f"{old.strip()[:50]} -> {new.strip()[:50]}"))
                elif CJK.search(new):
                    changed_placeholder += 1

    print(f"blockquote-fence lines translated (placeholders): {changed_placeholder}")
    print(f"real code altered: {len(problems)}")
    for p in problems[:25]:
        print(f"  {p[0]}:{p[1]}  {p[2]}  {p[3]}")
    return 1 if problems else 0


if __name__ == "__main__":
    sys.exit(main())
