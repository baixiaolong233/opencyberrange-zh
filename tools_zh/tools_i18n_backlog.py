#!/usr/bin/env python3
"""Build the clean translation backlog from the inventory + backend messages.

Writes:
  i18n_backlog.json      -> {"strings": [...]}   (deduped, noise removed)
  i18n_shards/shard_XX.json
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BACKEND = ROOT / "platform" / "backend" / "app"

NOISE = re.compile(
    r"^(America|Europe|Asia|Africa|Australia|Pacific|Atlantic)/|"
    r"^\(prefers-color-scheme|^&rarr;|^\)|^\}|^\{|=>|\|\||&&|"
    r"^[a-z0-9_.]+\(|^[a-z]+[A-Z]|^(GET|POST|PUT|DELETE|PATCH)$|"
    r"^[A-Za-z0-9_.\-]+\.(js|vue|py|json|yml|yaml|png|svg|css|html)$|"
    r"^is[A-Z]|^set[A-Z]|^get[A-Z]|^on[A-Z]|^has[A-Z]|^use[A-Z]"
)
BACKEND_DETAIL = re.compile(r'detail\s*=\s*(?:f?"([^"]{3,200})"|f?\'([^\']{3,200})\')')
ALPHA = re.compile(r"[A-Za-z]{2,}")


def clean_backend(s: str) -> str:
    s = re.sub(r"\{[^}]*\}", " ", s)          # f-string slots
    s = re.sub(r"\s+", " ", s).strip()
    return s


def main() -> int:
    inv = json.loads((ROOT / "i18n_inventory.json").read_text(encoding="utf-8"))
    strings = []
    for k in inv:
        k = k.strip().strip('"').strip("'")
        if len(k) < 3 or NOISE.search(k):
            continue
        if not ALPHA.search(k):
            continue
        # drop strings that are mostly punctuation
        letters = sum(c.isalpha() for c in k)
        if letters / max(len(k), 1) < 0.45:
            continue
        strings.append(k)

    # backend "detail=" messages surfaced to the UI
    for f in BACKEND.rglob("*.py"):
        body = f.read_text(encoding="utf-8", errors="replace")
        for m in BACKEND_DETAIL.finditer(body):
            raw = m.group(1) or m.group(2) or ""
            c = clean_backend(raw)
            if len(c) >= 3 and ALPHA.search(c) and not c.startswith("/"):
                letters = sum(ch.isalpha() for ch in c)
                if letters / max(len(c), 1) >= 0.45:
                    strings.append(c)

    seen, uniq = set(), []
    for s in strings:
        if s.lower() in seen:
            continue
        seen.add(s.lower())
        uniq.append(s)
    uniq.sort()

    (ROOT / "i18n_backlog.json").write_text(
        json.dumps({"strings": uniq}, ensure_ascii=False, indent=1), encoding="utf-8")

    shard_dir = ROOT / "i18n_shards"
    shard_dir.mkdir(exist_ok=True)
    n = 6
    size = (len(uniq) + n - 1) // n
    for i in range(n):
        part = uniq[i * size:(i + 1) * size]
        (shard_dir / f"shard_{i:02d}.json").write_text(
            json.dumps({"strings": part}, ensure_ascii=False, indent=1), encoding="utf-8")
        print(f"shard_{i:02d}: {len(part)}")

    print(f"backlog total: {len(uniq)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

