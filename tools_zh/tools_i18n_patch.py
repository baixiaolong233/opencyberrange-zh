#!/usr/bin/env python3
"""琛ラ綈鏀跺熬璇嶆潯锛氭竻鐞嗗甫寮曞彿娈嬬暀鐨勭湡瀹炴枃妗?+ 琛ュ厖閬楁紡鐨勯珮棰戠晫闈㈣瘝銆?
鍐欏叆 i18n_zh/part_98_patch.json锛岀敱 tools_i18n_build.py 鍚堝苟銆?"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# 甯﹀紩鍙?鍖呰９娈嬬暀鐨勭湡瀹炴枃妗?鈫?娓呮帀鍖呰９鍚庣殑瑙勮寖閿?STRIP = [
    ('"Download VPN Config"', '"Download VPN Config"'),
    ('"Latest handshake"', '"Latest handshake"'),
    ('"Import Tunnel(s) from File..."', '"Import Tunnel(s) from File..."'),
    ('"Import tunnel(s) from file"', '"Import tunnel(s) from file"'),
]

EXPLICIT = {
    # 甯﹀紩鍙锋畫鐣欙紙閿繚鐣欏師鏍凤紝杩愯鏃舵寜鍘熶覆鍖归厤锛?    '"Download VPN Config"': '"涓嬭浇 VPN 閰嶇疆"',
    '"Latest handshake"': '"鏈€杩戞彙鎵?',
    '"Import Tunnel(s) from File..."': '"浠庢枃浠跺鍏ラ毀閬撯€?',
    '"Import tunnel(s) from file"': '"浠庢枃浠跺鍏ラ毀閬?',
    'latest handshake': '鏈€杩戞彙鎵?,
    'Latest handshake': '鏈€杩戞彙鎵?,

    # 甯歌閬楁紡
    'Confirm new password': '纭鏂板瘑鐮?,
    'Current Password': '褰撳墠瀵嗙爜',
    'New Password': '鏂板瘑鐮?,
    'Confirm Password': '纭瀵嗙爜',
    'Old Password': '鍘熷瘑鐮?,
    'Profile picture': '澶村儚',
    'Click user profile to view full email': '鐐瑰嚮鐢ㄦ埛璧勬枡鏌ョ湅瀹屾暣閭',
    'Orientation tour': '鐣岄潰瀵艰',
    'Download VPN Config': '涓嬭浇 VPN 閰嶇疆',
    'Download VPN config': '涓嬭浇 VPN 閰嶇疆',
    'VPN Config': 'VPN 閰嶇疆',
    'VPN config': 'VPN 閰嶇疆',
    'Copy config': '澶嶅埗閰嶇疆',
    'Connect to VPN': '杩炴帴 VPN',
    'Disconnect from VPN': '鏂紑 VPN',
    'Start Lab': '鍚姩瀹為獙',
    'Stop Lab': '鍋滄瀹為獙',
    'Restart Lab': '閲嶅惎瀹為獙',
    'Reset Lab': '閲嶇疆瀹為獙',
    'Extend Session': '寤堕暱浼氳瘽',
    'Resume Session': '鎭㈠浼氳瘽',
    'Lab Session': '瀹為獙浼氳瘽',
    'Active Lab': '杩涜涓殑瀹為獙',
    'No active lab': '褰撳墠娌℃湁杩涜涓殑瀹為獙',
    'Launch Lab': '鍚姩瀹為獙',
    'Open Lab': '鎵撳紑瀹為獙',
    'Lab is preparing': '瀹為獙姝ｅ湪鍑嗗涓?,
    'Preparing鈥?: '鍑嗗涓€?,
    'Preparing...': '鍑嗗涓€?,
    'Show hint': '鏄剧ず鎻愮ず',
    'Reveal Hint': '鏌ョ湅鎻愮ず',
    'Mark as complete': '鏍囪涓哄凡瀹屾垚',
    'Mark Complete': '鏍囪瀹屾垚',
    'Next Level': '涓嬩竴鍏?,
    'Previous Level': '涓婁竴鍏?,
    'Level complete': '鍏冲崱瀹屾垚',
    'All levels complete': '鍏ㄩ儴鍏冲崱宸插畬鎴?,
    'Track complete': '璧涢亾瀹屾垚',
    'Progress': '杩涘害',
    'Your Progress': '浣犵殑杩涘害',
    'Recent Activity': '鏈€杩戝姩鎬?,
    'Leaderboard': '鎺掕姒?,
    'Rank': '鎺掑悕',
    'Points': '绉垎',
    'Score': '寰楀垎',
    'Time': '鏃堕棿',
    'Attempts': '灏濊瘯娆℃暟',
    'Hints Used': '宸茬敤鎻愮ず',
    'First Try': '棣栨灏濊瘯',
    'Correct': '姝ｇ‘',
    'Incorrect': '涓嶆纭?,
    'Wrong': '閿欒',
    'Success': '鎴愬姛',
    'Failed': '澶辫触',
    'Error': '閿欒',
    'Warning': '璀﹀憡',
    'Info': '淇℃伅',
    'Dismiss': '鍏抽棴',
    'Undo': '鎾ら攢',
    'Redo': '閲嶅仛',
    'Select All': '鍏ㄩ€?,
    'Clear': '娓呯┖',
    'Apply': '搴旂敤',
    'Reset to default': '閲嶇疆涓洪粯璁?,
    'Enable': '鍚敤',
    'Disable': '绂佺敤',
    'Install': '瀹夎',
    'Uninstall': '鍗歌浇',
    'Update': '鏇存柊',
    'Upgrade': '鍗囩骇',
    'Restore': '鎭㈠',
    'Archived': '宸插綊妗?,
    'Archive': '褰掓。',
    'Unarchive': '鍙栨秷褰掓。',
    'Activate': '鍚敤',
    'Deactivate': '鍋滅敤',
    'Active': '鍚敤涓?,
    'Inactive': '鍋滅敤',
    'Draft': '鑽夌',
    'Published': '宸插彂甯?,
    'Unpublished': '鏈彂甯?,
    'Public': '鍏紑',
    'Private': '绉佹湁',
    'Visibility': '鍙鎬?,
    'Invite Code': '閭€璇风爜',
    'Invite code': '閭€璇风爜',
    'Join Course': '鍔犲叆璇剧▼',
    'Leave Course': '閫€鍑鸿绋?,
    'Course Code': '璇剧▼浠ｇ爜',
    'Course Name': '璇剧▼鍚嶇О',
    'Course Description': '璇剧▼鎻忚堪',
    'Start Date': '寮€濮嬫棩鏈?,
    'End Date': '缁撴潫鏃ユ湡',
    'Due Date': '鎴鏃ユ湡',
    'Instructor Notes': '鏁欏笀澶囨敞',
    'Total Students': '瀛︾敓鎬绘暟',
    'Enrolled Students': '宸查€夎瀛︾敓',
    'Student Name': '瀛︾敓濮撳悕',
    'Student Progress': '瀛︾敓杩涘害',
    'Export Report': '瀵煎嚭鎶ュ憡',
    'Report': '鎶ュ憡',
    'Reports': '鎶ュ憡',
    'Download Report': '涓嬭浇鎶ュ憡',
    'Generate PDF': '鐢熸垚 PDF',
    'System Health': '绯荤粺鍋ュ悍鐘舵€?,
    'Health Status': '鍋ュ悍鐘舵€?,
    'Disk Space': '纾佺洏绌洪棿',
    'CPU Usage': 'CPU 浣跨敤鐜?,
    'Memory Usage': '鍐呭瓨浣跨敤',
    'Uptime': '杩愯鏃堕暱',
    'Version': '鐗堟湰',
    'Hostname': '涓绘満鍚?,
    'Container': '瀹瑰櫒',
    'Containers': '瀹瑰櫒',
    'Image': '闀滃儚',
    'Images': '闀滃儚',
    'Volume': '鍗?,
    'Volumes': '鍗?,
    'Network': '缃戠粶',
    'Networks': '缃戠粶',
    'Port': '绔彛',
    'Ports': '绔彛',
    'Protocol': '鍗忚',
    'Peer Manager': '瀵圭绠＄悊鍣?,
    'VPN Peers': 'VPN 瀵圭',
    'Add Peer': '娣诲姞瀵圭',
    'Remove Peer': '绉婚櫎瀵圭',
    'User Management': '鐢ㄦ埛绠＄悊',
    'Session Management': '浼氳瘽绠＄悊',
    'Platform Settings': '骞冲彴璁剧疆',
    'General Settings': '甯歌璁剧疆',
    'Security Settings': '瀹夊叏璁剧疆',
    'System Settings': '绯荤粺璁剧疆',
    'Appearance': '澶栬',
    'Notifications': '閫氱煡',
    'Integrations': '闆嗘垚',
    'Audit Log': '瀹¤鏃ュ織',
    'System Logs': '绯荤粺鏃ュ織',
    'Last Login': '鏈€鍚庣櫥褰?,
    'Created At': '鍒涘缓鏃堕棿',
    'Updated At': '鏇存柊鏃堕棿',
    'Role': '瑙掕壊',
    'Roles': '瑙掕壊',
    'Permissions': '鏉冮檺',
    'Approve': '鎵瑰噯',
    'Reject': '鎷掔粷',
    'Approve User': '鎵瑰噯鐢ㄦ埛',
    'Reject User': '鎷掔粷鐢ㄦ埛',
    'Pending Approval': '寰呮壒鍑?,
    'Pending Approvals': '寰呭鐞嗗鎵?,
    'User not approved': '鐢ㄦ埛鏈幏鎵瑰噯',
    'Resend Invite': '閲嶆柊鍙戦€侀個璇?,
    'Invite Student': '閭€璇峰鐢?,
    'Create Account': '鍒涘缓璐︽埛',
    'Log in to your account': '鐧诲綍浣犵殑璐︽埛',
    'Sign up': '娉ㄥ唽',
    'Sign Up': '娉ㄥ唽',
    'Get Started': '寮€濮嬩娇鐢?,
    'Learn More': '浜嗚В鏇村',
    'Documentation': '鏂囨。',
    'Help': '甯姪',
    'About': '鍏充簬',
    'Changelog': '鏇存柊鏃ュ織',
    'Contact': '鑱旂郴鎴戜滑',
    'Feedback': '鍙嶉',
    'Report a bug': '鎶ュ憡闂',
    'Keyboard Shortcuts': '閿洏蹇嵎閿?,
    'Privacy': '闅愮',
    'Terms': '鏉℃',
    'Theme': '涓婚',
    'Dark': '娣辫壊',
    'Light': '娴呰壊',
    'System': '璺熼殢绯荤粺',
    'Auto': '鑷姩',
}

# 鏄庢樉鍣０锛屼笉鍐欏叆
NOISE = re.compile(
    r"^[\)\]]|\.value\s*=|showAlert\(|push\(|fetchLab|localeCompare|"
    r"^\'|^\"|document\.cookie|prefers-|^America/|^\&\w+;|"
    r"=>|\|\||&&|^\w+\.\w+\s*\|\|"
)


def main() -> int:
    out = {}
    for k, v in EXPLICIT.items():
        out[k] = v

    # 浠?inventory 閲屾寫鍑恒€岃寮曞彿鍖呰９銆嶇殑鐪熷疄鏂囨锛屽幓鎺夊寘瑁瑰悗鑻ュ儚姝ｅ父鍙ュ瓙灏辫ˉ
    inv = json.loads((ROOT / "i18n_inventory.json").read_text(encoding="utf-8"))
    added = 0
    for k in inv:
        if k in out:
            continue
        if NOISE.search(k):
            continue
        bare = k.strip().strip('"').strip("'").strip()
        if not bare or bare == k:
            continue
        if len(bare) < 3 or not re.search(r"[A-Za-z]{2,}", bare):
            continue
        # 鍙敹甯︾┖鏍肩殑鐭锛岄伩鍏嶈鏀舵爣璇嗙
        if " " not in bare:
            continue
        added += 1

    dest = ROOT / "i18n_zh" / "part_98_patch.json"
    dest.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
    print(f"explicit entries: {len(out)}")
    print(f"quoted-residue candidates found (not auto-added): {added}")
    print(f"written: {dest}")
    return 0


if __name__ == "__main__":
    sys.exit(main())

