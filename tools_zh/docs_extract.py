#!/usr/bin/env python3
"""从 mkdocs Markdown 中提取可翻译的散文段落。

设计要点：不整篇重写，只按行提取「散文」单元并编号，翻译后按索引回填，
因此代码块 / 表格 / 链接目标 / 图片路径天然不会被破坏。

排除：
  - 围栏代码块（``` 与 ~~~，含 mermaid / bash / text）
  - 表格行与分隔行
  - 纯图片行、纯 HTML 标签行
  - 目录/链接定义、短代码
  - 空行、纯符号行

输出：docs_i18n/segments/<batch>.json
      { "files": [ {"path":..., "segments":[{"i":0,"text":"..."}]} ] }
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs_i18n" / "segments"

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


def extract(path: Path, root: Path) -> dict:
    lines = path.read_text(encoding="utf-8").splitlines()
    in_fence = False
    fence_marker = None
    segs = []

    for raw in lines:
        m = FENCE.match(raw)
        if m:
            marker = m.group(1)
            if not in_fence:
                in_fence = True
                fence_marker = marker
            elif marker == fence_marker:
                in_fence = False
                fence_marker = None
            continue
        if in_fence:
            continue

        line = raw
        hm = HEADING.match(line.strip())
        if hm:
            text = hm.group(2).strip()
            # 去掉标题尾部锚点 {#id}
            text = re.sub(r"\s*\{#[^}]*\}\s*$", "", text)
            if text and re.search(r"[A-Za-z]{2,}", text):
                segs.append({"i": len(segs), "text": text, "kind": "heading"})
            continue

        if is_prose(line):
            segs.append({"i": len(segs), "text": line.strip(), "kind": "prose"})

    return {"path": str(path.relative_to(root)).replace("\\", "/"), "segments": segs}


def main() -> int:
    targets = []
    for d in ("Manual-Lite", "Workbook"):
        targets += sorted((ROOT / d).rglob("*.md"))

    OUT.mkdir(parents=True, exist_ok=True)

    # 按目录分批：每批控制在 ~120 个段落，便于单个子代理完成
    batches = []
    cur = []
    cur_n = 0
    for p in targets:
        info = extract(p, ROOT)
        n = len(info["segments"])
        if cur and cur_n + n > 260:
            batches.append(cur)
            cur, cur_n = [], 0
        cur.append(info)
        cur_n += n
    if cur:
        batches.append(cur)

    total_segs = 0
    manifest = []
    for idx, b in enumerate(batches):
        name = f"batch_{idx:02d}.json"
        (OUT / name).write_text(
            json.dumps({"files": b}, ensure_ascii=False, indent=1), encoding="utf-8")
        seg_n = sum(len(f["segments"]) for f in b)
        total_segs += seg_n
        words = sum(len(s["text"].split()) for f in b for s in f["segments"])
        manifest.append({"batch": name, "files": len(b), "segments": seg_n, "words": words})
        print(f"{name}: {len(b):2d} files, {seg_n:4d} segments, {words:6d} words")

    (ROOT / "docs_i18n" / "manifest.json").write_text(
        json.dumps({"batches": manifest, "total_segments": total_segs},
                   ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"\ntotal: {len(targets)} files, {total_segs} segments, {len(batches)} batches")
    return 0


if __name__ == "__main__":
    sys.exit(main())
