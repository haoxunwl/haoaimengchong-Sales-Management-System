#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
库存管理模块
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QLineEdit, QComboBox, QTextEdit, QDialog, QFormLayout,
    QSpinBox, QDoubleSpinBox, QMessageBox, QGroupBox, QFileDialog
)
from openpyxl import Workbook, load_workbook
from openpyxl.styles import Font, Alignment, Border, Side
from datetime import datetime
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QColor
from database.db_manager import DBManager
from datetime import datetime

class InventoryManagement(QWidget):
    """库存管理类"""
    
    def __init__(self):
        super().__init__()
        self.db_manager = DBManager()
        self.init_ui()
        self.load_inventory()
    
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
            QPushButton#warning_btn {
                background-color: #f57c00;
            }
            QPushButton#warning_btn:hover {
                background-color: #ef6c00;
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
        search_layout = QHBoxLayout(search_group)
        search_layout.setSpacing(15)
        
        # 搜索框
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("请输入商品名称或编码")
        self.search_edit.setFixedWidth(200)
        search_layout.addWidget(self.search_edit)
        
        # 搜索按钮
        search_btn = QPushButton("搜索")
        search_btn.clicked.connect(self.search_inventory)
        search_layout.addWidget(search_btn)
        
        # 库存状态筛选
        self.stock_status_combo = QComboBox()
        self.stock_status_combo.setFixedWidth(150)
        self.stock_status_combo.addItem("全部状态", "")
        self.stock_status_combo.addItem("正常库存", "normal")
        self.stock_status_combo.addItem("低于预警", "warning")
        self.stock_status_combo.addItem("库存为零", "zero")
        search_layout.addWidget(self.stock_status_combo)
        
        search_layout.addStretch()
        
        # 库存预警按钮
        warning_btn = QPushButton("库存预警")
        warning_btn.setObjectName("warning_btn")
        warning_btn.clicked.connect(self.show_stock_warning)
        search_layout.addWidget(warning_btn)
        
        # 库存调整按钮
        adjust_btn = QPushButton("库存调整")
        adjust_btn.clicked.connect(self.adjust_inventory)
        search_layout.addWidget(adjust_btn)
        
        # 库存日志按钮
        log_btn = QPushButton("库存日志")
        log_btn.clicked.connect(self.show_inventory_logs)
        search_layout.addWidget(log_btn)
        
        # 导出按钮
        export_btn = QPushButton("导出库存")
        export_btn.clicked.connect(self.export_inventory)
        search_layout.addWidget(export_btn)
        
        # 导入按钮
        import_btn = QPushButton("导入库存")
        import_btn.clicked.connect(self.import_inventory)
        search_layout.addWidget(import_btn)
        
        main_layout.addWidget(search_group)
        
        # 库存列表
        table_group = QGroupBox("库存列表")
        table_layout = QVBoxLayout(table_group)
        
        self.inventory_table = QTableWidget()
        self.inventory_table.setColumnCount(10)
        self.inventory_table.setHorizontalHeaderLabels([
            "商品编码", "商品名称", "分类", "品牌", "规格", "单位",
            "当前库存", "最低库存", "库存状态", "操作"
        ])
        self.inventory_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.inventory_table.setEditTriggers(QTableWidget.NoEditTriggers)
        table_layout.addWidget(self.inventory_table)
        
        main_layout.addWidget(table_group, 1)
    
    def load_inventory(self, search_text="", stock_status=""):
        """加载库存列表"""
        query = """
            SELECT p.id, p.product_code, p.name, c.name, p.brand, p.spec, p.unit,
                   p.stock_quantity, p.min_stock
            FROM products p
            LEFT JOIN product_categories c ON p.category_id = c.id
            WHERE p.status = 1
        """
        params = []
        
        if search_text:
            query += " AND (p.product_code LIKE ? OR p.name LIKE ?)"
            params.extend([f"%{search_text}%", f"%{search_text}%"])
        
        query += " ORDER BY p.id DESC"
        
        products = self.db_manager.execute_query(query, params)
        
        self.inventory_table.setRowCount(0)
        
        for row_idx, product in enumerate(products):
            self.inventory_table.insertRow(row_idx)
            
            # 计算库存状态
            stock_quantity = product[7]
            min_stock = product[8]
            
            if stock_quantity <= 0:
                stock_status_text = "库存为零"
                stock_status_color = QColor("#e74c3c")
            elif stock_quantity < min_stock:
                stock_status_text = "低于预警"
                stock_status_color = QColor("#f39c12")
            else:
                stock_status_text = "正常库存"
                stock_status_color = QColor("#27ae60")
            
            # 只显示符合筛选条件的商品
            if stock_status:
                if stock_status == "normal" and stock_quantity >= min_stock:
                    pass
                elif stock_status == "warning" and 0 < stock_quantity < min_stock:
                    pass
                elif stock_status == "zero" and stock_quantity <= 0:
                    pass
                else:
                    continue
            
            # 填充数据
            for col_idx, value in enumerate(product[1:9]):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignCenter)
                self.inventory_table.setItem(row_idx, col_idx, item)
            
            # 库存状态列
            status_item = QTableWidgetItem(stock_status_text)
            status_item.setTextAlignment(Qt.AlignCenter)
            status_item.setForeground(stock_status_color)
            self.inventory_table.setItem(row_idx, 8, status_item)
            
            # 操作列
            action_item = QTableWidgetItem("查看详情")
            action_item.setTextAlignment(Qt.AlignCenter)
            action_item.setForeground(QColor("#3498db"))
            self.inventory_table.setItem(row_idx, 9, action_item)
            
            self.inventory_table.setRowHeight(row_idx, 30)
        
        # 调整列宽
        self.inventory_table.resizeColumnsToContents()
    
    def search_inventory(self):
        """搜索库存"""
        search_text = self.search_edit.text().strip()
        stock_status = self.stock_status_combo.currentData()
        self.load_inventory(search_text, stock_status)
    
    def show_stock_warning(self):
        """显示库存预警"""
        # 筛选出低于预警的商品
        self.stock_status_combo.setCurrentIndex(2)  # 低于预警
        self.load_inventory("", "warning")
    
    def adjust_inventory(self):
        """库存调整"""
        selected_row = self.inventory_table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "警告", "请选择要调整库存的商品")
            return
        
        product_code = self.inventory_table.item(selected_row, 0).text()
        product_name = self.inventory_table.item(selected_row, 1).text()
        current_stock = int(self.inventory_table.item(selected_row, 6).text())
        
        # 简单的库存调整对话框
        from PyQt5.QtWidgets import QDialog, QFormLayout, QLabel, QSpinBox, QPushButton, QHBoxLayout
        
        dialog = QDialog(self)
        dialog.setWindowTitle(f"调整商品 '{product_name}' 的库存")
        dialog.setFixedWidth(350)
        
        layout = QVBoxLayout(dialog)
        
        form_layout = QFormLayout()
        
        # 当前库存
        current_stock_label = QLabel(f"当前库存: {current_stock}")
        form_layout.addRow(QLabel("当前库存:"), current_stock_label)
        
        # 调整数量
        self.adjust_quantity_spin = QSpinBox()
        self.adjust_quantity_spin.setRange(-current_stock, 999999)
        self.adjust_quantity_spin.setValue(0)
        form_layout.addRow(QLabel("调整数量:"), self.adjust_quantity_spin)
        
        # 调整后库存
        self.new_stock_label = QLabel(f"调整后库存: {current_stock}")
        form_layout.addRow(QLabel("调整后库存:"), self.new_stock_label)
        
        # 连接信号
        self.adjust_quantity_spin.valueChanged.connect(lambda value: self.new_stock_label.setText(f"调整后库存: {current_stock + value}"))
        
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
            adjust_quantity = self.adjust_quantity_spin.value()
            if adjust_quantity == 0:
                QMessageBox.warning(self, "警告", "调整数量不能为0")
                return
            
            new_stock = current_stock + adjust_quantity
            
            # 更新库存
            self.db_manager.execute_update(
                "UPDATE products SET stock_quantity = ?, updated_at = ? WHERE product_code = ?",
                (new_stock, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), product_code)
            )
            
            # 记录库存变动日志
            self.db_manager.execute_update(
                "INSERT INTO inventory_logs (product_id, change_type, change_quantity, before_quantity, after_quantity, operator_id, operation_time, remark) VALUES ((SELECT id FROM products WHERE product_code = ?), ?, ?, ?, ?, ?, ?, ?)",
                (product_code, "调整", adjust_quantity, current_stock, new_stock, 1, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "手动调整库存")
            )
            
            QMessageBox.information(self, "成功", f"商品 '{product_name}' 的库存已调整，调整数量: {adjust_quantity}，调整后库存: {new_stock}")
            self.load_inventory()
    
    def refresh_data(self):
        """刷新数据"""
        self.load_inventory()
    
    def show_inventory_logs(self):
        """显示库存变动日志"""
        from PyQt5.QtWidgets import QDialog, QVBoxLayout, QHBoxLayout, QGroupBox, QTableWidget, QTableWidgetItem, QLabel, QPushButton, QLineEdit, QComboBox
        
        dialog = QDialog(self)
        dialog.setWindowTitle("库存变动日志")
        dialog.setMinimumSize(1000, 600)
        
        main_layout = QVBoxLayout(dialog)
        
        # 搜索和筛选区域
        search_group = QGroupBox("搜索和筛选")
        search_layout = QHBoxLayout(search_group)
        search_layout.setSpacing(15)
        
        # 商品搜索
        self.log_search_edit = QLineEdit()
        self.log_search_edit.setPlaceholderText("请输入商品编码或名称")
        self.log_search_edit.setFixedWidth(200)
        search_layout.addWidget(self.log_search_edit)
        
        # 变动类型筛选
        self.change_type_combo = QComboBox()
        self.change_type_combo.setFixedWidth(150)
        self.change_type_combo.addItem("全部类型", "")
        self.change_type_combo.addItem("销售", "销售")
        self.change_type_combo.addItem("退货", "退货")
        self.change_type_combo.addItem("调整", "调整")
        search_layout.addWidget(self.change_type_combo)
        
        # 搜索按钮
        log_search_btn = QPushButton("搜索")
        log_search_btn.clicked.connect(self.search_inventory_logs)
        search_layout.addWidget(log_search_btn)
        
        # 刷新按钮
        log_refresh_btn = QPushButton("刷新")
        log_refresh_btn.clicked.connect(lambda: self.load_inventory_logs(self.log_table))
        search_layout.addWidget(log_refresh_btn)
        
        search_layout.addStretch()
        main_layout.addWidget(search_group)
        
        # 日志列表
        table_group = QGroupBox("库存变动日志")
        table_layout = QVBoxLayout(table_group)
        
        self.log_table = QTableWidget()
        self.log_table.setColumnCount(10)
        self.log_table.setHorizontalHeaderLabels([
            "日志ID", "商品编码", "商品名称", "变动类型", "变动数量",
            "变动前库存", "变动后库存", "操作员", "操作时间", "备注"
        ])
        self.log_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.log_table.setEditTriggers(QTableWidget.NoEditTriggers)
        table_layout.addWidget(self.log_table)
        
        main_layout.addWidget(table_group, 1)
        
        # 加载初始数据
        self.load_inventory_logs(self.log_table)
        
        dialog.exec_()
    
    def load_inventory_logs(self, table_widget, search_text="", change_type=""):
        """加载库存变动日志"""
        query = """
            SELECT il.id, p.product_code, p.name, il.change_type, il.change_quantity, 
                   il.before_quantity, il.after_quantity, u.username, il.operation_time, il.remark
            FROM inventory_logs il
            LEFT JOIN products p ON il.product_id = p.id
            LEFT JOIN users u ON il.operator_id = u.id
            WHERE 1=1
        """
        params = []
        
        if search_text:
            query += " AND (p.product_code LIKE ? OR p.name LIKE ?)"
            params.extend([f"%{search_text}%", f"%{search_text}%"])
        
        if change_type:
            query += " AND il.change_type = ?"
            params.append(change_type)
        
        query += " ORDER BY il.operation_time DESC"
        
        logs = self.db_manager.execute_query(query, params)
        
        table_widget.setRowCount(0)
        
        for row_idx, log in enumerate(logs):
            table_widget.insertRow(row_idx)
            for col_idx, value in enumerate(log):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignCenter)
                table_widget.setItem(row_idx, col_idx, item)
            table_widget.setRowHeight(row_idx, 30)
        
        # 调整列宽
        table_widget.resizeColumnsToContents()
    
    def search_inventory_logs(self):
        """搜索库存日志"""
        search_text = self.log_search_edit.text().strip()
        change_type = self.change_type_combo.currentData()
        self.load_inventory_logs(self.log_table, search_text, change_type)
    
    def export_inventory(self):
        """导出库存数据到Excel"""
        # 获取所有库存数据
        query = """
            SELECT p.product_code, p.name, c.name, p.brand, p.spec, p.unit, 
                   p.purchase_price, p.selling_price, p.stock_quantity, p.min_stock
            FROM products p
            LEFT JOIN product_categories c ON p.category_id = c.id
            WHERE p.status = 1
            ORDER BY p.id DESC
        """
        products = self.db_manager.execute_query(query)
        
        if not products:
            QMessageBox.warning(self, "警告", "没有可导出的库存数据")
            return
        
        # 创建Excel工作簿
        wb = Workbook()
        ws = wb.active
        ws.title = "库存清单"
        
        # 设置表头
        headers = ["商品编码", "商品名称", "分类", "品牌", "规格", "单位", 
                  "采购价", "销售价", "当前库存", "最低库存"]
        ws.append(headers)
        
        # 设置表头样式
        header_font = Font(bold=True, color="000000", size=12)
        header_alignment = Alignment(horizontal="center", vertical="center")
        thin_border = Border(left=Side(style='thin'), right=Side(style='thin'), 
                           top=Side(style='thin'), bottom=Side(style='thin'))
        
        for cell in ws[1]:
            cell.font = header_font
            cell.alignment = header_alignment
            cell.border = thin_border
        
        # 填充数据
        for product in products:
            ws.append(product)
        
        # 设置数据样式
        data_alignment = Alignment(horizontal="center", vertical="center")
        for row in ws.iter_rows(min_row=2, max_row=ws.max_row, min_col=1, max_col=ws.max_column):
            for cell in row:
                cell.alignment = data_alignment
                cell.border = thin_border
        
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
            adjusted_width = min(max_length + 2, 30)
            ws.column_dimensions[column_letter].width = adjusted_width
        
        # 保存文件
        file_path, _ = QFileDialog.getSaveFileName(
            self, "导出库存数据", f"库存清单_{datetime.now().strftime('%Y%m%d_%H%M%S')}.xlsx", 
            "Excel Files (*.xlsx);;All Files (*)"
        )
        
        if file_path:
            try:
                wb.save(file_path)
                QMessageBox.information(self, "成功", f"库存数据已导出到：{file_path}")
            except Exception as e:
                QMessageBox.critical(self, "错误", f"导出失败：{str(e)}")
    
    def import_inventory(self):
        """从Excel导入库存数据"""
        # 打开文件选择对话框
        file_path, _ = QFileDialog.getOpenFileName(
            self, "导入库存数据", "", "Excel Files (*.xlsx);;All Files (*)"
        )
        
        if not file_path:
            return
        
        try:
            # 加载Excel文件
            wb = load_workbook(file_path)
            ws = wb.active
            
            # 检查表头是否正确
            expected_headers = ["商品编码", "商品名称", "分类", "品牌", "规格", "单位", 
                              "采购价", "销售价", "当前库存", "最低库存"]
            actual_headers = [cell.value for cell in ws[1]]
            
            if actual_headers != expected_headers:
                QMessageBox.warning(self, "警告", "Excel文件格式不正确，请使用正确的模板")
                return
            
            # 读取数据
            success_count = 0
            error_count = 0
            error_messages = []
            
            for row_idx, row in enumerate(ws.iter_rows(min_row=2, values_only=True), start=2):
                if not row[0]:  # 跳过空行
                    continue
                
                product_code, name, category_name, brand, spec, unit, purchase_price, selling_price, stock_quantity, min_stock = row
                
                # 验证必填字段
                if not all([product_code, name, category_name, unit, purchase_price, selling_price]):
                    error_count += 1
                    error_messages.append(f"第{row_idx}行：必填字段不能为空")
                    continue
                
                # 获取分类ID
                category_query = "SELECT id FROM product_categories WHERE name = ?"
                category_result = self.db_manager.execute_query(category_query, (category_name,))
                
                if not category_result:
                    error_count += 1
                    error_messages.append(f"第{row_idx}行：分类 '{category_name}' 不存在")
                    continue
                
                category_id = category_result[0][0]
                
                # 检查商品是否已存在
                product_query = "SELECT id, stock_quantity FROM products WHERE product_code = ?"
                product_result = self.db_manager.execute_query(product_query, (product_code,))
                
                now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                
                if product_result:
                    # 更新现有商品
                    product_id = product_result[0][0]
                    old_stock = product_result[0][1]
                    
                    # 更新商品信息
                    update_query = """
                        UPDATE products SET name = ?, category_id = ?, brand = ?, spec = ?, unit = ?, 
                               purchase_price = ?, selling_price = ?, stock_quantity = ?, min_stock = ?, 
                               updated_at = ?
                        WHERE product_code = ?
                    """
                    self.db_manager.execute_update(update_query, (
                        name, category_id, brand, spec, unit, purchase_price, selling_price, 
                        stock_quantity, min_stock, now, product_code
                    ))
                    
                    # 记录库存变动日志
                    if stock_quantity != old_stock:
                        change_quantity = stock_quantity - old_stock
                        self.db_manager.execute_update(
                            "INSERT INTO inventory_logs (product_id, change_type, change_quantity, before_quantity, after_quantity, operator_id, operation_time, remark) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                            (product_id, "导入", change_quantity, old_stock, stock_quantity, 1, now, "Excel导入更新库存")
                        )
                else:
                    # 新增商品
                    insert_query = """
                        INSERT INTO products (product_code, name, category_id, brand, spec, unit, 
                                             purchase_price, selling_price, stock_quantity, min_stock, 
                                             status, created_at, updated_at)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """
                    product_id = self.db_manager.execute_update(insert_query, (
                        product_code, name, category_id, brand, spec, unit, purchase_price, selling_price, 
                        stock_quantity, min_stock, 1, now, now
                    ))
                    
                    # 记录库存变动日志
                    self.db_manager.execute_update(
                        "INSERT INTO inventory_logs (product_id, change_type, change_quantity, before_quantity, after_quantity, operator_id, operation_time, remark) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                        (product_id, "导入", stock_quantity, 0, stock_quantity, 1, now, "Excel导入新增商品")
                    )
                
                success_count += 1
            
            # 显示导入结果
            result_msg = f"导入完成！成功导入 {success_count} 条数据，失败 {error_count} 条数据"
            if error_count > 0:
                result_msg += "\n\n错误详情：\n" + "\n".join(error_messages[:10])  # 只显示前10条错误
                if error_count > 10:
                    result_msg += f"\n... 还有 {error_count - 10} 条错误未显示"
                QMessageBox.warning(self, "导入结果", result_msg)
            else:
                QMessageBox.information(self, "导入结果", result_msg)
            
            # 刷新库存列表
            self.load_inventory()
            
        except Exception as e:
            QMessageBox.critical(self, "错误", f"导入失败：{str(e)}")
