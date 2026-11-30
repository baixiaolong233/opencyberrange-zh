#!/usr/bin/env python3
"""修复上一轮规范化引入的过度纠正。

问题：level 规范化时把「访问级别」「权限级别」等（access level / privilege level）
误改成「访问关卡」。关卡只适用于 track 内的 level 概念。

本脚本扫描所有「……关卡」且语义不是 track-level 的实例并改回「级别」。
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ZH = ROOT / "docs_i18n" / "zh"

# 「X关卡」中 X 表示「权限/访问/认证」类语义时，应为「X级别」
BAD = re.compile(
    r"(访问|权限|认证|安全|严重|优先|信任|服务|账户|凭据|授权|读|写)关卡"
)
# 保留：赛道关卡、关卡内、关卡编号等 track-level 用法
OK = re.compile(r"(赛道|课程|关卡内|关卡编号|关卡中|关卡列表|关卡卡片|关卡详情)")


def main():
    fixed = Counter()
    files = 0
    for f in sorted(ZH.glob("batch_*.json")):
        data = json.loads(f.read_text(encoding="utf-8"))
        touched = False
        for path, mapping in data.items():
            for k, v in list(mapping.items()):
                if not isinstance(v, str) or "关卡" not in v:
                    continue
                new = BAD.sub(lambda m: m.group(1) + "级别", v)
                if new != v:
                    mapping[k] = new
                    touched = True
                    for m in BAD.finditer(v):
                        fixed[m.group(0)] += 1
        if touched:
            f.write_text(json.dumps(data, ensure_ascii=False, indent=1), encoding="utf-8")
            files += 1

    print(f"files updated: {files}")
    for k, n in fixed.most_common():
        print(f"  {k} -> {k[:-2]}级别   ×{n}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
