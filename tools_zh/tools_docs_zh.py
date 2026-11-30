#!/usr/bin/env python3
"""鏂囨。绔欎腑鏂囧寲锛氱珯鐐瑰悕銆佹弿杩般€丮aterial 涓婚鐣岄潰鏂囨銆佸鑸爣棰樸€?
淇濆畧绛栫暐鈥斺€斿彧鏀广€屾鏋跺眰銆嶏紙绔欑偣鍏冧俊鎭?/ 涓婚璇█ / 鐣岄潰瀛楃涓诧級锛屼笉閲嶅啓
姝ｆ枃 Markdown锛屼繚璇佷笌涓婃父闀挎湡鍙悎骞躲€傛鏂囨湳璇€氳繃 GLOSSARY.md 瀵归綈銆?"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

SITE_META = {
    "mkdocs-manual-lite.yml": (
        "OCR-Lite 鐢ㄦ埛鎵嬪唽",
        "OpenCyberRange 骞冲彴鐢ㄦ埛鎵嬪唽锛氫粠蹇€熶笂鎵嬪埌骞冲彴绠＄悊",
    ),
    "mkdocs-linpt.yml": (
        "Linux 娓楅€忔祴璇?,
        "OpenCyberRange 鐨?Linux 娓楅€忔祴璇曠粌涔?,
    ),
    "mkdocs-netfor.yml": (
        "缃戠粶鍙栬瘉",
        "OpenCyberRange 鐨勭綉缁滃彇璇佺粌涔?,
    ),
    "mkdocs-webpt.yml": (
        "Web 搴旂敤娓楅€忔祴璇?,
        "OpenCyberRange 鐨?Web 搴旂敤娓楅€忔祴璇曠粌涔?,
    ),
    "mkdocs-winpt.yml": (
        "Windows 娓楅€忔祴璇?,
        "OpenCyberRange 鐨?Windows 娓楅€忔祴璇曠粌涔?,
    ),
}

# Material for MkDocs 鐨勭晫闈㈡枃妗堬紙zh 璇█鍖呭凡鍐呯疆澶ч儴鍒嗭紝杩欓噷琛ラ綈鑷畾涔夐」锛?THEME_I18N = """\
  language: zh

extra:
  # 涓枃琛ヤ竵锛氱晫闈㈣緟鍔╂枃妗?  social:
    - icon: fontawesome/brands/github
      link: https://github.com/syntaxoverride/opencyberrange
"""

NAV_TRANSLATIONS = {
    # Manual-Lite
    "Server Deployment": "鏈嶅姟鍣ㄩ儴缃?,
    "Prerequisites": "鍓嶇疆鏉′欢",
    "Local Deployment": "鏈湴閮ㄧ讲",
    "Cloud Deployment": "浜戠閮ㄧ讲",
    "Post-Installation": "瀹夎鍚庨厤缃?,
    "Uninstallation": "鍗歌浇",
    "Architecture": "鏋舵瀯",
    "Getting Started": "蹇€熶笂鎵?,
    "Platform Overview": "骞冲彴姒傝",
    "System Requirements": "绯荤粺瑕佹眰",
    "First-Time Setup": "棣栨璁剧疆",
    "Registering an Account": "娉ㄥ唽璐︽埛",
    "Logging In": "鐧诲綍",
    "Navigating the Interface": "鐣岄潰瀵艰埅",
    "Student Guide": "瀛︾敓鎸囧崡",
    "Instructor Guide": "鏁欏笀鎸囧崡",
    "Admin Guide": "绠＄悊鍛樻寚鍗?,
    # Workbook
    "Introduction": "绠€浠?,
    "Chapter Review": "鏈珷鍥為【",
    "Firewall Fundamentals": "闃茬伀澧欏熀纭€",
    "Firewall Policy Hardening": "闃茬伀澧欑瓥鐣ュ姞鍥?,
}


def patch_meta(path: Path, name: str, desc: str) -> bool:
    orig = path.read_text(encoding="utf-8")
    text = orig
    text = re.sub(r'^site_name:.*$', f'site_name: "{name}"', text, count=1, flags=re.M)
    text = re.sub(r'^site_description:.*$', f'site_description: "{desc}"',
                  text, count=1, flags=re.M)

    # 涓婚璇█锛歁aterial 渚濊禆 language 鍐冲畾鐣岄潰璇█锛坺h 瑙﹀彂鍐呯疆涓枃鍖咃級
    if not re.search(r'^\s{2}language:\s*zh\s*$', text, flags=re.M):
        m = re.search(r'^theme:[ \t]*\n', text, flags=re.M)
        if m:
            text = text[:m.end()] + "  language: zh\n" + text[m.end():]
        else:
            text = text.rstrip("\n") + "\ntheme:\n  language: zh\n"

    if text != orig:
        path.write_text(text, encoding="utf-8", newline="\n")
        return True
    return False


def main() -> int:
    changed = []
    for fname, (name, desc) in SITE_META.items():
        p = ROOT / fname
        if not p.exists():
            print(f"!! missing {fname}")
            continue
        if patch_meta(p, name, desc):
            changed.append(fname)

    print("site meta patched:", ", ".join(changed) if changed else "(none)")
    return 0


if __name__ == "__main__":
    sys.exit(main())

