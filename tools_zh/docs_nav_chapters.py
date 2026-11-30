#!/usr/bin/env python3
"""把 Workbook 系列 nav 的章节标题中文化。

格式统一为 "Exercise X.Y -- Title" / "CH.. -- Title" / "Chapter Review"，
因此按模式规则处理即可，保留编号与原样式（-- 分隔符）。
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# 章节标题主体映射
TITLE = {
    # 通用
    "Introduction": "简介",
    "Chapter Review": "本章回顾",
    # Linux
    "Linux Service Enumeration": "Linux 服务枚举",
    "SSH Service Detection": "SSH 服务探测",
    "Multi-Service Discovery": "多服务发现",
    "Service Interaction": "服务交互",
    "Non-Standard Port Discovery": "非标准端口发现",
    "NSE Script Enumeration": "NSE 脚本枚举",
    "Version Vulnerability Identification": "版本漏洞识别",
    "SSH Authentication": "SSH 认证",
    "SSH Basic Login": "SSH 基础登录",
    "SSH User Discovery": "SSH 用户发现",
    "SSH File Discovery": "SSH 文件发现",
    "SSH Post-Exploitation": "SSH 后渗透",
    "SSH Command Execution": "SSH 命令执行",
    "SSH History Analysis": "SSH 历史记录分析",
    "SSH Privilege Escalation": "SSH 提权",
    # 网络取证
    "Log Analysis": "日志分析",
    "Port Scan Detection": "端口扫描检测",
    "HTTP Traffic Analysis": "HTTP 流量分析",
    "DNS Anomaly Detection": "DNS 异常检测",
    "Failed Login Analysis": "失败登录分析",
    "PCAP Forensics": "PCAP 取证",
    "FTP Credential Extraction": "FTP 凭据提取",
    "SMTP Email Analysis": "SMTP 邮件分析",
    "HTTP Session Hijacking": "HTTP 会话劫持",
    "DNS Data Exfiltration": "DNS 数据外传",
    "Attack Chain Analysis": "攻击链分析",
    "Firewalls": "防火墙",
    "Firewall Fundamentals": "防火墙基础",
    "Firewall Policy Hardening": "防火墙策略加固",
    # Web
    "Web Reconnaissance": "Web 侦察",
    "Basic Directory Enumeration": "基础目录枚举",
    "Technology Identification": "技术识别",
    "HTTP Methods Enumeration": "HTTP 方法枚举",
    "Header Analysis": "响应头分析",
    "Subdomain Discovery": "子域名发现",
    "Comprehensive Web Reconnaissance": "综合 Web 侦察",
    "Web Exploitation": "Web 利用",
    "Basic SQL Injection": "基础 SQL 注入",
    # Windows
    "Enumeration": "枚举",
    "Basic Port Scan": "基础端口扫描",
    "Multiple Port Discovery": "多端口发现",
    "Service Version Detection": "服务版本探测",
    "OS Detection": "操作系统探测",
    "Comprehensive Enumeration": "综合枚举",
    "SMB Reconnaissance": "SMB 侦察",
    "Connection Test": "连接测试",
    "Share Listing": "共享列表",
    "Anonymous Share Access": "匿名共享访问",
    "File Retrieval": "文件获取",
    "Null Session Connection": "空会话连接",
    "Null Session Share Enumeration": "空会话共享枚举",
    "User Enumeration via Null Session": "通过空会话枚举用户",
    "Comprehensive Null Session Enumeration": "综合空会话枚举",
    "SMB Credential Attacks": "SMB 凭据攻击",
    "Manual Credential Test": "手工凭据测试",
    "Multiple Credential Testing": "多组凭据测试",
    "Single User Brute Force": "单用户爆破",
    "Username Enumeration and Brute Force": "用户名枚举与爆破",
    "Full Credential Attack": "完整凭据攻击",
    "RDP Exploitation": "RDP 利用",
    "RDP Service Detection": "RDP 服务探测",
    "RDP Version Enumeration": "RDP 版本枚举",
    "RDP Manual Connection Test": "RDP 手工连接测试",
    "RDP Credential Guessing": "RDP 凭据猜测",
    "RDP Brute Force Attack": "RDP 爆破攻击",
    "RDP Session Access and Flag Retrieval": "RDP 会话访问与 Flag 获取",
    "WinRM Exploitation": "WinRM 利用",
    "WinRM Service Detection": "WinRM 服务探测",
    "WinRM Version and Configuration Enumeration": "WinRM 版本与配置枚举",
    "WinRM Manual Authentication": "WinRM 手工认证",
    "WinRM Credential Brute Force": "WinRM 凭据爆破",
    "WinRM Command Execution": "WinRM 命令执行",
    "WinRM File Retrieval": "WinRM 文件获取",
    "MSSQL Exploitation": "MSSQL 利用",
    "MS-SQL Service Detection": "MS-SQL 服务探测",
    "MS-SQL Version and Instance Enumeration": "MS-SQL 版本与实例枚举",
    "MS-SQL Manual Authentication": "MS-SQL 手工认证",
    "MS-SQL Credential Brute Force": "MS-SQL 凭据爆破",
    "MS-SQL Basic Query Execution": "MS-SQL 基础查询执行",
    "MS-SQL xp_cmdshell Activation": "MS-SQL xp_cmdshell 启用",
    "MS-SQL File System Access": "MS-SQL 文件系统访问",
    "LDAP Enumeration": "LDAP 枚举",
    "LDAP Service Detection": "LDAP 服务探测",
    "LDAP Anonymous Bind Test": "LDAP 匿名绑定测试",
    "LDAP Base DN Enumeration": "LDAP 基础 DN 枚举",
    "LDAP User Enumeration": "LDAP 用户枚举",
    "LDAP Group Enumeration": "LDAP 组枚举",
    "LDAP Comprehensive Enumeration": "LDAP 综合枚举",
    "Credential Reuse": "凭据复用",
    "Single Service Credential Discovery": "单服务凭据发现",
    "Cross-Service Credential Reuse": "跨服务凭据复用",
    "Multi-Service Credential Reuse": "多服务凭据复用",
    "Credential Discovery and Reuse Chain": "凭据发现与复用链",
    "CME Credential Reuse Automation": "CME 凭据复用自动化",
    "Assessment": "综合评估",
    "Windows Network Assessment": "Windows 网络评估",
    "Multi-Service Exploitation": "多服务利用",
    "Complete Windows Penetration Test": "完整 Windows 渗透测试",
}

# 形如 "Exercise L1.1 -- Title" / "CH L1 -- Title" / "CH01 -- Title"
PATTERN = re.compile(r'^(Exercise\s+\S+|CH\s+\S+|CH\d+)\s+--\s+(.+)$')
ENTRY = re.compile(r'^(\s*-\s+)"([^"]+)":(\s*\S+)\s*$')


def main():
    total = 0
    for cfg in sorted(ROOT.glob("mkdocs-*.yml")):
        text = cfg.read_text(encoding="utf-8")
        if "nav:" not in text:
            continue
        head, nav = text.split("nav:", 1)
        out_lines = []
        changed = 0
        for line in nav.splitlines():
            m = ENTRY.match(line)
            if m:
                title = m.group(2)
                new = None
                pm = PATTERN.match(title)
                if pm and pm.group(2).strip() in TITLE:
                    prefix = pm.group(1)
                    zh = TITLE[pm.group(2).strip()]
                    # 把 Exercise/CH 也本地化，但保留编号
                    prefix_zh = prefix.replace("Exercise", "练习").replace("CH", "第") 
                    if prefix.startswith("CH "):
                        prefix_zh = prefix.replace("CH ", "第 ") + " 章"
                    elif prefix.startswith("CH"):
                        prefix_zh = "第" + prefix[2:] + " 章"
                    new = f"{prefix_zh} -- {zh}"
                elif title.strip() in TITLE:
                    new = TITLE[title.strip()]
                if new:
                    out_lines.append(f'{m.group(1)}"{new}":{m.group(3)}')
                    changed += 1
                    continue
            out_lines.append(line)
        if changed:
            cfg.write_text(head + "nav:" + "\n".join(out_lines) + "\n",
                           encoding="utf-8", newline="\n")
            print(f"{cfg.name}: {changed} 条")
            total += changed
    print(f"\n合计 {total} 条")
    return 0


if __name__ == "__main__":
    sys.exit(main())
