#!/usr/bin/env python3
"""把译文按索引回填到 Markdown 原文。

输入：docs_i18n/segments/batch_XX.json        （原文段落，含 path 与 i）
      docs_i18n/zh/batch_XX.json              （译文，{path: {i: 译文}}）
输出：原地改写 Manual-Lite/ 与 Workbook/ 下的 .md

回填只替换「被提取过的行」，其余行（代码块、表格、链接定义、空行）逐字节保留，
因此 Markdown 结构不会被破坏。
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SEG = ROOT / "docs_i18n" / "segments"
ZH = ROOT / "docs_i18n" / "zh"

FENCE = re.compile(r"^\s*(```|~~~)")
HEADING = re.compile(r"^(#{1,6})\s+(.*)$")
TABLE_ROW = re.compile(r"^\s*\|")
ADMONITION = re.compile(r"^\s*!!!")


def is_prose(line: str) -> bool:
    s = line.strip()
    if not s:
        return False
    if TABLE_ROW.match(s) or ADMONITION.match(s):
        return False
    if s.startswith("<") and s.endswith(">"):
        return False
    if re.fullmatch(r"[=\-*_~`|>#\s]+", s):
        return False
    if s.startswith("[") and "]:" in s:
        return False
    if not re.search(r"[A-Za-z]{2,}", s):
        return False
    return True


def code_fingerprint(lines) -> list:
    """记录所有围栏代码块的首行，用于校验结构未损。"""
    out = []
    in_fence = False
    for raw in lines:
        m = FENCE.match(raw)
        if m and not in_fence:
            in_fence = True
            out.append(raw.strip())
        elif m and in_fence:
            in_fence = False
    return out


def apply_file(rel: str, mapping: dict, stats: dict) -> list:
    path = ROOT / rel
    lines = path.read_text(encoding="utf-8").splitlines()
    before_fp = code_fingerprint(lines)
    before_count = len(lines)

    in_fence = False
    fence_marker = None
    idx = 0
    out = []

    for raw in lines:
        m = FENCE.match(raw)
        if m:
            marker = m.group(1)
            if not in_fence:
                in_fence, fence_marker = True, marker
            elif marker == fence_marker:
                in_fence, fence_marker = False, None
            out.append(raw)
            continue
        if in_fence:
            out.append(raw)
            continue

        stripped = raw.strip()
        hm = HEADING.match(stripped)
        if hm:
            text = re.sub(r"\s*\{#[^}]*\}\s*$", "", hm.group(2).strip())
            if text and re.search(r"[A-Za-z]{2,}", text):
                zh = mapping.get(str(idx))
                if zh:
                    level = hm.group(1)
                    suffix = re.search(r"\s*(\{#[^}]*\})\s*$", hm.group(2).strip())
                    out.append(f"{level} {zh}" + (f" {suffix.group(1)}" if suffix else ""))
                    stats["replaced"] += 1
                else:
                    out.append(raw)
                    stats["missing"] += 1
                idx += 1
                continue
            out.append(raw)
            continue

        if is_prose(raw):
            zh = mapping.get(str(idx))
            if zh:
                # 保留原有行内缩进（列表/段落）
                indent = raw[: len(raw) - len(raw.lstrip())]
                out.append(indent + zh.strip())
                stats["replaced"] += 1
            else:
                out.append(raw)
                stats["missing"] += 1
            idx += 1
            continue

        out.append(raw)

    after_fp = code_fingerprint(out)
    if before_fp != after_fp:
        stats["code_changed"].append(rel)

    path.write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
    stats["lines_delta"].append(len(out) - before_count)
    return out


def main() -> int:
    only = sys.argv[1] if len(sys.argv) > 1 else None

    stats = {"replaced": 0, "missing": 0, "files": 0,
             "code_changed": [], "lines_delta": []}
    missing_report = []

    for batch in sorted(SEG.glob("batch_*.json")):
        if only and only not in batch.name:
            continue
        zh_path = ZH / batch.name
        if not zh_path.exists():
            continue
        src = json.loads(batch.read_text(encoding="utf-8"))
        zh = json.loads(zh_path.read_text(encoding="utf-8"))

        for f in src["files"]:
            rel = f["path"]
            mapping = zh.get(rel)
            if not mapping:
                continue
            if len(mapping) < len(f["segments"]):
                missing_report.append((rel, len(f["segments"]) - len(mapping)))
            apply_file(rel, mapping, stats)
            stats["files"] += 1

    print(f"files rewritten : {stats['files']}")
    print(f"segments replaced: {stats['replaced']}")
    print(f"segments missing : {stats['missing']}")
    if stats["code_changed"]:
        print(f"!! CODE FENCE CHANGED in: {stats['code_changed']}")
    non_zero = [d for d in stats["lines_delta"] if d != 0]
    print(f"files with line-count change: {len(non_zero)}")
    if missing_report:
        print(f"files with incomplete translations: {len(missing_report)}")
        for rel, n in missing_report[:10]:
            print(f"   {rel}: {n} segments untranslated")
    return 0


if __name__ == "__main__":
    sys.exit(main())
