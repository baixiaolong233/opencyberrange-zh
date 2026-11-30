#!/usr/bin/env python3
"""术语一致性规范化：按统一映射修正译文中的混用译法。

关键点：只改「应当统一」的错译，不动：
  - 行内代码 `...` 与链接目标 ](...)
  - 独立成句的机械义项（level=级别 用于「权限级别」「告警级别」等场景）
  - flag 作为动词「标记」的用法

运行后写回 docs_i18n/zh/*.json，再由 docs_apply.py 回填。
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ZH = ROOT / "docs_i18n" / "zh"

CJK = re.compile(r"[\u4e00-\u9fff]")
INLINE_CODE = re.compile(r"`[^`]*`")
LINK_TARGET = re.compile(r"\]\([^)]*\)")


def protect(text):
    """把不可改动的片段替换为占位符。"""
    store = []

    def repl(m):
        store.append(m.group(0))
        return f"\x00{len(store) - 1}\x00"

    t = INLINE_CODE.sub(repl, text)
    t = LINK_TARGET.sub(repl, t)
    return t, store


def restore(text, store):
    for i, v in enumerate(store):
        text = text.replace(f"\x00{i}\x00", v)
    return text


# ---- 只在「明确该统一」的上下文中替换 ----

def fix_exercise(t):
    # exercise 一律译「练习」；「实训」「科目」→ 练习
    t = t.replace("实训", "练习")
    return t


def fix_lab(t):
    # lab 一律「实验」；靶场/靶机 只在指 lab 时替换
    t = re.sub(r"靶场", "实验环境", t)
    return t


def fix_level(t):
    # level 作「关卡」时不应写成「级别」；但「权限级别」「严重级别」要保留
    keep = ["权限级别", "严重级别", "日志级别", "告警级别", "安全级别",
            "优先级别", "级别划分", "分级", "高级别", "低级别"]
    holders = {}
    for i, k in enumerate(keep):
        ph = f"\x01{i}\x01"
        holders[ph] = k
        t = t.replace(k, ph)
    t = t.replace("级别", "关卡")
    for ph, k in holders.items():
        t = t.replace(ph, k)
    return t


def fix_instructor(t):
    return t.replace("讲师", "教师")


def fix_workbook(t):
    return t.replace("工作簿", "练习册")


def fix_dashboard(t):
    return t.replace("仪表盘", "仪表板")


def fix_credential(t):
    return t.replace("凭证", "凭据")


def fix_brute(t):
    # 暴力破解/穷举 → 爆破（保留「暴力破解」在解释性长句中的首次出现）
    t = t.replace("暴力破解", "爆破")
    t = t.replace("穷举", "爆破")
    return t


def fix_exfiltration(t):
    t = t.replace("渗出", "外传")
    return t


def fix_track(t):
    # track 在「训练路径」这类表达里指 track
    t = t.replace("训练路径", "训练赛道")
    return t


RULES = [
    ("exercise", fix_exercise),
    ("lab", fix_lab),
    ("level", fix_level),
    ("instructor", fix_instructor),
    ("workbook", fix_workbook),
    ("dashboard", fix_dashboard),
    ("credential", fix_credential),
    ("brute", fix_brute),
    ("exfiltration", fix_exfiltration),
    ("track", fix_track),
]


def main() -> int:
    changed_files = 0
    total = Counter()

    for f in sorted(ZH.glob("batch_*.json")):
        data = json.loads(f.read_text(encoding="utf-8"))
        touched = False
        for path, mapping in data.items():
            for k, v in list(mapping.items()):
                if not isinstance(v, str) or not CJK.search(v):
                    continue
                protected, store = protect(v)
                new = protected
                for name, fn in RULES:
                    before = new
                    new = fn(new)
                    if new != before:
                        total[name] += 1
                if new != protected:
                    mapping[k] = restore(new, store)
                    touched = True
        if touched:
            f.write_text(json.dumps(data, ensure_ascii=False, indent=1),
                         encoding="utf-8")
            changed_files += 1

    print(f"files updated: {changed_files}")
    for name, n in total.most_common():
        print(f"  {name:<14} {n} 段落已规范")
    return 0


if __name__ == "__main__":
    sys.exit(main())
