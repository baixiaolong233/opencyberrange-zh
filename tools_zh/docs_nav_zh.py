#!/usr/bin/env python3
"""把 mkdocs 导航（nav）标题中文化。

nav 的标题决定侧边栏与页面 <title>，必须与正文一致。
只改 nav 的显示名，不动文件路径。
"""
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent

# 通用标题映射（覆盖 5 个站点的高频项）
NAV = {
    "Home": "首页",
    "Getting Started": "快速上手",
    "Platform Overview": "平台概览",
    "System Requirements": "系统要求",
    "First Time Setup": "首次设置",
    "Registering an Account": "注册账户",
    "Logging In": "登录",
    "Navigating the Interface": "界面导航",
    "Student Guide": "学生指南",
    "Student Dashboard": "学生仪表板",
    "Browsing Exercises": "浏览练习",
    "Understanding Tracks, Levels, and Labs": "理解赛道、关卡与实验",
    "Launching a Lab": "启动实验",
    "Connecting via VPN": "通过 VPN 连接",
    "Working Inside a Lab": "在实验内操作",
    "Submitting Flags": "提交 Flag",
    "Using Hints": "使用提示",
    "Extending a Lab Session": "延长实验会话",
    "Stopping a Lab": "停止实验",
    "Tracking Your Progress": "跟踪你的进度",
    "Joining a Course": "加入课程",
    "Course Labs and Assignments": "课程实验与作业",
    "Viewing the Scoreboard": "查看排行榜",
    "Achievements and Badges": "成就与徽章",
    "Viewing Your Profile": "查看个人资料",
    "Changing Your Password": "修改密码",
    "VPN Setup Guide": "VPN 配置指南",
    "VPN Overview": "VPN 概览",
    "Downloading Your VPN Config": "下载 VPN 配置",
    "Installing WireGuard on Linux": "在 Linux 上安装 WireGuard",
    "Installing WireGuard on Windows": "在 Windows 上安装 WireGuard",
    "Installing WireGuard on macOS": "在 macOS 上安装 WireGuard",
    "Connecting to the VPN": "连接到 VPN",
    "Testing Your Connection": "测试连接",
    "Troubleshooting VPN Issues": "VPN 问题排查",
    "Lab Workflow Reference": "实验流程参考",
    "Lab Lifecycle Overview": "实验生命周期概览",
    "How Prerequisite Unlocking Works": "前置解锁机制",
    "Flag Format and Submission Rules": "Flag 格式与提交规则",
    "Scoring System Explained": "计分系统说明",
    "Time Limits and Expiration": "时限与过期",
    "Lab Statuses Explained": "实验状态说明",
    "Troubleshooting": "问题排查",
    "Login Issues": "登录问题",
    "Account Locked": "账户被锁定",
    "Lab Fails to Start": "实验无法启动",
    "VPN Connection Problems": "VPN 连接问题",
    "Cannot Reach Lab Target": "无法访问实验目标",
    "Flag Not Accepted": "Flag 未被接受",
    "Session Expired Unexpectedly": "会话意外过期",
    "Instructor Guide": "教师指南",
    "Instructor Dashboard": "教师仪表板",
    "Creating a Course": "创建课程",
    "Managing Course Settings": "管理课程设置",
    "Generating and Sharing Invite Codes": "生成与分享邀请码",
    "Enrolling Students": "学生选课",
    "Removing Students": "移除学生",
    "Assigning Labs to a Course": "为课程分配实验",
    "Reordering Course Labs": "调整课程实验顺序",
    "Monitoring Student Progress": "监控学生进度",
    "Viewing the Course Scoreboard": "查看课程排行榜",
    "Resetting a Student Lab": "重置学生实验",
    "Generating PDF Reports": "生成 PDF 报告",
    "Archiving a Course": "归档课程",
    "Deleting a Course": "删除课程",
    "Creating and Managing Assignments": "创建与管理作业",
    "Course Assessments": "课程考核",
    "Server Deployment": "服务器部署",
    "Prerequisites": "前置条件",
    "Local Deployment": "本地部署",
    "Cloud Deployment": "云端部署",
    "Post Installation": "安装后配置",
    "Uninstallation": "卸载",
    "Architecture": "架构",
    "Admin Guide": "管理员指南",
    "Admin Panel Overview": "管理面板概览",
    "Approving New Users": "审批新用户",
    "Creating Users Manually": "手动创建用户",
    "Editing User Accounts": "编辑用户账户",
    "Locking and Unlocking Users": "锁定与解锁用户",
    "Resetting User Passwords": "重置用户密码",
    "Deleting Users": "删除用户",
    "Managing Labs": "管理实验",
    "Enabling and Disabling Labs": "启用与禁用实验",
    "Editing Lab Metadata": "编辑实验元数据",
    "Editing Docker Compose Files": "编辑 Docker Compose 文件",
    "Creating a Lab from the Web UI": "从 Web 界面创建实验",
    "Monitoring Active Sessions": "监控活动会话",
    "Terminating Sessions": "终止会话",
    "Cleaning Up Orphaned Containers": "清理孤儿容器",
    "Managing VPN Peers": "管理 VPN 对端",
    "Syncing VPN Configurations": "同步 VPN 配置",
    "Managing Tracks and Levels": "管理赛道与关卡",
    "Reordering Tracks and Levels": "调整赛道与关卡顺序",
    "Platform Settings": "平台设置",
    "Viewing Activity Audit Logs": "查看操作审计日志",
    "Disk Management": "磁盘管理",
    "Impersonation": "身份代入",
}

NAV_LINE = re.compile(r'^(\s*)-\s+"([^"]+)":\s*(.*)$')
NAV_SIMPLE = re.compile(r'^(\s*)-\s+([A-Za-z][^:]*?):\s*(\S+\.md)\s*$')


def main():
    total = 0
    for cfg in sorted(ROOT.glob("mkdocs-*.yml")):
        text = cfg.read_text(encoding="utf-8")
        lines = text.splitlines()
        changed = 0
        out = []
        for line in lines:
            m = NAV_LINE.match(line)
            if m and m.group(2) in NAV:
                out.append(f'{m.group(1)}- "{NAV[m.group(2)]}": {m.group(3)}')
                changed += 1
                continue
            m2 = NAV_SIMPLE.match(line)
            if m2 and m2.group(2).strip() in NAV:
                out.append(f'{m2.group(1)}- {NAV[m2.group(2).strip()]}: {m2.group(3)}')
                changed += 1
                continue
            out.append(line)
        if changed:
            cfg.write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
            print(f"{cfg.name}: {changed} nav 标题已中文化")
            total += changed
    print(f"\n合计：{total}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
