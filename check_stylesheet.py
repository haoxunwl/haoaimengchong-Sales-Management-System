#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查PyQt5样式表语法
"""

from PyQt5.QtWidgets import QApplication, QWidget
import sys

# 读取样式表内容
with open('ui/report_management.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 提取样式表部分
start = content.find('self.setStyleSheet("""') + len('self.setStyleSheet("""')
end = content.find('"""', start)
stylesheet = content[start:end]

# 创建应用程序和窗口
app = QApplication(sys.argv)
widget = QWidget()

# 尝试设置样式表
print("正在检查样式表语法...")
try:
    widget.setStyleSheet(stylesheet)
    print("样式表语法正确！")
except Exception as e:
    print(f"样式表语法错误: {e}")
    print("\n错误位置:")
    # 尝试定位错误位置
    lines = stylesheet.split('\n')
    for i, line in enumerate(lines):
        print(f"第{i+1}行: {line}")

# 退出应用程序
sys.exit(0)