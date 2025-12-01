#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
登录界面
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
    QPushButton, QMessageBox, QFrame, QCheckBox, QApplication, QLayout
)
from PyQt5.QtGui import QFont, QPalette, QColor, QLinearGradient, QBrush, QPixmap
from PyQt5.QtCore import Qt, pyqtSignal
from database.db_manager import DBManager

class LoginWindow(QWidget):
    """登录窗口类"""
    
    login_success = pyqtSignal(dict)
    
    def __init__(self):
        super().__init__()
        self.db_manager = DBManager()
        self.is_login_success = False  # 登录成功标志
        self.init_ui()
    
    def init_ui(self):
        """初始化UI"""
        self.setWindowTitle("浩艾萌宠销售管理系统 - 登录")
        
        # 设置窗口为固定大小，避免布局计算导致的抽搐
        self.setFixedSize(900, 550)
        self.setMinimumSize(900, 550)
        self.setMaximumSize(900, 550)
        
        # 禁用窗口大小调整
        self.setWindowFlags(Qt.Window | Qt.WindowCloseButtonHint | Qt.WindowMinimizeButtonHint)
        
        # 主布局
        main_layout = QHBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        main_layout.setObjectName("main_layout")
        main_layout.setSizeConstraint(QLayout.SetFixedSize)
        self.setLayout(main_layout)
        
        # 左侧品牌区域
        left_frame = QFrame()
        left_frame.setStyleSheet("""
            QFrame {
                background: #fbbf24;
            }
        """)
        left_frame.setFixedSize(450, 550)  # 设置固定宽度和高度
        left_layout = QVBoxLayout(left_frame)
        left_layout.setContentsMargins(50, 60, 50, 50)  # 调整顶部margin，让内容向上移动
        left_layout.setSpacing(25)  # 保持合适的间距
        left_layout.setObjectName("left_layout")
        
        # 品牌图标
        brand_label = QLabel()
        pixmap = QPixmap("images/logo.png")
        brand_label.setPixmap(pixmap.scaled(180, 180, Qt.KeepAspectRatio, Qt.SmoothTransformation))  # 继续放大logo
        brand_label.setAlignment(Qt.AlignCenter)
        left_layout.addWidget(brand_label)
        
        # 系统名称
        system_name_label = QLabel("浩艾萌宠销售管理系统")
        system_name_label.setFont(QFont("Microsoft YaHei", 20, QFont.Bold))
        system_name_label.setStyleSheet("color: white;")
        system_name_label.setAlignment(Qt.AlignCenter)
        system_name_label.setWordWrap(True)
        left_layout.addWidget(system_name_label)
        
        # 品牌描述
        brand_desc_label = QLabel("专业的宠物用品销售管理解决方案")
        brand_desc_label.setFont(QFont("Microsoft YaHei", 14))
        brand_desc_label.setStyleSheet("color: rgba(255, 255, 255, 200);")
        brand_desc_label.setAlignment(Qt.AlignCenter)
        brand_desc_label.setWordWrap(True)
        left_layout.addWidget(brand_desc_label)
        
        # 左侧底部空白，让内容整体靠上
        left_layout.addStretch(2)
        
        # 版权信息 - 左侧
        copyright_label = QLabel("© 2025 浩讯亿通 版权所有")
        copyright_label.setFont(QFont("Microsoft YaHei", 11))
        copyright_label.setStyleSheet("color: rgba(255, 255, 255, 180);")
        copyright_label.setAlignment(Qt.AlignCenter)
        left_layout.addWidget(copyright_label)
        
        # 右侧登录表单区域
        right_frame = QFrame()
        right_frame.setStyleSheet("QFrame { background-color: white; }")
        right_frame.setFixedSize(450, 550)  # 设置固定宽度和高度，与左侧对称
        right_layout = QVBoxLayout(right_frame)
        right_layout.setContentsMargins(40, 80, 40, 80)
        right_layout.setSpacing(25)
        right_layout.setObjectName("right_layout")
        
        # 登录标题
        login_title_label = QLabel("用户登录")
        login_title_label.setFont(QFont("Microsoft YaHei", 20, QFont.Bold))
        login_title_label.setStyleSheet("color: #0f172a;")
        login_title_label.setAlignment(Qt.AlignCenter)
        right_layout.addWidget(login_title_label)
        
        # 登录副标题
        login_subtitle_label = QLabel("欢迎回来，请登录您的账号")
        login_subtitle_label.setFont(QFont("Microsoft YaHei", 14))
        login_subtitle_label.setStyleSheet("color: #64748b;")
        login_subtitle_label.setAlignment(Qt.AlignCenter)
        right_layout.addWidget(login_subtitle_label)
        
        # 用户名
        username_label = QLabel("用户名")
        username_label.setFont(QFont("Microsoft YaHei", 13, QFont.Medium))
        username_label.setStyleSheet("color: #475569;")
        right_layout.addWidget(username_label)
        
        self.username_edit = QLineEdit()
        self.username_edit.setPlaceholderText("请输入用户名")
        self.username_edit.setFocus()
        self.username_edit.setMinimumHeight(35)
        self.username_edit.setMinimumWidth(300)
        self.username_edit.setStyleSheet("""
            QLineEdit {
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                padding: 12px 15px;
                font-size: 14px;
                font-family: 'Microsoft YaHei';
                background-color: white;
                min-height: 25px;
                min-width: 300px;
            }
            QLineEdit:focus {
                border-color: #f59e0b;
            }
        """)
        right_layout.addWidget(self.username_edit, 0, Qt.AlignCenter)
        
        # 密码
        password_label = QLabel("密码")
        password_label.setFont(QFont("Microsoft YaHei", 13, QFont.Medium))
        password_label.setStyleSheet("color: #475569;")
        right_layout.addWidget(password_label)
        
        self.password_edit = QLineEdit()
        self.password_edit.setPlaceholderText("请输入密码")
        self.password_edit.setEchoMode(QLineEdit.Password)
        self.password_edit.returnPressed.connect(self.login)
        self.password_edit.setMinimumHeight(35)
        self.password_edit.setMinimumWidth(300)
        self.password_edit.setStyleSheet("""
            QLineEdit {
                border: 1px solid #e2e8f0;
                border-radius: 8px;
                padding: 12px 15px;
                font-size: 14px;
                font-family: 'Microsoft YaHei';
                background-color: white;
                min-height: 25px;
                min-width: 300px;
            }
            QLineEdit:focus {
                border-color: #f59e0b;
            }
        """)
        right_layout.addWidget(self.password_edit, 0, Qt.AlignCenter)
        
        # 记住密码和忘记密码
        options_layout = QHBoxLayout()
        options_layout.setSpacing(0)
        
        # 记住密码
        self.remember_checkbox = QCheckBox("记住密码")
        self.remember_checkbox.setFont(QFont("Microsoft YaHei", 12))
        self.remember_checkbox.setStyleSheet("""
            QCheckBox {
                color: #64748b;
                spacing: 8px;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border: 1px solid #e2e8f0;
                border-radius: 4px;
                background-color: white;
            }
            QCheckBox::indicator:checked {
                background-color: #f59e0b;
                border-color: #f59e0b;
            }
        """)
        options_layout.addWidget(self.remember_checkbox)
        
        options_layout.addStretch()
        
        # 忘记密码
        forget_password_label = QLabel("忘记密码？")
        forget_password_label.setFont(QFont("Microsoft YaHei", 12))
        forget_password_label.setStyleSheet("""
            QLabel {
                color: #f59e0b;
            }
        """)
        forget_password_label.setCursor(Qt.PointingHandCursor)
        forget_password_label.mousePressEvent = self.forget_password
        options_layout.addWidget(forget_password_label)
        
        right_layout.addLayout(options_layout)
        
        # 登录按钮
        self.login_btn = QPushButton("登录")
        self.login_btn.clicked.connect(self.login)
        self.login_btn.setMinimumHeight(45)
        self.login_btn.setMinimumWidth(300)
        self.login_btn.setStyleSheet("""
            QPushButton {
                background: #fbbf24;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 12px;
                font-size: 16px;
                font-weight: 600;
                font-family: 'Microsoft YaHei';
                min-width: 300px;
            }
            QPushButton:pressed {
                background: #f59e0b;
            }
            QPushButton:disabled {
                background: #e2e8f0;
                color: #94a3b8;
            }
        """)
        right_layout.addWidget(self.login_btn, 0, Qt.AlignCenter)
        
        # 添加左右框架到主布局
        main_layout.addWidget(left_frame)
        main_layout.addWidget(right_frame)
    
    def login(self):
        """登录验证"""
        username = self.username_edit.text().strip()
        password = self.password_edit.text().strip()
        
        if not username:
            QMessageBox.warning(self, "警告", "请输入用户名")
            self.username_edit.setFocus()
            return
        
        if not password:
            QMessageBox.warning(self, "警告", "请输入密码")
            self.password_edit.setFocus()
            return
        
        # 检查账户是否被冻结
        if self.db_manager.is_account_locked(username):
            QMessageBox.warning(self, "账户冻结", "该账户因多次登录失败已被冻结，请1分钟后再尝试登录")
            self.password_edit.clear()
            self.password_edit.setFocus()
            return
        
        # 验证用户
        user_info = self.db_manager.authenticate_user(username, password)
        
        if user_info:
            # 登录成功，清除登录尝试记录
            self.db_manager.clear_login_attempts(username)
            # 记录成功登录
            self.db_manager.record_login_attempt(username, True)
            self.is_login_success = True  # 设置登录成功标志
            self.login_success.emit(user_info)
        else:
            # 登录失败，记录失败尝试
            self.db_manager.record_login_attempt(username, False)
            
            # 获取失败次数
            failed_attempts = self.db_manager.get_failed_login_attempts(username)
            remaining_attempts = 10 - failed_attempts
            
            if remaining_attempts > 0:
                QMessageBox.critical(self, "错误", f"用户名或密码错误，您还有{remaining_attempts}次尝试机会")
            else:
                QMessageBox.critical(self, "错误", "用户名或密码错误，该账户已被冻结，请1分钟后再尝试登录")
            
            self.password_edit.clear()
            self.password_edit.setFocus()
    
    def forget_password(self, event):
        """忘记密码"""
        QMessageBox.information(self, "忘记密码", "请联系系统管理员重置密码")
    
    def closeEvent(self, event):
        """关闭事件"""
        if self.is_login_success:
            # 登录成功关闭窗口，直接关闭，不显示确认弹窗
            event.accept()
        else:
            # 用户手动关闭窗口，显示退出确认弹窗
            reply = QMessageBox.question(
                self, "关闭登录窗口", "确定要退出登录窗口吗？",
                QMessageBox.Yes | QMessageBox.No, QMessageBox.No
            )
            if reply == QMessageBox.Yes:
                QApplication.instance().quit()
            else:
                event.ignore()
