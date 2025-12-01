#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
系统设置模块
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QLineEdit, QComboBox, QTextEdit, QDialog, QFormLayout,
    QSpinBox, QDoubleSpinBox, QMessageBox, QGroupBox, QTabWidget, QCheckBox
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QColor
from database.db_manager import DBManager
from werkzeug.security import generate_password_hash, check_password_hash

class SystemSettings(QWidget):
    """系统设置类"""
    
    def __init__(self):
        super().__init__()
        self.db_manager = DBManager()
        self.init_ui()
        self.load_users()
    
    def init_ui(self):
        """初始化UI"""
        self.setStyleSheet("""
            QWidget {
                background-color: #f8f9fa;
            }
            QGroupBox {
                background-color: white;
                border: 1px solid #e9ecef;
                border-radius: 8px;
                margin: 10px;
                padding: 20px;
            }
            QGroupBox::title {
                color: #2c3e50;
                font-weight: 600;
                font-size: 14px;
                padding: 0 10px;
            }
            QPushButton {
                background-color: #1976d2;
                color: white;
                border: none;
                border-radius: 6px;
                padding: 8px 15px;
                font-size: 12px;
                font-weight: 500;
            }
            QPushButton:hover {
                background-color: #1565c0;
            }
            QPushButton:pressed {
                background-color: #0d47a1;
            }
            QPushButton#delete_btn {
                background-color: #d32f2f;
            }
            QPushButton#delete_btn:hover {
                background-color: #c62828;
            }
            QLineEdit, QComboBox, QTextEdit, QCheckBox {
                border: 1px solid #dee2e6;
                border-radius: 6px;
                padding: 8px 12px;
                font-size: 12px;
                background-color: white;
            }
            QLineEdit:focus, QComboBox:focus, QTextEdit:focus {
                border-color: #1976d2;
                outline: none;
            }
            QTableWidget {
                background-color: white;
                border: 1px solid #e9ecef;
                border-radius: 8px;
                font-size: 12px;
            }
            QTableWidget::header {
                background-color: #f8f9fa;
                color: #495057;
                font-weight: 600;
                border-bottom: 2px solid #dee2e6;
            }
            QTableWidget::item {
                padding: 10px 5px;
                border-bottom: 1px solid #f1f3f5;
                color: #495057;
            }
            QTableWidget::item:selected {
                background-color: #e3f2fd;
                color: #1976d2;
            }
            QTableWidget::item:hover {
                background-color: #f8f9fa;
            }
            QTabWidget::pane {
                border: 1px solid #e9ecef;
                border-radius: 8px;
                background-color: white;
            }
            QTabBar::tab {
                background-color: #f8f9fa;
                color: #495057;
                border: 1px solid transparent;
                border-bottom: none;
                border-top-left-radius: 6px;
                border-top-right-radius: 6px;
                padding: 10px 15px;
                margin-right: 2px;
                font-weight: 500;
            }
            QTabBar::tab:hover {
                background-color: #e9ecef;
            }
            QTabBar::tab:selected {
                background-color: white;
                color: #1976d2;
                border-color: #e9ecef;
                border-bottom-color: white;
            }
        """)
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)
        
        # 选项卡
        self.tab_widget = QTabWidget()
        main_layout.addWidget(self.tab_widget)
        
        # 用户管理选项卡
        self.user_management_tab = QWidget()
        self.init_user_management_tab()
        self.tab_widget.addTab(self.user_management_tab, "用户管理")
        
        # 系统参数选项卡
        self.system_params_tab = QWidget()
        self.init_system_params_tab()
        self.tab_widget.addTab(self.system_params_tab, "系统参数")
        
        # 数据备份选项卡
        self.data_backup_tab = QWidget()
        self.init_data_backup_tab()
        self.tab_widget.addTab(self.data_backup_tab, "数据备份")
    
    def init_user_management_tab(self):
        """初始化用户管理选项卡"""
        layout = QVBoxLayout(self.user_management_tab)
        
        # 搜索和操作区域
        search_group = QGroupBox("搜索和操作")
        search_layout = QHBoxLayout(search_group)
        search_layout.setSpacing(15)
        
        # 搜索框
        self.user_search_edit = QLineEdit()
        self.user_search_edit.setPlaceholderText("请输入用户名或真实姓名")
        self.user_search_edit.setFixedWidth(200)
        search_layout.addWidget(self.user_search_edit)
        
        # 搜索按钮
        search_btn = QPushButton("搜索")
        search_btn.clicked.connect(self.search_users)
        search_layout.addWidget(search_btn)
        
        # 用户角色筛选
        self.user_role_combo = QComboBox()
        self.user_role_combo.setFixedWidth(150)
        self.user_role_combo.addItem("全部角色", "")
        self.user_role_combo.addItem("管理员", "admin")
        self.user_role_combo.addItem("员工", "employee")
        search_layout.addWidget(self.user_role_combo)
        
        search_layout.addStretch()
        
        # 添加用户按钮
        add_btn = QPushButton("添加用户")
        add_btn.clicked.connect(self.add_user)
        search_layout.addWidget(add_btn)
        
        # 修改用户按钮
        edit_btn = QPushButton("修改用户")
        edit_btn.clicked.connect(self.edit_user)
        search_layout.addWidget(edit_btn)
        
        # 删除用户按钮
        delete_btn = QPushButton("删除用户")
        delete_btn.setObjectName("delete_btn")
        delete_btn.clicked.connect(self.delete_user)
        search_layout.addWidget(delete_btn)
        
        layout.addWidget(search_group)
        
        # 用户列表
        table_group = QGroupBox("用户列表")
        table_layout = QVBoxLayout(table_group)
        
        self.user_table = QTableWidget()
        self.user_table.setColumnCount(7)
        self.user_table.setHorizontalHeaderLabels([
            "用户名", "真实姓名", "角色", "状态", "创建时间", "更新时间", "操作"
        ])
        self.user_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.user_table.setEditTriggers(QTableWidget.NoEditTriggers)
        # 连接单元格点击事件
        self.user_table.cellClicked.connect(self.on_user_table_cell_clicked)
        table_layout.addWidget(self.user_table)
        
        layout.addWidget(table_group, 1)
    
    def init_system_params_tab(self):
        """初始化系统参数选项卡"""
        layout = QVBoxLayout(self.system_params_tab)
        
        # 搜索和操作区域
        search_group = QGroupBox("参数管理")
        search_layout = QHBoxLayout(search_group)
        search_layout.setSpacing(15)
        
        # 搜索框
        self.param_search_edit = QLineEdit()
        self.param_search_edit.setPlaceholderText("请输入参数名称或键名")
        self.param_search_edit.setFixedWidth(250)
        search_layout.addWidget(self.param_search_edit)
        
        # 搜索按钮
        search_btn = QPushButton("搜索")
        search_btn.clicked.connect(self.search_params)
        search_layout.addWidget(search_btn)
        
        search_layout.addStretch()
        
        # 刷新按钮
        refresh_btn = QPushButton("刷新数据")
        refresh_btn.clicked.connect(self.load_system_params)
        search_layout.addWidget(refresh_btn)
        
        # 保存按钮
        save_btn = QPushButton("保存修改")
        save_btn.clicked.connect(self.save_system_params)
        search_layout.addWidget(save_btn)
        
        layout.addWidget(search_group)
        
        # 系统参数表格
        self.params_table = QTableWidget()
        self.params_table.setColumnCount(4)
        self.params_table.setHorizontalHeaderLabels([
            "参数名称", "参数键名", "参数值", "描述"
        ])
        self.params_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.params_table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.params_table, 1)
        
        # 加载初始数据
        self.load_system_params()
    
    def search_params(self):
        """搜索系统参数"""
        search_text = self.param_search_edit.text().strip()
        params = self.db_manager.execute_query(
            "SELECT id, param_key, param_value, param_name, param_desc FROM system_params WHERE param_name LIKE ? OR param_key LIKE ? ORDER BY id",
            (f"%{search_text}%", f"%{search_text}%")
        )
        
        self.params_table.setRowCount(0)
        
        for row_idx, param in enumerate(params):
            self.params_table.insertRow(row_idx)
            
            # 参数名称
            name_item = QTableWidgetItem(param[3])
            name_item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            self.params_table.setItem(row_idx, 0, name_item)
            
            # 参数键名
            key_item = QTableWidgetItem(param[1])
            key_item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            self.params_table.setItem(row_idx, 1, key_item)
            
            # 参数值（可编辑）
            value_edit = QLineEdit(param[2])
            value_edit.setStyleSheet("border: none; padding: 5px;")
            self.params_table.setCellWidget(row_idx, 2, value_edit)
            
            # 描述列
            desc_item = QTableWidgetItem(param[4] if param[4] else "无")
            desc_item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            desc_item.setToolTip(param[4] if param[4] else "无")
            self.params_table.setItem(row_idx, 3, desc_item)
            
            self.params_table.setRowHeight(row_idx, 40)
        
        # 调整列宽
        self.params_table.resizeColumnsToContents()
        self.params_table.setColumnWidth(0, 150)
        self.params_table.setColumnWidth(1, 150)
        self.params_table.setColumnWidth(2, 200)
        self.params_table.setColumnWidth(3, 300)
    
    def load_system_params(self):
        """加载系统参数"""
        params = self.db_manager.execute_query(
            "SELECT id, param_key, param_value, param_name, param_desc FROM system_params ORDER BY id"
        )
        
        self.params_table.setRowCount(0)
        
        for row_idx, param in enumerate(params):
            self.params_table.insertRow(row_idx)
            
            # 参数名称
            name_item = QTableWidgetItem(param[3])
            name_item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            self.params_table.setItem(row_idx, 0, name_item)
            
            # 参数键名
            key_item = QTableWidgetItem(param[1])
            key_item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            self.params_table.setItem(row_idx, 1, key_item)
            
            # 参数值（可编辑）
            value_edit = QLineEdit(param[2])
            value_edit.setStyleSheet("border: none; padding: 5px;")
            self.params_table.setCellWidget(row_idx, 2, value_edit)
            
            # 操作列
            desc_item = QTableWidgetItem(param[4] if param[4] else "无")
            desc_item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            desc_item.setToolTip(param[4] if param[4] else "无")
            self.params_table.setItem(row_idx, 3, desc_item)
            
            self.params_table.setRowHeight(row_idx, 40)
        
        # 调整列宽
        self.params_table.resizeColumnsToContents()
        self.params_table.setColumnWidth(0, 150)
        self.params_table.setColumnWidth(1, 150)
        self.params_table.setColumnWidth(2, 200)
        self.params_table.setColumnWidth(3, 300)
    
    def save_system_params(self):
        """保存系统参数"""
        from datetime import datetime
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        updated_count = 0
        
        for row_idx in range(self.params_table.rowCount()):
            param_key = self.params_table.item(row_idx, 1).text()
            value_edit = self.params_table.cellWidget(row_idx, 2)
            param_value = value_edit.text().strip()
            
            if not param_value:
                QMessageBox.warning(self, "警告", f"参数 '{param_key}' 的值不能为空")
                return
            
            # 更新参数
            self.db_manager.execute_update(
                "UPDATE system_params SET param_value = ?, updated_at = ? WHERE param_key = ?",
                (param_value, now, param_key)
            )
            updated_count += 1
        
        QMessageBox.information(self, "成功", f"成功更新了 {updated_count} 个系统参数")
        self.load_system_params()
    
    def init_data_backup_tab(self):
        """初始化数据备份选项卡"""
        layout = QVBoxLayout(self.data_backup_tab)
        
        # 自动备份配置区域
        auto_backup_group = QGroupBox("自动备份配置")
        auto_backup_layout = QVBoxLayout(auto_backup_group)
        
        # 自动备份开关
        switch_layout = QHBoxLayout()
        self.auto_backup_checkbox = QCheckBox("启用自动备份")
        switch_layout.addWidget(self.auto_backup_checkbox)
        
        # 自动备份设置表单
        form_layout = QFormLayout()
        
        # 备份间隔
        self.backup_interval_spin = QSpinBox()
        self.backup_interval_spin.setRange(1, 30)
        self.backup_interval_spin.setSuffix(" 天")
        form_layout.addRow(QLabel("备份间隔:"), self.backup_interval_spin)
        
        # 备份时间
        self.backup_time_edit = QLineEdit()
        self.backup_time_edit.setPlaceholderText("HH:MM:SS")
        self.backup_time_edit.setFixedWidth(150)
        form_layout.addRow(QLabel("备份时间:"), self.backup_time_edit)
        
        # 备份保留天数
        self.retention_days_spin = QSpinBox()
        self.retention_days_spin.setRange(1, 90)
        self.retention_days_spin.setSuffix(" 天")
        form_layout.addRow(QLabel("备份保留天数:"), self.retention_days_spin)
        
        # 保存配置按钮
        save_config_btn = QPushButton("保存配置")
        save_config_btn.clicked.connect(self.save_auto_backup_config)
        
        auto_backup_layout.addLayout(switch_layout)
        auto_backup_layout.addLayout(form_layout)
        auto_backup_layout.addWidget(save_config_btn, 0, Qt.AlignRight)
        
        # 加载当前自动备份配置（移到属性创建之后）
        self.load_auto_backup_config()
        
        layout.addWidget(auto_backup_group)
        
        # 手动备份操作区域
        action_group = QGroupBox("手动备份操作")
        action_layout = QHBoxLayout(action_group)
        action_layout.setSpacing(15)
        
        # 备份按钮
        backup_btn = QPushButton("创建备份")
        backup_btn.clicked.connect(self.create_backup)
        action_layout.addWidget(backup_btn)
        
        # 恢复按钮
        restore_btn = QPushButton("从备份恢复")
        restore_btn.clicked.connect(self.restore_backup)
        action_layout.addWidget(restore_btn)
        
        action_layout.addStretch()
        layout.addWidget(action_group)
        
        # 备份记录搜索区域
        record_group = QGroupBox("备份记录管理")
        record_layout = QVBoxLayout(record_group)
        
        # 搜索和操作区域
        search_layout = QHBoxLayout()
        search_layout.setSpacing(15)
        
        # 搜索框
        self.backup_search_edit = QLineEdit()
        self.backup_search_edit.setPlaceholderText("请输入备份文件名或状态")
        self.backup_search_edit.setFixedWidth(250)
        search_layout.addWidget(self.backup_search_edit)
        
        # 搜索按钮
        search_btn = QPushButton("搜索")
        search_btn.clicked.connect(self.search_backup_records)
        search_layout.addWidget(search_btn)
        
        search_layout.addStretch()
        
        # 刷新按钮
        refresh_btn = QPushButton("刷新记录")
        refresh_btn.clicked.connect(self.load_backup_records)
        search_layout.addWidget(refresh_btn)
        
        # 删除按钮
        delete_btn = QPushButton("删除选中记录")
        delete_btn.setObjectName("delete_btn")
        delete_btn.clicked.connect(self.delete_backup_record)
        search_layout.addWidget(delete_btn)
        
        record_layout.addLayout(search_layout)
        
        # 备份记录表格
        self.backup_table = QTableWidget()
        self.backup_table.setColumnCount(5)
        self.backup_table.setHorizontalHeaderLabels([
            "备份文件", "备份大小", "备份时间", "备份状态", "操作"
        ])
        self.backup_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.backup_table.setEditTriggers(QTableWidget.NoEditTriggers)
        # 连接单元格点击事件
        self.backup_table.cellClicked.connect(self.on_backup_table_cell_clicked)
        record_layout.addWidget(self.backup_table)
        
        layout.addWidget(record_group)
        
        # 加载初始数据
        self.load_backup_records()
    
    def search_backup_records(self):
        """搜索备份记录"""
        search_text = self.backup_search_edit.text().strip()
        if search_text:
            records = self.db_manager.execute_query(
                "SELECT id, backup_file, backup_size, backup_time, backup_status FROM backup_records WHERE backup_file LIKE ? OR backup_status LIKE ? ORDER BY id DESC",
                (f"%{search_text}%", f"%{search_text}%")
            )
        else:
            records = self.db_manager.execute_query(
                "SELECT id, backup_file, backup_size, backup_time, backup_status FROM backup_records ORDER BY id DESC"
            )
        
        self.backup_table.setRowCount(0)
        
        for row_idx, record in enumerate(records):
            self.backup_table.insertRow(row_idx)
            
            # 备份文件
            file_item = QTableWidgetItem(record[1])
            file_item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            self.backup_table.setItem(row_idx, 0, file_item)
            
            # 备份大小
            size_item = QTableWidgetItem(f"{record[2] / 1024:.2f} KB")
            size_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.backup_table.setItem(row_idx, 1, size_item)
            
            # 备份时间
            time_item = QTableWidgetItem(record[3])
            time_item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
            self.backup_table.setItem(row_idx, 2, time_item)
            
            # 备份状态
            status_item = QTableWidgetItem(record[4])
            status_item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
            if record[4] == "成功":
                status_item.setForeground(QColor("#27ae60"))
            else:
                status_item.setForeground(QColor("#e74c3c"))
            self.backup_table.setItem(row_idx, 3, status_item)
            
            # 操作列
            restore_item = QTableWidgetItem("恢复")
            restore_item.setTextAlignment(Qt.AlignCenter)
            restore_item.setForeground(QColor("#3498db"))
            self.backup_table.setItem(row_idx, 4, restore_item)
            
            self.backup_table.setRowHeight(row_idx, 30)
        
        # 调整列宽
        self.backup_table.resizeColumnsToContents()
    
    def on_backup_table_cell_clicked(self, row, column):
        """处理备份表格单元格点击事件"""
        if column == 4:  # 操作列
            backup_file = self.backup_table.item(row, 0).text()
            self.restore_backup_from_record(backup_file)
    
    def create_backup(self):
        """创建数据备份"""
        import os
        import shutil
        from datetime import datetime
        
        # 创建备份目录
        backup_dir = "backups"
        if not os.path.exists(backup_dir):
            os.makedirs(backup_dir)
        
        # 生成备份文件名
        backup_time = datetime.now().strftime("%Y%m%d_%H%M%S")
        backup_file = os.path.join(backup_dir, f"pet_sales_backup_{backup_time}.db")
        
        # 复制数据库文件
        try:
            shutil.copy2("database/pet_sales.db", backup_file)
            
            # 获取备份文件大小
            backup_size = os.path.getsize(backup_file)
            
            # 记录备份信息
            self.db_manager.execute_update(
                "INSERT INTO backup_records (backup_file, backup_size, backup_time, backup_status, operator_id) VALUES (?, ?, ?, ?, ?)",
                (backup_file, backup_size, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "成功", 1)
            )
            
            QMessageBox.information(self, "成功", f"数据备份成功，备份文件：{backup_file}")
            self.load_backup_records()
        except Exception as e:
            QMessageBox.critical(self, "错误", f"数据备份失败：{e}")
            
            # 记录失败信息
            self.db_manager.execute_update(
                "INSERT INTO backup_records (backup_file, backup_size, backup_time, backup_status, operator_id) VALUES (?, ?, ?, ?, ?)",
                (backup_file, 0, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), f"失败：{e}", 1)
            )
    
    def restore_backup(self):
        """从备份恢复数据"""
        from PyQt5.QtWidgets import QFileDialog
        import os
        import shutil
        
        # 选择备份文件
        backup_file, _ = QFileDialog.getOpenFileName(
            self, "选择备份文件", "backups", "SQLite数据库文件 (*.db)"
        )
        
        if not backup_file:
            return
        
        self._perform_restore(backup_file)
    
    def restore_backup_from_record(self, backup_file):
        """从备份记录中恢复数据"""
        import os
        
        if not backup_file:
            return
        
        self._perform_restore(backup_file)
    
    def _perform_restore(self, backup_file):
        """执行数据恢复操作"""
        import os
        import shutil
        
        # 确认恢复
        reply = QMessageBox.question(
            self, "确认恢复", f"确定要从备份文件 '{os.path.basename(backup_file)}' 恢复数据吗？\n此操作将覆盖当前数据库，不可恢复！",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        
        if reply == QMessageBox.No:
            return
        
        try:
            # 关闭数据库连接
            self.db_manager.disconnect()
            
            # 复制备份文件到数据库位置
            shutil.copy2(backup_file, "database/pet_sales.db")
            
            # 重新连接数据库
            self.db_manager.connect()
            
            QMessageBox.information(self, "成功", "数据恢复成功，请重启系统以应用更改")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"数据恢复失败：{e}")
            # 确保数据库连接已恢复
            self.db_manager.connect()
    
    def load_backup_records(self):
        """加载备份记录"""
        records = self.db_manager.execute_query(
            "SELECT id, backup_file, backup_size, backup_time, backup_status FROM backup_records ORDER BY id DESC"
        )
        
        self.backup_table.setRowCount(0)
        
        for row_idx, record in enumerate(records):
            self.backup_table.insertRow(row_idx)
            
            # 备份文件
            file_item = QTableWidgetItem(record[1])
            file_item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
            self.backup_table.setItem(row_idx, 0, file_item)
            
            # 备份大小
            size_item = QTableWidgetItem(f"{record[2] / 1024:.2f} KB")
            size_item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.backup_table.setItem(row_idx, 1, size_item)
            
            # 备份时间
            time_item = QTableWidgetItem(record[3])
            time_item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
            self.backup_table.setItem(row_idx, 2, time_item)
            
            # 备份状态
            status_item = QTableWidgetItem(record[4])
            status_item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
            if record[4] == "成功":
                status_item.setForeground(QColor("#27ae60"))
            else:
                status_item.setForeground(QColor("#e74c3c"))
            self.backup_table.setItem(row_idx, 3, status_item)
            
            # 操作列
            restore_item = QTableWidgetItem("恢复")
            restore_item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
            restore_item.setForeground(QColor("#3498db"))
            self.backup_table.setItem(row_idx, 4, restore_item)
            
            self.backup_table.setRowHeight(row_idx, 30)
        
        # 调整列宽
        self.backup_table.resizeColumnsToContents()
    
    def delete_backup_record(self):
        """删除备份记录"""
        selected_row = self.backup_table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "警告", "请选择要删除的备份记录")
            return
        
        backup_file = self.backup_table.item(selected_row, 0).text()
        
        reply = QMessageBox.question(
            self, "确认删除", f"确定要删除备份记录 '{backup_file}' 吗？\n此操作不会删除实际的备份文件。",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # 获取备份记录ID
            record_id = self.db_manager.execute_query(
                "SELECT id FROM backup_records WHERE backup_file = ?",
                (backup_file,)
            )[0][0]
            
            self.db_manager.execute_update(
                "DELETE FROM backup_records WHERE id = ?",
                (record_id,)
            )
            
            QMessageBox.information(self, "成功", "备份记录删除成功")
            self.load_backup_records()
    
    def load_auto_backup_config(self):
        """加载自动备份配置"""
        # 加载自动备份开关状态
        auto_backup_enabled = self.db_manager.execute_query(
            "SELECT param_value FROM system_params WHERE param_key = 'auto_backup_enabled'"
        )
        if auto_backup_enabled:
            self.auto_backup_checkbox.setChecked(auto_backup_enabled[0][0] == '1')
        
        # 加载备份间隔
        backup_interval = self.db_manager.execute_query(
            "SELECT param_value FROM system_params WHERE param_key = 'auto_backup_interval'"
        )
        if backup_interval:
            self.backup_interval_spin.setValue(int(backup_interval[0][0]))
        
        # 加载备份时间
        backup_time = self.db_manager.execute_query(
            "SELECT param_value FROM system_params WHERE param_key = 'auto_backup_time'"
        )
        if backup_time:
            self.backup_time_edit.setText(backup_time[0][0])
        
        # 加载备份保留天数
        retention_days = self.db_manager.execute_query(
            "SELECT param_value FROM system_params WHERE param_key = 'backup_retention_days'"
        )
        if retention_days:
            self.retention_days_spin.setValue(int(retention_days[0][0]))
    
    def save_auto_backup_config(self):
        """保存自动备份配置"""
        from datetime import datetime
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        # 保存自动备份开关状态
        self.db_manager.execute_update(
            "UPDATE system_params SET param_value = ?, updated_at = ? WHERE param_key = 'auto_backup_enabled'",
            ('1' if self.auto_backup_checkbox.isChecked() else '0', now)
        )
        
        # 保存备份间隔
        self.db_manager.execute_update(
            "UPDATE system_params SET param_value = ?, updated_at = ? WHERE param_key = 'auto_backup_interval'",
            (str(self.backup_interval_spin.value()), now)
        )
        
        # 保存备份时间
        backup_time = self.backup_time_edit.text().strip()
        if not backup_time:
            QMessageBox.warning(self, "警告", "备份时间不能为空")
            return
        
        # 验证时间格式
        import re
        if not re.match(r'^\d{2}:\d{2}:\d{2}$', backup_time):
            QMessageBox.warning(self, "警告", "备份时间格式不正确，请使用HH:MM:SS格式")
            return
        
        self.db_manager.execute_update(
            "UPDATE system_params SET param_value = ?, updated_at = ? WHERE param_key = 'auto_backup_time'",
            (backup_time, now)
        )
        
        # 保存备份保留天数
        self.db_manager.execute_update(
            "UPDATE system_params SET param_value = ?, updated_at = ? WHERE param_key = 'backup_retention_days'",
            (str(self.retention_days_spin.value()), now)
        )
        
        QMessageBox.information(self, "成功", "自动备份配置保存成功")
    
    def load_users(self, search_text="", role=""):
        """加载用户列表"""
        query = """
            SELECT id, username, real_name, role, status, created_at, updated_at
            FROM users
            WHERE 1=1
        """
        params = []
        
        if search_text:
            query += " AND (username LIKE ? OR real_name LIKE ?)"
            params.extend([f"%{search_text}%", f"%{search_text}%"])
        
        if role:
            query += " AND role = ?"
            params.append(role)
        
        query += " ORDER BY id DESC"
        
        users = self.db_manager.execute_query(query, params)
        
        self.user_table.setRowCount(0)
        
        for row_idx, user in enumerate(users):
            self.user_table.insertRow(row_idx)
            
            for col_idx, value in enumerate(user[1:]):
                if col_idx == 3:  # 状态列
                    status_text = "启用" if value == 1 else "禁用"
                    item = QTableWidgetItem(status_text)
                    if value == 1:
                        item.setForeground(QColor("#27ae60"))
                    else:
                        item.setForeground(QColor("#e74c3c"))
                else:
                    item = QTableWidgetItem(str(value))
                
                item.setTextAlignment(Qt.AlignCenter)
                self.user_table.setItem(row_idx, col_idx, item)
            
            # 操作列
            action_item = QTableWidgetItem("重置密码")
            action_item.setTextAlignment(Qt.AlignCenter)
            action_item.setForeground(QColor("#3498db"))
            self.user_table.setItem(row_idx, 6, action_item)
            
            self.user_table.setRowHeight(row_idx, 30)
        
        # 调整列宽
        self.user_table.resizeColumnsToContents()
    
    def search_users(self):
        """搜索用户"""
        search_text = self.user_search_edit.text().strip()
        role = self.user_role_combo.currentData()
        self.load_users(search_text, role)
    
    def add_user(self):
        """添加用户"""
        from PyQt5.QtWidgets import QDialog, QFormLayout, QLabel, QLineEdit, QComboBox, QPushButton, QHBoxLayout
        
        dialog = QDialog(self)
        dialog.setWindowTitle("添加用户")
        dialog.setFixedWidth(350)
        
        layout = QVBoxLayout(dialog)
        
        form_layout = QFormLayout()
        
        # 用户名
        self.username_edit = QLineEdit()
        self.username_edit.setPlaceholderText("请输入用户名")
        form_layout.addRow(QLabel("用户名:"), self.username_edit)
        
        # 真实姓名
        self.real_name_edit = QLineEdit()
        self.real_name_edit.setPlaceholderText("请输入真实姓名")
        form_layout.addRow(QLabel("真实姓名:"), self.real_name_edit)
        
        # 密码
        self.password_edit = QLineEdit()
        self.password_edit.setPlaceholderText("请输入密码")
        self.password_edit.setEchoMode(QLineEdit.Password)
        form_layout.addRow(QLabel("密码:"), self.password_edit)
        
        # 角色
        self.role_combo = QComboBox()
        self.role_combo.addItem("员工", "employee")
        self.role_combo.addItem("管理员", "admin")
        form_layout.addRow(QLabel("角色:"), self.role_combo)
        
        layout.addLayout(form_layout)
        
        # 按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(dialog.reject)
        btn_layout.addWidget(cancel_btn)
        
        ok_btn = QPushButton("确定")
        ok_btn.clicked.connect(dialog.accept)
        btn_layout.addWidget(ok_btn)
        
        layout.addLayout(btn_layout)
        
        if dialog.exec_() == QDialog.Accepted:
            username = self.username_edit.text().strip()
            real_name = self.real_name_edit.text().strip()
            password = self.password_edit.text().strip()
            role = self.role_combo.currentData()
            
            if not username:
                QMessageBox.warning(self, "警告", "请输入用户名")
                return
            
            if not real_name:
                QMessageBox.warning(self, "警告", "请输入真实姓名")
                return
            
            if not password:
                QMessageBox.warning(self, "警告", "请输入密码")
                return
            
            # 检查用户名是否已存在
            existing = self.db_manager.execute_query(
                "SELECT id FROM users WHERE username = ?",
                (username,)
            )
            if existing:
                QMessageBox.warning(self, "警告", "用户名已存在")
                return
            
            # 添加用户
            from datetime import datetime
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            hashed_password = generate_password_hash(password)
            
            self.db_manager.execute_update(
                "INSERT INTO users (username, password, real_name, role, status, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                (username, hashed_password, real_name, role, 1, now, now)
            )
            
            QMessageBox.information(self, "成功", "用户添加成功")
            self.load_users()
    
    def edit_user(self):
        """修改用户"""
        selected_row = self.user_table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "警告", "请选择要修改的用户")
            return
        
        username = self.user_table.item(selected_row, 0).text()
        user = self.db_manager.execute_query(
            "SELECT * FROM users WHERE username = ?",
            (username,)
        )[0]
        
        from PyQt5.QtWidgets import QDialog, QFormLayout, QLabel, QLineEdit, QComboBox, QPushButton, QHBoxLayout
        
        dialog = QDialog(self)
        dialog.setWindowTitle(f"修改用户 '{username}'")
        dialog.setFixedWidth(350)
        
        layout = QVBoxLayout(dialog)
        
        form_layout = QFormLayout()
        
        # 用户名（只读）
        username_edit = QLineEdit(username)
        username_edit.setReadOnly(True)
        form_layout.addRow(QLabel("用户名:"), username_edit)
        
        # 真实姓名
        self.real_name_edit = QLineEdit(user[3])
        form_layout.addRow(QLabel("真实姓名:"), self.real_name_edit)
        
        # 角色
        self.role_combo = QComboBox()
        self.role_combo.addItem("员工", "employee")
        self.role_combo.addItem("管理员", "admin")
        # 设置当前角色
        for i in range(self.role_combo.count()):
            if self.role_combo.itemData(i) == user[4]:
                self.role_combo.setCurrentIndex(i)
                break
        form_layout.addRow(QLabel("角色:"), self.role_combo)
        
        # 状态
        self.status_combo = QComboBox()
        self.status_combo.addItem("启用", 1)
        self.status_combo.addItem("禁用", 0)
        self.status_combo.setCurrentIndex(0 if user[5] == 1 else 1)
        form_layout.addRow(QLabel("状态:"), self.status_combo)
        
        layout.addLayout(form_layout)
        
        # 按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(dialog.reject)
        btn_layout.addWidget(cancel_btn)
        
        ok_btn = QPushButton("确定")
        ok_btn.clicked.connect(dialog.accept)
        btn_layout.addWidget(ok_btn)
        
        layout.addLayout(btn_layout)
        
        if dialog.exec_() == QDialog.Accepted:
            real_name = self.real_name_edit.text().strip()
            role = self.role_combo.currentData()
            status = self.status_combo.currentData()
            
            if not real_name:
                QMessageBox.warning(self, "警告", "请输入真实姓名")
                return
            
            # 更新用户
            from datetime import datetime
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            self.db_manager.execute_update(
                "UPDATE users SET real_name = ?, role = ?, status = ?, updated_at = ? WHERE username = ?",
                (real_name, role, status, now, username)
            )
            
            QMessageBox.information(self, "成功", "用户修改成功")
            self.load_users()
    
    def delete_user(self):
        """删除用户"""
        selected_row = self.user_table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "警告", "请选择要删除的用户")
            return
        
        username = self.user_table.item(selected_row, 0).text()
        real_name = self.user_table.item(selected_row, 1).text()
        
        # 不能删除管理员用户
        if username == "admin":
            QMessageBox.warning(self, "警告", "不能删除管理员用户")
            return
        
        reply = QMessageBox.question(
            self, "确认删除", f"确定要删除用户 '{real_name}' 吗？",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.db_manager.execute_update(
                "DELETE FROM users WHERE username = ?",
                (username,)
            )
            QMessageBox.information(self, "成功", "用户删除成功")
            self.load_users()
    
    def on_user_table_cell_clicked(self, row, column):
        """处理用户表格单元格点击事件"""
        if column == 6:  # 操作列
            username = self.user_table.item(row, 0).text()
            self.reset_user_password(username)
    
    def reset_user_password(self, username):
        """重置用户密码"""
        from PyQt5.QtWidgets import QDialog, QFormLayout, QLabel, QLineEdit, QPushButton, QHBoxLayout
        
        dialog = QDialog(self)
        dialog.setWindowTitle(f"重置用户 '{username}' 的密码")
        dialog.setFixedWidth(350)
        
        layout = QVBoxLayout(dialog)
        
        form_layout = QFormLayout()
        
        # 用户名（只读）
        username_edit = QLineEdit(username)
        username_edit.setReadOnly(True)
        form_layout.addRow(QLabel("用户名:"), username_edit)
        
        # 新密码
        self.new_password_edit = QLineEdit()
        self.new_password_edit.setPlaceholderText("请输入新密码")
        self.new_password_edit.setEchoMode(QLineEdit.Password)
        form_layout.addRow(QLabel("新密码:"), self.new_password_edit)
        
        # 确认密码
        self.confirm_password_edit = QLineEdit()
        self.confirm_password_edit.setPlaceholderText("请再次输入新密码")
        self.confirm_password_edit.setEchoMode(QLineEdit.Password)
        form_layout.addRow(QLabel("确认密码:"), self.confirm_password_edit)
        
        layout.addLayout(form_layout)
        
        # 按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(dialog.reject)
        btn_layout.addWidget(cancel_btn)
        
        ok_btn = QPushButton("确定")
        ok_btn.clicked.connect(dialog.accept)
        btn_layout.addWidget(ok_btn)
        
        layout.addLayout(btn_layout)
        
        if dialog.exec_() == QDialog.Accepted:
            new_password = self.new_password_edit.text().strip()
            confirm_password = self.confirm_password_edit.text().strip()
            
            if not new_password:
                QMessageBox.warning(self, "警告", "请输入新密码")
                return
            
            if new_password != confirm_password:
                QMessageBox.warning(self, "警告", "两次输入的密码不一致")
                return
            
            # 更新密码
            from datetime import datetime
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            hashed_password = generate_password_hash(new_password)
            
            self.db_manager.execute_update(
                "UPDATE users SET password = ?, updated_at = ? WHERE username = ?",
                (hashed_password, now, username)
            )
            
            QMessageBox.information(self, "成功", f"用户 '{username}' 的密码已重置")
            self.load_users()
    
    def refresh_data(self):
        """刷新数据"""
        self.load_users()
