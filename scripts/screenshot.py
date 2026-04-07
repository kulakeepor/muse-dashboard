#!/usr/bin/env python3
"""
muse-dashboard 截图工具
使用 html2image 将控制台渲染为 PNG 图片

支持两种模式：
  --tasks    截任务看板（默认）
  --monitor  截系统监控
  --both     截两张

输出：~/.openclaw/workspace/output/dashboard/
"""

import json
import os
import sys

try:
    from html2image import Html2Image
except ImportError:
    print("❌ html2image 未安装。运行：pip3 install html2image")
    sys.exit(1)

WORKSPACE = os.path.expanduser("~/.openclaw/workspace")
OUTPUT_DIR = f"{WORKSPACE}/output/dashboard"
HTML_FILE = f"{OUTPUT_DIR}/index.html"
DATA_FILE = f"{OUTPUT_DIR}/data.json"

# Parse mode
mode = "tasks"
if "--monitor" in sys.argv:
    mode = "monitor"
elif "--both" in sys.argv:
    mode = "both"


def screenshot_tasks():
    """截任务看板页面"""
    if not os.path.exists(DATA_FILE):
        print(f"❌ 数据文件不存在：{DATA_FILE}")
        return False

    with open(HTML_FILE, "r") as f:
        html_content = f.read()
    with open(DATA_FILE, "r") as f:
        data_content = f.read()

    # 注入数据 + 自动切换到任务看板 tab
    html_fixed = html_content.replace(
        "fetch('data.json')",
        f"Promise.resolve({{ok: true, json: () => Promise.resolve({data_content})}})"
    )
    # Auto-switch to tasks tab for screenshot
    html_fixed = html_fixed.replace(
        '<div class="page page-monitor active"',
        '<div class="page page-monitor"'
    )
    html_fixed = html_fixed.replace(
        '<div class="page page-tasks"',
        '<div class="page page-tasks active"'
    )
    html_fixed = html_fixed.replace(
        'class="nav-tab active"',
        'class="nav-tab"'
    )
    # Mark tasks tab as active
    html_fixed = html_fixed.replace(
        'onclick="switchTab(\'tasks\')"',
        'class="nav-tab active" onclick="switchTab(\'tasks\')"'
    )

    hti = Html2Image()
    hti.output_path = OUTPUT_DIR

    output = "screenshot-muse-dashboard.png"
    hti.screenshot(html_str=html_fixed, save_as=output, size=(1440, 900))

    path = f"{OUTPUT_DIR}/{output}"
    size_kb = os.path.getsize(path) / 1024
    print(f"✅ 任务看板截图：{path} ({size_kb:.0f} KB)")
    return True


def screenshot_monitor():
    """截系统监控页面（直接截 8080 端口，不经过 iframe）"""
    hti = Html2Image()
    hti.output_path = OUTPUT_DIR

    output = "screenshot-system-monitor.png"
    hti.screenshot(url="http://localhost:8080", save_as=output, size=(1440, 900))

    path = f"{OUTPUT_DIR}/{output}"
    size_kb = os.path.getsize(path) / 1024
    print(f"✅ 系统监控截图：{path} ({size_kb:.0f} KB)")
    return True


def main():
    if mode in ("tasks", "both"):
        screenshot_tasks()
    if mode in ("monitor", "both"):
        screenshot_monitor()


if __name__ == "__main__":
    main()
