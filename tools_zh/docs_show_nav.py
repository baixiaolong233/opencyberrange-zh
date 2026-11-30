#!/usr/bin/env python3
"""导出所有 mkdocs nav 中仍未中文化的条目。"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CJK = re.compile(r"[\u4e00-\u9fff]")
ENTRY = re.compile(r'^\s*-\s+"?([^":]+)"?:\s*(\S+)?\s*$')


def main():
    for cfg in sorted(ROOT.glob("mkdocs-*.yml")):
        text = cfg.read_text(encoding="utf-8")
        if "nav:" not in text:
            continue
        nav = text.split("nav:", 1)[1]
        pending = []
        for line in nav.splitlines():
            m = ENTRY.match(line)
            if not m:
                continue
            title = m.group(1).strip()
            if CJK.search(title):
                continue
            if re.search(r"[A-Za-z]{2,}", title):
                pending.append(title)
        if pending:
            print(f"\n=== {cfg.name}  ({len(pending)} 条) ===")
            for t in pending:
                print(f'  "{t}"')
    return 0


if __name__ == "__main__":
    sys.exit(main())
