# -*- coding: utf-8 -*-
import json, re, io, sys
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
p = r"D:\Documents\deepseek-harness\default-workspace\OpenCyberRange\ocr\i18n_zh\part_01.json"
d = json.load(open(p, encoding="utf-8"))
print("keys:", len(d))

tokens = re.compile(r"\{\{.*?\}\}|\{[^}]*\}|%[sd]|&[a-z]+;|--[a-z][a-z-]+|/[a-z0-9_./-]{2,}|[A-Za-z0-9_.-]+\.(?:json|yaml|yml|md|zip|py|sh|conf)|[A-Za-z_]+_[A-Za-z_]+")
bad = []
for k, v in d.items():
    for m in sorted(set(tokens.findall(k))):
        if m not in v:
            bad.append((k, v, m))
print("possible dropped tokens:", len(bad))
for b in bad:
    print("   ", b)

lead = [(k, v) for k, v in d.items() if k[:1] in "+-*" and not v.startswith(k[0])]
print("dropped leading symbol:", lead)

trail = [(k, v) for k, v in d.items() if k.rstrip().endswith(".") and not v.rstrip().endswith(("\u3002", "."))]
print("trailing full stop lost:", trail)

# ASCII-only values (untranslated leftovers, excluding allowed proper nouns)
allowed = {"Mac App Store"}
ascii_only = [(k, v) for k, v in d.items() if not re.search(r"[\u4e00-\u9fff]", v) and v not in allowed]
print("ascii-only values:", len(ascii_only))
for a in ascii_only:
    print("   ", a)

# quotes balance
for k, v in d.items():
    if k.count('"') != v.count('"') and v.count('"'):
        print("quote count differs:", (k, v))
print("done")
