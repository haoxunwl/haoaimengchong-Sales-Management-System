#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
主界面
"""

from PyQt5.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton,
    QToolBar, QStatusBar, QDockWidget, QListWidget, QListWidgetItem,
    QStackedWidget, QMessageBox, QApplication
)
from PyQt5.QtGui import QIcon, QFont
from PyQt5.QtCore import Qt, QSize, QTimer
from datetime import datetime

# 导入模块界面
from ui.product_management import ProductManagement
from ui.customer_management import CustomerManagement
from ui.sales_management import SalesManagement
from ui.inventory_management import InventoryManagement
from ui.report_management import ReportManagement
from ui.system_settings import SystemSettings
from ui.dashboard import Dashboard

class MainWindow(QMainWindow):
    """主窗口类"""
    
    def __init__(self, user_info):
        super().__init__()
        self.user_info = user_info
        self.init_ui()
    
    def init_ui(self):
        """初始化UI"""
        # 设置窗口
        self.setWindowTitle("浩艾萌宠销售管理系统")
        self.setMinimumSize(1024, 768)
        self.setStyleSheet("""
            /* 全局样式 */
            QMainWindow {
                background-color: #f5f7fa;
            }
            QWidget {
                font-family: 'Segoe UI', 'Microsoft YaHei', sans-serif;
                font-size: 12px;
            }
            
            /* 工具栏样式 */
            QToolBar {
                background-color: #ffffff;
                color: #2c3e50;
                border: none;
                border-bottom: 2px solid #e4e7ed;
                padding: 8px 15px;
                box-shadow: 0 2px 4px rgba(0, 0, 0, 0.05);
            }
            QToolBar QPushButton {
                background-color: transparent;
                color: #409eff;
                border: 1px solid transparent;
                padding: 10px 18px;
                border-radius: 8px;
                margin: 2px 4px;
                font-weight: 500;
                transition: all 0.3s ease;
            }
            QToolBar QPushButton:hover {
                background-color: #ecf5ff;
                border-color: #d9ecff;
                transform: translateY(-1px);
                box-shadow: 0 2px 8px rgba(64, 158, 255, 0.2);
            }
            QToolBar QPushButton:pressed {
                background-color: #337ecc;
                color: white;
                transform: translateY(0);
                box-shadow: 0 1px 4px rgba(64, 158, 255, 0.3);
            }
            
            /* 状态栏样式 */
            QStatusBar {
                background-color: #ffffff;
                color: #909399;
                border-top: 1px solid #e4e7ed;
                padding: 6px 15px;
                font-size: 11px;
            }
            
            /* 停靠部件样式 */
            QDockWidget {
                border: none;
                background-color: #ffffff;
                box-shadow: 2px 0 8px rgba(0, 0, 0, 0.05);
            }
            QDockWidget::title {
                background-color: #ffffff;
                color: #303133;
                padding: 12px 20px;
                margin: 0;
                border-bottom: 1px solid #e4e7ed;
                font-weight: 600;
                font-size: 13px;
            }
            
            /* 侧边栏样式 */
            QListWidget {
                background-color: #ffffff;
                color: #606266;
                border: none;
                padding: 10px 0;
            }
            QListWidget::item {
                padding: 14px 25px;
                margin: 4px 12px;
                border-radius: 8px;
                border: none;
                color: #606266;
                font-size: 13px;
                transition: all 0.3s ease;
            }
            QListWidget::item:hover {
                background-color: #ecf5ff;
                color: #409eff;
                transform: translateX(4px);
            }
            QListWidget::item:selected {
                background-color: #409eff;
                color: white;
                font-weight: 500;
                box-shadow: 0 2px 8px rgba(64, 158, 255, 0.3);
            }
            QListWidget::item:selected:active {
                background-color: #337ecc;
            }
            
            /* 主内容区域样式 */
            QStackedWidget {
                background-color: #f5f7fa;
            }
            
            /* 滚动条样式 */
            QScrollBar:vertical {
                width: 8px;
                background: transparent;
            }
            QScrollBar::handle:vertical {
                background: #c0c4cc;
                border-radius: 4px;
                min-height: 20px;
            }
            QScrollBar::handle:vertical:hover {
                background: #909399;
            }
            QScrollBar::add-line:vertical,
            QScrollBar::sub-line:vertical {
                height: 0px;
            }
            QScrollBar:horizontal {
                height: 8px;
                background: transparent;
            }
            QScrollBar::handle:horizontal {
                background: #c0c4cc;
                border-radius: 4px;
                min-width: 20px;
            }
            QScrollBar::handle:horizontal:hover {
                background: #909399;
            }
            QScrollBar::add-line:horizontal,
            QScrollBar::sub-line:horizontal {
                width: 0px;
            }
        """)
        
        # 中心部件
        self.central_widget = QWidget()
        self.setCentralWidget(self.central_widget)
        
        # 主布局
        self.main_layout = QVBoxLayout(self.central_widget)
        self.main_layout.setContentsMargins(0, 0, 0, 0)
        self.main_layout.setSpacing(0)
        
        # 创建工具栏
        self.create_toolbar()
        
        # 创建状态栏
        self.create_statusbar()
        
        # 创建侧边栏
        self.create_sidebar()
        
        # 创建主内容区域
        self.create_content_area()
        
        # 连接信号槽
        self.sidebar.itemClicked.connect(self.switch_content)
        
    def create_toolbar(self):
        """创建工具栏"""
        toolbar = QToolBar("主工具栏")
        toolbar.setIconSize(QSize(16, 16))
        toolbar.setMovable(False)
        
        # 欢迎信息
        welcome_label = QLabel(f"欢迎, <span style='color: #409eff; font-weight: bold;'>{self.user_info['real_name']}</span> ({self.user_info['role']})")
        welcome_label.setStyleSheet("color: #303133; padding: 0 25px; font-size: 13px;")
        welcome_label.setTextFormat(Qt.RichText)
        toolbar.addWidget(welcome_label)
        
        toolbar.addSeparator()
        
        # 切换侧边栏按钮
        self.toggle_sidebar_btn = QPushButton("显示侧边栏")
        self.toggle_sidebar_btn.clicked.connect(self.toggle_sidebar)
        toolbar.addWidget(self.toggle_sidebar_btn)
        
        # 刷新按钮
        refresh_btn = QPushButton("刷新")
        refresh_btn.clicked.connect(self.refresh_content)
        toolbar.addWidget(refresh_btn)
        
        toolbar.addSeparator()
        
        # 退出按钮
        exit_btn = QPushButton("退出系统")
        exit_btn.clicked.connect(self.exit_system)
        toolbar.addWidget(exit_btn)
        
        self.addToolBar(Qt.TopToolBarArea, toolbar)
    
    def create_statusbar(self):
        """创建状态栏"""
        statusbar = QStatusBar()
        
        # 当前时间
        self.time_label = QLabel()
        statusbar.addPermanentWidget(self.time_label)
        
        # 状态信息
        self.status_label = QLabel("就绪")
        statusbar.addWidget(self.status_label, 1)
        
        self.setStatusBar(statusbar)
        self.update_time()
        
        # 创建定时器，每秒更新一次时间
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.update_time)
        self.timer.start(1000)
    
    def create_sidebar(self):
        """创建侧边栏"""
        # 创建停靠部件
        self.dock_widget = QDockWidget("功能菜单")
        self.dock_widget.setAllowedAreas(Qt.LeftDockWidgetArea)
        self.dock_widget.setFixedWidth(200)
        
        # 侧边栏列表
        self.sidebar = QListWidget()
        self.sidebar.setFocusPolicy(Qt.NoFocus)
        
        # 添加菜单项
        menu_items = [
            ("数据大屏", "dashboard"),
            ("商品管理", "product"),
            ("客户管理", "customer"),
            ("销售管理", "sales"),
            ("库存管理", "inventory"),
            ("统计报表", "report"),
            ("系统设置", "settings")
        ]
        
        for text, data in menu_items:
            item = QListWidgetItem(text)
            item.setData(Qt.UserRole, data)
            item.setFont(QFont("Microsoft YaHei", 12))
            self.sidebar.addItem(item)
        
        self.dock_widget.setWidget(self.sidebar)
        self.addDockWidget(Qt.LeftDockWidgetArea, self.dock_widget)
    
    def create_content_area(self):
        """创建主内容区域"""
        self.content_stack = QStackedWidget()
        self.main_layout.addWidget(self.content_stack, 1)
        
        # 创建各个模块界面
        self.dashboard = Dashboard()
        self.product_management = ProductManagement()
        self.customer_management = CustomerManagement()
        self.sales_management = SalesManagement()
        self.inventory_management = InventoryManagement()
        self.report_management = ReportManagement()
        self.system_settings = SystemSettings()
        
        # 添加到栈中
        self.content_stack.addWidget(self.dashboard)
        self.content_stack.addWidget(self.product_management)
        self.content_stack.addWidget(self.customer_management)
        self.content_stack.addWidget(self.sales_management)
        self.content_stack.addWidget(self.inventory_management)
        self.content_stack.addWidget(self.report_management)
        self.content_stack.addWidget(self.system_settings)
        
        # 默认显示数据大屏
        self.content_stack.setCurrentIndex(0)
    
    def switch_content(self, item):
        """切换主内容"""
        data = item.data(Qt.UserRole)
        
        if data == "dashboard":
            self.content_stack.setCurrentWidget(self.dashboard)
            self.status_label.setText("数据大屏")
        elif data == "product":
            self.content_stack.setCurrentWidget(self.product_management)
            self.status_label.setText("商品管理")
        elif data == "customer":
            self.content_stack.setCurrentWidget(self.customer_management)
            self.status_label.setText("客户管理")
        elif data == "sales":
            self.content_stack.setCurrentWidget(self.sales_management)
            self.status_label.setText("销售管理")
        elif data == "inventory":
            self.content_stack.setCurrentWidget(self.inventory_management)
            self.status_label.setText("库存管理")
        elif data == "report":
            self.content_stack.setCurrentWidget(self.report_management)
            self.status_label.setText("统计报表")
        elif data == "settings":
            self.content_stack.setCurrentWidget(self.system_settings)
            self.status_label.setText("系统设置")
    
    def refresh_content(self):
        """刷新当前内容"""
        current_widget = self.content_stack.currentWidget()
        if hasattr(current_widget, "refresh_data"):
            current_widget.refresh_data()
        self.status_label.setText("数据已刷新")
    
    def update_time(self):
        """更新时间"""
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        self.time_label.setText(current_time)
    
    def toggle_sidebar(self):
        """切换侧边栏显示/隐藏"""
        if self.dock_widget.isVisible():
            # 隐藏侧边栏
            self.dock_widget.hide()
            self.toggle_sidebar_btn.setText("显示侧边栏")
            self.status_label.setText("侧边栏已隐藏")
        else:
            # 显示侧边栏
            self.dock_widget.show()
            self.toggle_sidebar_btn.setText("隐藏侧边栏")
            self.status_label.setText("侧边栏已显示")
    
    def exit_system(self):
        """退出系统"""
        reply = QMessageBox.question(
            self, "退出系统", "确定要退出系统吗？",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            # 停止定时器
            self.timer.stop()
            # 接受关闭事件
            self.close()
    
    def closeEvent(self, event):
        """关闭事件"""
        reply = QMessageBox.question(
            self, "退出系统", "确定要退出系统吗？",
            QApplication.instance().activeWindow() == self  # 只有当当前窗口是主窗口时才显示确认
        )
        if reply == QMessageBox.Yes:
            # 停止定时器
            self.timer.stop()
            # 接受关闭事件
            event.accept()
            # 记录用户退出日志
            from database.db_manager import DBManager
            db = DBManager()
            db.record_user_logout(self.user_info['id'], self.user_info['username'])
            db.disconnect()
            # 关闭应用程序
            QApplication.instance().quit()
        else:
            event.ignore()
