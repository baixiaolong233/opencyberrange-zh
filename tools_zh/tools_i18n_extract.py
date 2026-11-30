#!/usr/bin/env python3
"""Extract user-visible English UI strings from the Vue frontend (v2).

Parses each SFC properly: <template> region text nodes and copy attributes,
plus JS string literals in the <script> region that look like user-facing copy.

Writes i18n_inventory.json  -> {key: {count, files[]}}
"""
import json
import re
import sys
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "platform" / "frontend" / "src"

TEMPLATE_RE = re.compile(r"<template(\s[^>]*)?>(.*)</template>", re.S)
SCRIPT_RE = re.compile(r"<script(\s[^>]*)?>(.*?)</script>", re.S)

# copy-bearing attributes in templates
COPY_ATTR_RE = re.compile(
    r':?\b(placeholder|title|aria-label|alt|label|confirm-text|empty-text|'
    r'loading-text|error-text|hint|tooltip|description|summary|caption)'
    r'\s*=\s*(["\'])((?:(?!\2).){2,240})\2',
    re.S,
)

# JS string literal (single, double, backtick); no newlines inside for '' and ""
JS_STR_RE = re.compile(
    r"""(?<![\\\w])("((?:[^"\\\n]|\\.){2,240})"|'((?:[^'\\\n]|\\.){2,240})'|`((?:[^`\\$]|\\.){2,240})`)"""
)

ALNUM = re.compile(r"[A-Za-z]")
WORD2 = re.compile(r"[A-Za-z]{2,}")
# things that are clearly not prose
NOT_PROSE = re.compile(
    r"^(https?://|/|\.|#|\$|@|~)|[{}<>]|=>|::|\bpx\b|\bvar\(|\d+px|"
    r"^(GET|POST|PUT|DELETE|PATCH|PASS|FAIL|OK)$|^[a-z0-9_-]+$|"
    r"\.(js|vue|py|sh|yml|yaml|json|md|png|svg|css|html|conf)$|"
    r"^(true|false|null|undefined|none)$",
    re.I,
)
# known technical tokens that are fine to keep untranslated (skip from dict)
TECH_KEEP = re.compile(
    r"^(OpenCyberRange|RangeBox|UbuntuBox|WireGuard|Docker|Kali|nginx|PostgreSQL|"
    r"FastAPI|Vue\.js|Vite|systemd|iptables|SSH|VPN|TLS|HTTPS|HTTP|SQL|XSS|CSRF|"
    r"SSRF|RCE|IDOR|JWT|MFA|TOTP|API|URL|URI|JSON|YAML|CSV|PDF|PNG|SVG|UTF-8|"
    r"Windows|Linux|Ubuntu|Debian|macOS|Firefox|Chrome|Edge|Safari)$"
)


def clean(s: str) -> str:
    s = s.replace("&amp;", "&").replace("&lt;", "<").replace("&gt;", ">")
    s = s.replace("&quot;", '"').replace("&#39;", "'").replace("&nbsp;", " ")
    s = re.sub(r"<!--.*?-->", " ", s, flags=re.S)
    s = re.sub(r"\{\{.*?\}\}", " ", s, flags=re.S)   # drop interpolations
    s = re.sub(r"<[^>]+>", " ", s)                    # strip inline tags
    s = re.sub(r"\s+", " ", s)
    return s.strip(" \t\r\n:;,.-鈥撯€?)


def prose(s: str) -> bool:
    if not (2 < len(s) <= 240):
        return False
    if not ALNUM.search(s) or not WORD2.search(s):
        return False
    if NOT_PROSE.search(s):
        return False
    if NOT_PROSE.search(s.split(" ")[0] + " ") and " " not in s:
        return False
    if TECH_KEEP.match(s):
        return False
    # a single lowercase token with no space is code, not copy
    if " " not in s and not s[0].isupper():
        return False
    # reject camelCase / snake_case identifiers
    if re.fullmatch(r"[a-zA-Z][a-zA-Z0-9]*[A-Z][a-zA-Z0-9]*", s):
        return False
    if re.fullmatch(r"[a-z0-9]+(_[a-z0-9]+)+", s):
        return False
    if re.fullmatch(r"[A-Z][a-z]+([A-Z][a-z]+)+", s):
        return False
    # sentences should contain a space or be Title Case words
    return True


def collect_text_nodes(region: str):
    """Yield text between '>' and the next '<'."""
    out = []
    for m in re.finditer(r">([^<>]+)<", region):
        t = m.group(1)
        if "{{" in t:
            # keep the plain-text parts around interpolations
            for part in re.split(r"\{\{.*?\}\}", t, flags=re.S):
                if part.strip():
                    out.append(part)
        else:
            out.append(t)
    return out


def main() -> int:
    inv = defaultdict(lambda: {"count": 0, "files": set()})
    files = sorted(list(SRC.rglob("*.vue")))
    js_files = sorted(p for p in SRC.rglob("*.js"))

    def add(s: str, rel: str):
        s = clean(s)
        if prose(s):
            e = inv[s]
            e["count"] += 1
            e["files"].add(rel)

    for f in files:
        rel = str(f.relative_to(ROOT))
        text = f.read_text(encoding="utf-8", errors="replace")

        tm = TEMPLATE_RE.search(text)
        if tm:
            region = tm.group(2)
            for t in collect_text_nodes(region):
                add(t, rel)
            for m in COPY_ATTR_RE.finditer(region):
                val = m.group(3)
                if not val.startswith(":"):
                    add(val, rel)

        for sm in SCRIPT_RE.finditer(text):
            body = sm.group(2)
            for m in JS_STR_RE.finditer(body):
                add(m.group(2) or m.group(3) or m.group(4) or "", rel)

    for f in js_files:
        rel = str(f.relative_to(ROOT))
        body = f.read_text(encoding="utf-8", errors="replace")
        for m in JS_STR_RE.finditer(body):
            add(m.group(2) or m.group(3) or m.group(4) or "", rel)

    out = {k: {"count": v["count"], "files": sorted(v["files"])}
           for k, v in sorted(inv.items(), key=lambda kv: (-kv[1]["count"], kv[0]))}
    dest = ROOT / "i18n_inventory.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    total_chars = sum(len(k) for k in out)
    print(f"unique strings : {len(out)}")
    print(f"occurrences    : {sum(v['count'] for v in out.values())}")
    print(f"source chars   : {total_chars}")
    print(f"written        : {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

