#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
客户管理模块
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QLineEdit, QComboBox, QTextEdit, QDialog, QFormLayout,
    QDoubleSpinBox, QMessageBox, QGroupBox, QFileDialog
)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QColor
from database.db_manager import DBManager
from openpyxl import Workbook, load_workbook
from datetime import datetime

class CustomerManagement(QWidget):
    """客户管理类"""
    
    def __init__(self):
        super().__init__()
        self.db_manager = DBManager()
        self.init_ui()
        self.load_customers()
    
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
            QLineEdit, QComboBox, QTextEdit {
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
        """)
        
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(10, 10, 10, 10)
        main_layout.setSpacing(10)
        
        # 搜索和操作区域
        search_group = QGroupBox("搜索和操作")
        search_layout = QVBoxLayout(search_group)
        
        # 第一行：基本搜索
        basic_search_layout = QHBoxLayout()
        basic_search_layout.setSpacing(15)
        
        # 搜索框
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("请输入客户名称、编码、联系人或电话")
        self.search_edit.setFixedWidth(300)
        basic_search_layout.addWidget(self.search_edit)
        
        # 搜索类型
        self.search_type_combo = QComboBox()
        self.search_type_combo.setFixedWidth(150)
        self.search_type_combo.addItem("全部字段", "all")
        self.search_type_combo.addItem("客户编码", "code")
        self.search_type_combo.addItem("客户名称", "name")
        self.search_type_combo.addItem("联系人", "contact")
        self.search_type_combo.addItem("联系电话", "phone")
        basic_search_layout.addWidget(self.search_type_combo)
        
        # 搜索按钮
        search_btn = QPushButton("搜索")
        search_btn.clicked.connect(self.search_customers)
        basic_search_layout.addWidget(search_btn)
        
        # 重置按钮
        reset_btn = QPushButton("重置")
        reset_btn.clicked.connect(self.reset_search)
        basic_search_layout.addWidget(reset_btn)
        
        basic_search_layout.addStretch()
        search_layout.addLayout(basic_search_layout)
        
        # 第二行：高级过滤
        advanced_filter_layout = QHBoxLayout()
        advanced_filter_layout.setSpacing(15)
        
        # 客户等级筛选
        self.level_combo = QComboBox()
        self.level_combo.setFixedWidth(120)
        self.level_combo.addItem("全部等级", "")
        self.level_combo.addItem("普通", "普通")
        self.level_combo.addItem("VIP", "VIP")
        self.level_combo.addItem("钻石", "钻石")
        advanced_filter_layout.addWidget(QLabel("客户等级:"))
        advanced_filter_layout.addWidget(self.level_combo)
        
        # 状态筛选
        self.status_combo = QComboBox()
        self.status_combo.setFixedWidth(120)
        self.status_combo.addItem("全部状态", "")
        self.status_combo.addItem("启用", "1")
        self.status_combo.addItem("禁用", "0")
        advanced_filter_layout.addWidget(QLabel("状态:"))
        advanced_filter_layout.addWidget(self.status_combo)
        
        # 信用额度范围
        advanced_filter_layout.addWidget(QLabel("信用额度:"))
        self.min_credit_edit = QLineEdit()
        self.min_credit_edit.setPlaceholderText("最小值")
        self.min_credit_edit.setFixedWidth(80)
        advanced_filter_layout.addWidget(self.min_credit_edit)
        
        advanced_filter_layout.addWidget(QLabel("-"))
        
        self.max_credit_edit = QLineEdit()
        self.max_credit_edit.setPlaceholderText("最大值")
        self.max_credit_edit.setFixedWidth(80)
        advanced_filter_layout.addWidget(self.max_credit_edit)
        
        advanced_filter_layout.addStretch()
        search_layout.addLayout(advanced_filter_layout)
        
        # 第三行：操作按钮
        action_layout = QHBoxLayout()
        action_layout.setSpacing(15)
        
        # 添加客户按钮
        add_btn = QPushButton("添加客户")
        add_btn.clicked.connect(self.add_customer)
        action_layout.addWidget(add_btn)
        
        # 修改客户按钮
        edit_btn = QPushButton("修改客户")
        edit_btn.clicked.connect(self.edit_customer)
        action_layout.addWidget(edit_btn)
        
        # 删除客户按钮
        delete_btn = QPushButton("删除客户")
        delete_btn.setObjectName("delete_btn")
        delete_btn.clicked.connect(self.delete_customer)
        action_layout.addWidget(delete_btn)
        
        # 导出客户按钮
        export_btn = QPushButton("导出客户")
        export_btn.clicked.connect(self.export_customers)
        action_layout.addWidget(export_btn)
        
        # 导入客户按钮
        import_btn = QPushButton("导入客户")
        import_btn.clicked.connect(self.import_customers)
        action_layout.addWidget(import_btn)
        
        action_layout.addStretch()
        search_layout.addLayout(action_layout)
        
        main_layout.addWidget(search_group)
        
        # 客户列表
        table_group = QGroupBox("客户列表")
        table_layout = QVBoxLayout(table_group)
        
        self.customer_table = QTableWidget()
        self.customer_table.setColumnCount(9)
        self.customer_table.setHorizontalHeaderLabels([
            "客户编码", "客户名称", "联系人", "联系电话", "邮箱", "地址",
            "客户等级", "信用额度", "状态"
        ])
        self.customer_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.customer_table.setEditTriggers(QTableWidget.NoEditTriggers)
        table_layout.addWidget(self.customer_table)
        
        main_layout.addWidget(table_group, 1)
    
    def load_customers(self, search_text="", search_type="all", level="", status="", min_credit="", max_credit=""):
        """加载客户列表"""
        query = """
            SELECT id, customer_code, name, contact_person, phone, email, address, level, credit_limit, status
            FROM customers
            WHERE 1=1
        """
        params = []
        
        if search_text:
            if search_type == "all":
                query += " AND (customer_code LIKE ? OR name LIKE ? OR contact_person LIKE ? OR phone LIKE ?)"
                params.extend([f"%{search_text}%", f"%{search_text}%", f"%{search_text}%", f"%{search_text}%"])
            elif search_type == "code":
                query += " AND customer_code LIKE ?"
                params.append(f"%{search_text}%")
            elif search_type == "name":
                query += " AND name LIKE ?"
                params.append(f"%{search_text}%")
            elif search_type == "contact":
                query += " AND contact_person LIKE ?"
                params.append(f"%{search_text}%")
            elif search_type == "phone":
                query += " AND phone LIKE ?"
                params.append(f"%{search_text}%")
        
        if level:
            query += " AND level = ?"
            params.append(level)
        
        if status:
            query += " AND status = ?"
            params.append(int(status))
        
        if min_credit:
            try:
                min_credit_value = float(min_credit)
                query += " AND credit_limit >= ?"
                params.append(min_credit_value)
            except ValueError:
                pass
        
        if max_credit:
            try:
                max_credit_value = float(max_credit)
                query += " AND credit_limit <= ?"
                params.append(max_credit_value)
            except ValueError:
                pass
        
        query += " ORDER BY id DESC"
        
        customers = self.db_manager.execute_query(query, params)
        
        self.customer_table.setRowCount(0)
        
        for row_idx, customer in enumerate(customers):
            self.customer_table.insertRow(row_idx)
            
            for col_idx, value in enumerate(customer[1:]):
                if col_idx == 8:  # 状态列
                    status_text = "启用" if value == 1 else "禁用"
                    item = QTableWidgetItem(status_text)
                    if value == 1:
                        item.setForeground(QColor("#27ae60"))
                    else:
                        item.setForeground(QColor("#e74c3c"))
                else:
                    item = QTableWidgetItem(str(value) if value is not None else "")
                
                item.setTextAlignment(Qt.AlignCenter)
                self.customer_table.setItem(row_idx, col_idx, item)
            
            self.customer_table.setRowHeight(row_idx, 30)
        
        # 调整列宽
        self.customer_table.resizeColumnsToContents()
    
    def search_customers(self):
        """搜索客户"""
        search_text = self.search_edit.text().strip()
        search_type = self.search_type_combo.currentData()
        level = self.level_combo.currentData()
        status = self.status_combo.currentData()
        min_credit = self.min_credit_edit.text().strip()
        max_credit = self.max_credit_edit.text().strip()
        self.load_customers(search_text, search_type, level, status, min_credit, max_credit)
    
    def reset_search(self):
        """重置搜索条件"""
        self.search_edit.clear()
        self.search_type_combo.setCurrentIndex(0)
        self.level_combo.setCurrentIndex(0)
        self.status_combo.setCurrentIndex(0)
        self.min_credit_edit.clear()
        self.max_credit_edit.clear()
        self.load_customers()
    
    def add_customer(self):
        """添加客户"""
        dialog = CustomerDialog(self.db_manager)
        if dialog.exec_() == QDialog.Accepted:
            self.load_customers()
    
    def edit_customer(self):
        """修改客户"""
        selected_row = self.customer_table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "警告", "请选择要修改的客户")
            return
        
        customer_code = self.customer_table.item(selected_row, 0).text()
        customer = self.db_manager.execute_query(
            "SELECT * FROM customers WHERE customer_code = ?",
            (customer_code,)
        )[0]
        
        dialog = CustomerDialog(self.db_manager, customer)
        if dialog.exec_() == QDialog.Accepted:
            self.load_customers()
    
    def delete_customer(self):
        """删除客户"""
        selected_row = self.customer_table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "警告", "请选择要删除的客户")
            return
        
        customer_code = self.customer_table.item(selected_row, 0).text()
        customer_name = self.customer_table.item(selected_row, 1).text()
        
        # 检查是否有销售记录
        sales_count = self.db_manager.execute_query(
            "SELECT COUNT(*) FROM sales_orders WHERE customer_id IN (SELECT id FROM customers WHERE customer_code = ?)",
            (customer_code,)
        )[0][0]
        
        if sales_count > 0:
            QMessageBox.warning(self, "警告", f"该客户已有 {sales_count} 条销售记录，无法删除")
            return
        
        reply = QMessageBox.question(
            self, "确认删除", f"确定要删除客户 '{customer_name}' 吗？",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.db_manager.execute_update(
                "DELETE FROM customers WHERE customer_code = ?",
                (customer_code,)
            )
            QMessageBox.information(self, "成功", "客户删除成功")
            self.load_customers()
    
    def refresh_data(self):
        """刷新数据"""
        self.load_customers()
    
    def export_customers(self):
        """导出客户数据为Excel文件"""
        # 获取所有客户数据
        query = """
            SELECT customer_code, name, contact_person, phone, email, address, level, credit_limit, status
            FROM customers
            ORDER BY id DESC
        """
        customers = self.db_manager.execute_query(query)
        
        if not customers:
            QMessageBox.information(self, "提示", "没有客户数据可以导出")
            return
        
        # 创建Excel工作簿
        wb = Workbook()
        ws = wb.active
        ws.title = "客户数据"
        
        # 设置表头
        headers = ["客户编码", "客户名称", "联系人", "联系电话", "邮箱", "地址", "客户等级", "信用额度", "状态"]
        ws.append(headers)
        
        # 写入数据
        for customer in customers:
            row_data = list(customer)
            # 将状态转换为文本
            row_data[8] = "启用" if row_data[8] == 1 else "禁用"
            ws.append(row_data)
        
        # 调整列宽
        for column in ws.columns:
            max_length = 0
            column_letter = column[0].column_letter
            for cell in column:
                try:
                    if len(str(cell.value)) > max_length:
                        max_length = len(str(cell.value))
                except:
                    pass
            adjusted_width = min(max_length + 2, 50)
            ws.column_dimensions[column_letter].width = adjusted_width
        
        # 保存文件
        file_path, _ = QFileDialog.getSaveFileName(
            self, "导出客户数据", f"客户数据_{datetime.now().strftime('%Y%m%d')}.xlsx", "Excel Files (*.xlsx)"
        )
        
        if file_path:
            try:
                wb.save(file_path)
                QMessageBox.information(self, "成功", f"客户数据已导出到 {file_path}")
            except Exception as e:
                QMessageBox.critical(self, "错误", f"导出失败: {str(e)}")
    
    def import_customers(self):
        """从Excel文件导入客户数据"""
        # 选择Excel文件
        file_path, _ = QFileDialog.getOpenFileName(
            self, "导入客户数据", "", "Excel Files (*.xlsx)"
        )
        
        if not file_path:
            return
        
        try:
            # 加载Excel文件
            wb = load_workbook(file_path)
            ws = wb.active
            
            # 读取数据
            data = []
            headers = [cell.value for cell in next(ws.iter_rows(min_row=1, max_row=1, values_only=False))]
            
            # 验证表头
            expected_headers = ["客户编码", "客户名称", "联系人", "联系电话", "邮箱", "地址", "客户等级", "信用额度", "状态"]
            if headers != expected_headers:
                QMessageBox.critical(self, "错误", f"Excel文件格式不正确，表头应为: {', '.join(expected_headers)}")
                return
            
            # 读取数据行
            for row in ws.iter_rows(min_row=2, values_only=True):
                if not row[0]:  # 跳过空行
                    continue
                
                # 转换状态
                status = 1 if row[8] == "启用" else 0
                
                data.append({
                    "customer_code": row[0],
                    "name": row[1],
                    "contact_person": row[2],
                    "phone": row[3],
                    "email": row[4],
                    "address": row[5],
                    "level": row[6],
                    "credit_limit": row[7],
                    "status": status
                })
            
            if not data:
                QMessageBox.information(self, "提示", "Excel文件中没有有效数据")
                return
            
            # 批量导入数据
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # 开始事务
            self.db_manager.connect()
            
            try:
                success_count = 0
                fail_count = 0
                
                for customer in data:
                    # 检查客户编码是否已存在
                    existing = self.db_manager.execute_query(
                        "SELECT id FROM customers WHERE customer_code = ?",
                        (customer["customer_code"],)
                    )
                    
                    if existing:
                        # 更新现有客户
                        self.db_manager.execute_update(
                            """
                            UPDATE customers SET name = ?, contact_person = ?, phone = ?, email = ?, address = ?,
                                   level = ?, credit_limit = ?, status = ?, updated_at = ?
                            WHERE customer_code = ?
                            """,
                            (
                                customer["name"], customer["contact_person"], customer["phone"], customer["email"],
                                customer["address"], customer["level"], customer["credit_limit"], customer["status"],
                                now, customer["customer_code"]
                            )
                        )
                    else:
                        # 添加新客户
                        self.db_manager.execute_update(
                            """
                            INSERT INTO customers (customer_code, name, contact_person, phone, email, address,
                                                 level, credit_limit, status, created_at, updated_at)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            """,
                            (
                                customer["customer_code"], customer["name"], customer["contact_person"], customer["phone"],
                                customer["email"], customer["address"], customer["level"], customer["credit_limit"],
                                customer["status"], now, now
                            )
                        )
                    
                    success_count += 1
                
                # 提交事务
                self.db_manager.conn.commit()
                
                QMessageBox.information(
                    self, "成功", f"客户数据导入完成！成功导入 {success_count} 条，失败 {fail_count} 条"
                )
                
                # 刷新数据
                self.load_customers()
                
            except Exception as e:
                # 回滚事务
                self.db_manager.conn.rollback()
                QMessageBox.critical(self, "错误", f"导入失败: {str(e)}")
            finally:
                # 断开连接
                self.db_manager.disconnect()
                
        except Exception as e:
            QMessageBox.critical(self, "错误", f"读取Excel文件失败: {str(e)}")

class CustomerDialog(QDialog):
    """客户对话框"""
    
    def __init__(self, db_manager, customer=None):
        super().__init__()
        self.db_manager = db_manager
        self.customer = customer
        self.is_edit = customer is not None
        self.init_ui()
    
    def init_ui(self):
        """初始化UI"""
        self.setWindowTitle("修改客户" if self.is_edit else "添加客户")
        self.setFixedWidth(400)
        
        layout = QVBoxLayout(self)
        
        form_group = QGroupBox("客户信息")
        form_layout = QFormLayout(form_group)
        form_layout.setSpacing(15)
        
        # 客户编码
        self.customer_code_edit = QLineEdit()
        self.customer_code_edit.setPlaceholderText("请输入客户编码")
        form_layout.addRow("客户编码:", self.customer_code_edit)
        
        # 客户名称
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("请输入客户名称")
        form_layout.addRow("客户名称:", self.name_edit)
        
        # 联系人
        self.contact_person_edit = QLineEdit()
        self.contact_person_edit.setPlaceholderText("请输入联系人")
        form_layout.addRow("联系人:", self.contact_person_edit)
        
        # 联系电话
        self.phone_edit = QLineEdit()
        self.phone_edit.setPlaceholderText("请输入联系电话")
        form_layout.addRow("联系电话:", self.phone_edit)
        
        # 邮箱
        self.email_edit = QLineEdit()
        self.email_edit.setPlaceholderText("请输入邮箱")
        form_layout.addRow("邮箱:", self.email_edit)
        
        # 地址
        self.address_edit = QTextEdit()
        self.address_edit.setPlaceholderText("请输入地址")
        self.address_edit.setFixedHeight(80)
        form_layout.addRow("地址:", self.address_edit)
        
        # 客户等级
        self.level_combo = QComboBox()
        self.level_combo.addItem("普通", "普通")
        self.level_combo.addItem("VIP", "VIP")
        self.level_combo.addItem("钻石", "钻石")
        form_layout.addRow("客户等级:", self.level_combo)
        
        # 信用额度
        self.credit_limit_spin = QDoubleSpinBox()
        self.credit_limit_spin.setRange(0, 9999999.99)
        self.credit_limit_spin.setDecimals(2)
        self.credit_limit_spin.setSingleStep(1000)
        form_layout.addRow("信用额度:", self.credit_limit_spin)
        
        # 状态
        self.status_combo = QComboBox()
        self.status_combo.addItem("启用", 1)
        self.status_combo.addItem("禁用", 0)
        form_layout.addRow("状态:", self.status_combo)
        
        layout.addWidget(form_group)
        
        # 按钮
        btn_layout = QHBoxLayout()
        btn_layout.setSpacing(10)
        btn_layout.addStretch()
        
        cancel_btn = QPushButton("取消")
        cancel_btn.clicked.connect(self.reject)
        btn_layout.addWidget(cancel_btn)
        
        ok_btn = QPushButton("确定")
        ok_btn.clicked.connect(self.accept)
        btn_layout.addWidget(ok_btn)
        
        layout.addLayout(btn_layout)
        
        # 填充数据
        if self.is_edit:
            self.customer_code_edit.setText(self.customer[1])
            self.customer_code_edit.setReadOnly(True)
            self.name_edit.setText(self.customer[2])
            self.contact_person_edit.setText(self.customer[3] or "")
            self.phone_edit.setText(self.customer[4])
            self.email_edit.setText(self.customer[5] or "")
            self.address_edit.setText(self.customer[6] or "")
            
            # 设置客户等级
            for i in range(self.level_combo.count()):
                if self.level_combo.itemData(i) == self.customer[7]:
                    self.level_combo.setCurrentIndex(i)
                    break
            
            self.credit_limit_spin.setValue(self.customer[8])
            self.status_combo.setCurrentIndex(0 if self.customer[9] == 1 else 1)
    
    def accept(self):
        """确认添加/修改"""
        customer_code = self.customer_code_edit.text().strip()
        name = self.name_edit.text().strip()
        contact_person = self.contact_person_edit.text().strip()
        phone = self.phone_edit.text().strip()
        email = self.email_edit.text().strip()
        address = self.address_edit.toPlainText().strip()
        level = self.level_combo.currentData()
        credit_limit = self.credit_limit_spin.value()
        status = self.status_combo.currentData()
        
        # 验证
        if not customer_code:
            QMessageBox.warning(self, "警告", "请输入客户编码")
            return
        
        if not name:
            QMessageBox.warning(self, "警告", "请输入客户名称")
            return
        
        if not phone:
            QMessageBox.warning(self, "警告", "请输入联系电话")
            return
        
        from datetime import datetime
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        if self.is_edit:
            # 修改客户
            self.db_manager.execute_update(
                """
                UPDATE customers SET name = ?, contact_person = ?, phone = ?, email = ?, address = ?,
                       level = ?, credit_limit = ?, status = ?, updated_at = ?
                WHERE customer_code = ?
                """,
                (name, contact_person, phone, email, address, level, credit_limit, status, now, customer_code)
            )
            QMessageBox.information(self, "成功", "客户修改成功")
        else:
            # 检查客户编码是否已存在
            existing = self.db_manager.execute_query(
                "SELECT id FROM customers WHERE customer_code = ?",
                (customer_code,)
            )
            if existing:
                QMessageBox.warning(self, "警告", "客户编码已存在")
                return
            
            # 添加客户
            self.db_manager.execute_update(
                """
                INSERT INTO customers (customer_code, name, contact_person, phone, email, address,
                                     level, credit_limit, status, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (customer_code, name, contact_person, phone, email, address, level, credit_limit, status, now, now)
            )
            QMessageBox.information(self, "成功", "客户添加成功")
        
        super().accept()
