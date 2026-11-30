#!/usr/bin/env python3
"""Merge translated shards into the frontend dictionary module.

Input : i18n_zh/*.json   (each: {english: chinese})
        i18n_backlog.json (source of truth for valid keys)
Output: platform/frontend/src/i18n/dict.js

Also reports coverage and lists untranslated keys.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ZH_DIR = ROOT / "i18n_zh"
OUT = ROOT / "platform" / "frontend" / "src" / "i18n" / "dict.js"

# keys that are code, not copy — excluded from coverage requirements
NOISE = re.compile(
    r"^(America|Europe|Asia|Africa|Australia|Pacific|Atlantic)/|"
    r"^\(prefers-|^&rarr;|^\)|^\}|^\{|=>|\|\||&&|^[a-z0-9_.]+\("
)


def main() -> int:
    backlog = set(json.loads((ROOT / "tools_zh" / "i18n_backlog.json").read_text(encoding="utf-8"))["strings"])
    merged: dict[str, str] = {}
    dupes: list[str] = []

    for f in sorted(ZH_DIR.glob("*.json")):
        try:
            data = json.loads(f.read_text(encoding="utf-8"))
        except json.JSONDecodeError as e:
            print(f"!! {f.name}: invalid JSON - {e}")
            return 1
        if not isinstance(data, dict):
            print(f"!! {f.name}: expected object, got {type(data).__name__}")
            return 1
        for k, v in data.items():
            if not isinstance(v, str) or not v.strip():
                continue
            if k in merged and merged[k] != v:
                # 人工精修的核心词表优先（文件名含 _core）
                if "_core" in f.name:
                    merged[k] = v
                    continue
                dupes.append(k)
            merged[k] = v

    # keep only keys that exist in the source backlog or are meaningful copy
    kept = {k: v for k, v in merged.items() if k in backlog or not NOISE.search(k)}

    extra = sorted(set(kept) - backlog)
    missing = sorted(k for k in backlog if k not in kept and not NOISE.search(k))

    OUT.parent.mkdir(parents=True, exist_ok=True)
    body = json.dumps(dict(sorted(kept.items())), ensure_ascii=False, indent=2)
    OUT.write_text(
        "/* 自动生成，请勿手改。源：i18n_zh/*.json（tools_i18n_build.py 合并） */\n"
        f"/* 词条数：{len(kept)} */\n"
        f"export const zhCN = {body}\n",
        encoding="utf-8",
    )

    total = len(backlog)
    covered = sum(1 for k in backlog if k in kept)
    pct = covered / max(total, 1) * 100
    print(f"entries written : {len(kept)}")
    print(f"backlog covered : {covered}/{total}  ({pct:.1f}%)")
    if extra:
        print(f"keys not in backlog (kept anyway): {len(extra)}")
    if dupes:
        print(f"conflicting duplicates: {len(dupes)}")
    if missing:
        print(f"untranslated: {len(missing)}")
        (ROOT / "tools_zh" / "i18n_missing.json").write_text(
            json.dumps({"strings": missing}, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"written: {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
