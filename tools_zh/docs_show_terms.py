#!/usr/bin/env python3
"""列出残留的歧义词上下文，供逐条人工判断。"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ZH = ROOT / "docs_i18n" / "zh"
SEG = ROOT / "docs_i18n" / "segments"

TARGETS = sys.argv[1:] or ["级别", "等级", "路径", "靶机", "手册", "拉起"]


def main():
    seg_cache = {}
    for sf in sorted(SEG.glob("batch_*.json")):
        src = json.loads(sf.read_text(encoding="utf-8"))
        seg_cache[sf.name] = {f["path"]: {str(s["i"]): s["text"] for s in f["segments"]}
                              for f in src["files"]}

    for term in TARGETS:
        print("=" * 72)
        print(f"『{term}』 出现位置（EN 原文 + ZH 译文）")
        print("=" * 72)
        n = 0
        for zf in sorted(ZH.glob("batch_*.json")):
            data = json.loads(zf.read_text(encoding="utf-8"))
            en_map = seg_cache.get(zf.name, {})
            for path, mapping in data.items():
                for k, v in mapping.items():
                    if term not in v:
                        continue
                    en = en_map.get(path, {}).get(k, "")
                    n += 1
                    print(f"\n  [{Path(path).name}:{k}]")
                    print(f"   EN {en[:150]}")
                    print(f"   ZH {v[:150]}")
        print(f"\n  合计：{n}\n")


if __name__ == "__main__":
    main()
