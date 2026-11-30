#!/usr/bin/env python3
"""第二遍：处理无引号条目与 "CH L1 -- Title" 类前缀。"""
import re
import sys
from pathlib import Path

import importlib.util

ROOT = Path(__file__).resolve().parent.parent
spec = importlib.util.spec_from_file_location("ch", ROOT / "tools_zh" / "docs_nav_chapters.py")
ch = importlib.util.module_from_spec(spec)
spec.loader.exec_module(ch)
TITLE = ch.TITLE

# 匹配任意缩进的 nav 条目：- Title: path   或   - "Title": path   或   - "Group":
ENTRY = re.compile(r'^(\s*-\s+)(?:"([^"]+)"|([^":]+?))(\s*):(\s*\S*)\s*$')
CH = re.compile(r'^CH\s*([A-Z]\d+|\d+)\s+--\s+(.+)$')


def translate_title(title: str):
    t = title.strip()
    if t in TITLE:
        return TITLE[t]
    m = CH.match(t)
    if m:
        num = m.group(1)
        body = m.group(2).strip()
        if body in TITLE:
            return f"第 {num} 章 -- {TITLE[body]}"
    return None


def main():
    total = 0
    for cfg in sorted(ROOT.glob("mkdocs-*.yml")):
        text = cfg.read_text(encoding="utf-8")
        if "nav:" not in text:
            continue
        head, nav = text.split("nav:", 1)
        out = []
        changed = 0
        for line in nav.splitlines():
            m = ENTRY.match(line)
            if m:
                raw_title = m.group(2) if m.group(2) is not None else m.group(3)
                new = translate_title(raw_title)
                if new:
                    out.append(f'{m.group(1)}"{new}"{m.group(4)}:{m.group(5)}')
                    changed += 1
                    continue
            out.append(line)
        if changed:
            cfg.write_text(head + "nav:" + "\n".join(out) + "\n",
                           encoding="utf-8", newline="\n")
            print(f"{cfg.name}: {changed} 条")
            total += changed
    print(f"\n合计 {total} 条")
    return 0


if __name__ == "__main__":
    sys.exit(main())
