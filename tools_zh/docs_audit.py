#!/usr/bin/env python3
"""译文质量审计：术语一致性、未译残留、语气与标点规范。

只读，不改文件。输出可直接定位的问题清单。
"""
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ZH = ROOT / "docs_i18n" / "zh"

CJK = re.compile(r"[\u4e00-\u9fff]")

# 应当统一的核心术语：英文 → 期望中文
TERMS = {
    "exercise": ["练习", "实验", "实训", "科目"],
    "lab": ["实验", "实验室", "靶机", "靶场"],
    "track": ["赛道", "方向", "路径", "模块"],
    "level": ["关卡", "级别", "等级"],
    "course": ["课程"],
    "instructor": ["教师", "讲师", "老师"],
    "student": ["学生", "学员"],
    "flag": ["Flag", "旗帜", "标记"],
    "hint": ["提示"],
    "workbook": ["练习册", "工作簿", "手册"],
    "dashboard": ["仪表板", "仪表盘", "控制台"],
    "scoreboard": ["排行榜", "计分板", "积分榜"],
    "achievement": ["成就"],
    "badge": ["徽章"],
    "session": ["会话"],
    "peer": ["对端", "节点"],
    "deployment": ["部署"],
    "prerequisite": ["前置条件", "先决条件", "前提条件"],
    "spawn": ["拉起", "启动", "生成"],
    "enumeration": ["枚举"],
    "exploitation": ["利用"],
    "reconnaissance": ["侦察"],
    "privilege escalation": ["提权", "权限提升"],
    "credential": ["凭据", "凭证", "认证信息"],
    "payload": ["载荷", "攻击载荷"],
    "wordlist": ["字典", "词表", "单词列表"],
    "brute force": ["爆破", "暴力破解", "穷举"],
    "firewall": ["防火墙"],
    "forensics": ["取证"],
    "exfiltration": ["外传", "外泄", "渗出", "窃取"],
}


def load_all():
    """返回 [(batch, path, i, en, zh)]，en 需从 segments 重新取。"""
    SEG = ROOT / "docs_i18n" / "segments"
    rows = []
    for seg_file in sorted(SEG.glob("batch_*.json")):
        zh_file = ZH / seg_file.name
        if not zh_file.exists():
            continue
        src = json.loads(seg_file.read_text(encoding="utf-8"))
        zh = json.loads(zh_file.read_text(encoding="utf-8"))
        for f in src["files"]:
            p = f["path"]
            m = zh.get(p, {})
            for s in f["segments"]:
                k = str(s["i"])
                if k in m:
                    rows.append((seg_file.stem, p, s["i"], s["text"], m[k]))
    return rows


def main():
    import io
    report = []

    def out(*a):
        s = " ".join(str(x) for x in a)
        print(s)
        report.append(s)

    rows = load_all()
    out(f"已载入译文段落：{len(rows)}\n")

    # ---------- 1. 术语一致性 ----------
    print("=" * 70)
    print("1. 术语一致性（同一英文词出现多种译法 = 需要统一）")
    print("=" * 70)
    incons = []
    for en_term, variants in TERMS.items():
        pat = re.compile(r"\b" + re.escape(en_term) + r"s?\b", re.I)
        counts = Counter()
        samples = defaultdict(list)
        for _, p, _, en, zh in rows:
            if not pat.search(en):
                continue
            for v in variants:
                if v in zh:
                    counts[v] += 1
                    if len(samples[v]) < 2:
                        samples[v].append((p, en[:60], zh[:60]))
        used = {v: c for v, c in counts.items() if c >= 1}
        if len(used) >= 2:
            incons.append((en_term, used, samples))
            vs = "  ".join(f"{v}×{c}" for v, c in sorted(used.items(), key=lambda x: -x[1]))
            print(f"\n  [{en_term}]  {vs}")
            for v, exs in samples.items():
                if used.get(v):
                    p, e, z = exs[0]
                    print(f"     {v:<6} ← {Path(p).name}: {z[:56]}")

    print(f"\n不一致术语数：{len(incons)}")

    # ---------- 2. 未译残留 ----------
    print("\n" + "=" * 70)
    print("2. 未译残留（长英文段落却几乎没有中文）")
    print("=" * 70)
    untrans = []
    for _, p, i, en, zh in rows:
        if len(en) < 40:
            continue
        cjk = len(CJK.findall(zh))
        letters = len(re.findall(r"[A-Za-z]", zh))
        if cjk == 0 or (letters > 0 and cjk / max(cjk + letters, 1) < 0.20):
            untrans.append((p, i, en[:70], zh[:70]))
    print(f"疑似未译：{len(untrans)}")
    for u in untrans[:15]:
        print(f"  {Path(u[0]).name}:{u[1]}")
        print(f"     EN {u[2]}")
        print(f"     ZH {u[3]}")

    # ---------- 3. 语气：您 ----------
    print("\n" + "=" * 70)
    print("3. 语气与标点")
    print("=" * 70)
    nin = [(p, i, zh) for _, p, i, _, zh in rows if "您" in zh]
    print(f"使用「您」的段落：{len(nin)}（规范要求「你」）")
    for x in nin[:8]:
        print(f"  {Path(x[0]).name}:{x[1]}  {x[2][:60]}")

    halfwidth = [(p, i, zh) for _, p, i, _, zh in rows
                 if re.search(r"[\u4e00-\u9fff],|[\u4e00-\u9fff]\.(?!\w)", zh)]
    print(f"\n中文后用半角逗号/句号的段落：{len(halfwidth)}")
    for x in halfwidth[:8]:
        print(f"  {Path(x[0]).name}:{x[1]}  {x[2][:60]}")

    # ---------- 4. 中文引号混用 ----------
    print("\n" + "=" * 70)
    print("4. 引号风格（规范要求「」，避免与 Markdown 冲突）")
    print("=" * 70)
    curly = [(p, i, zh) for _, p, i, _, zh in rows if "“" in zh or "”" in zh]
    corner = [(p, i, zh) for _, p, i, _, zh in rows if "「" in zh]
    print(f"使用 “ ”（弯引号）：{len(curly)}")
    print(f"使用 「」：{len(corner)}")
    for x in curly[:8]:
        print(f"  {Path(x[0]).name}:{x[1]}  {x[2][:60]}")

    return 0


if __name__ == "__main__":
    sys.exit(main())
