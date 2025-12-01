#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
商品管理模块
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QLineEdit, QComboBox, QTextEdit, QDialog, QFormLayout,
    QSpinBox, QDoubleSpinBox, QMessageBox, QGroupBox, QGridLayout, QFileDialog
)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont, QColor
from database.db_manager import DBManager
from openpyxl import Workbook, load_workbook
from datetime import datetime

class ProductManagement(QWidget):
    """商品管理类"""
    
    def __init__(self):
        super().__init__()
        self.db_manager = DBManager()
        self.init_ui()
        self.load_products()
        self.load_categories()
    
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
        search_layout = QHBoxLayout(search_group)
        search_layout.setSpacing(15)
        
        # 搜索框
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText("请输入商品名称或编码")
        self.search_edit.setFixedWidth(200)
        search_layout.addWidget(self.search_edit)
        
        # 搜索按钮
        search_btn = QPushButton("搜索")
        search_btn.clicked.connect(self.search_products)
        search_layout.addWidget(search_btn)
        
        # 分类筛选
        self.category_combo = QComboBox()
        self.category_combo.setFixedWidth(150)
        search_layout.addWidget(self.category_combo)
        
        search_layout.addStretch()
        
        # 添加商品按钮
        add_btn = QPushButton("添加商品")
        add_btn.clicked.connect(self.add_product)
        search_layout.addWidget(add_btn)
        
        # 修改商品按钮
        edit_btn = QPushButton("修改商品")
        edit_btn.clicked.connect(self.edit_product)
        search_layout.addWidget(edit_btn)
        
        # 删除商品按钮
        delete_btn = QPushButton("删除商品")
        delete_btn.setObjectName("delete_btn")
        delete_btn.clicked.connect(self.delete_product)
        search_layout.addWidget(delete_btn)
        
        # 导出商品按钮
        export_btn = QPushButton("导出商品")
        export_btn.clicked.connect(self.export_products)
        search_layout.addWidget(export_btn)
        
        # 导入商品按钮
        import_btn = QPushButton("导入商品")
        import_btn.clicked.connect(self.import_products)
        search_layout.addWidget(import_btn)
        
        main_layout.addWidget(search_group)
        
        # 商品列表
        table_group = QGroupBox("商品列表")
        table_layout = QVBoxLayout(table_group)
        
        self.product_table = QTableWidget()
        self.product_table.setColumnCount(10)
        self.product_table.setHorizontalHeaderLabels([
            "商品编码", "商品名称", "分类", "品牌", "规格", "单位",
            "进价", "售价", "库存", "状态"
        ])
        self.product_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.product_table.setEditTriggers(QTableWidget.NoEditTriggers)
        table_layout.addWidget(self.product_table)
        
        main_layout.addWidget(table_group, 1)
    
    def load_products(self, search_text="", category_id=0):
        """加载商品列表"""
        query = """
            SELECT p.id, p.product_code, p.name, c.name, p.brand, p.spec, p.unit,
                   p.purchase_price, p.selling_price, p.stock_quantity, p.status
            FROM products p
            LEFT JOIN product_categories c ON p.category_id = c.id
            WHERE 1=1
        """
        params = []
        
        if search_text:
            query += " AND (p.product_code LIKE ? OR p.name LIKE ?)"
            params.extend([f"%{search_text}%", f"%{search_text}%"])
        
        if category_id > 0:
            query += " AND p.category_id = ?"
            params.append(category_id)
        
        query += " ORDER BY p.id DESC"
        
        products = self.db_manager.execute_query(query, params)
        
        self.product_table.setRowCount(0)
        
        for row_idx, product in enumerate(products):
            self.product_table.insertRow(row_idx)
            
            for col_idx, value in enumerate(product[1:]):
                if col_idx == 9:  # 状态列
                    status_text = "启用" if value == 1 else "禁用"
                    item = QTableWidgetItem(status_text)
                    if value == 1:
                        item.setForeground(QColor("#27ae60"))
                    else:
                        item.setForeground(QColor("#e74c3c"))
                else:
                    item = QTableWidgetItem(str(value))
                
                item.setTextAlignment(Qt.AlignCenter)
                self.product_table.setItem(row_idx, col_idx, item)
            
            # 保存商品ID到隐藏列
            self.product_table.setRowHeight(row_idx, 30)
        
        # 调整列宽
        self.product_table.resizeColumnsToContents()
    
    def load_categories(self):
        """加载商品分类"""
        self.category_combo.clear()
        self.category_combo.addItem("全部分类", 0)
        
        categories = self.db_manager.execute_query("SELECT id, name FROM product_categories ORDER BY name")
        for category in categories:
            self.category_combo.addItem(category[1], category[0])
    
    def search_products(self):
        """搜索商品"""
        search_text = self.search_edit.text().strip()
        category_id = self.category_combo.currentData()
        self.load_products(search_text, category_id)
    
    def add_product(self):
        """添加商品"""
        dialog = ProductDialog(self.db_manager)
        if dialog.exec_() == QDialog.Accepted:
            self.load_products()
            self.load_categories()
    
    def edit_product(self):
        """修改商品"""
        selected_row = self.product_table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "警告", "请选择要修改的商品")
            return
        
        product_code = self.product_table.item(selected_row, 0).text()
        product = self.db_manager.execute_query(
            "SELECT * FROM products WHERE product_code = ?",
            (product_code,)
        )[0]
        
        dialog = ProductDialog(self.db_manager, product)
        if dialog.exec_() == QDialog.Accepted:
            self.load_products()
            self.load_categories()
    
    def delete_product(self):
        """删除商品"""
        selected_row = self.product_table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "警告", "请选择要删除的商品")
            return
        
        product_code = self.product_table.item(selected_row, 0).text()
        product_name = self.product_table.item(selected_row, 1).text()
        
        reply = QMessageBox.question(
            self, "确认删除", f"确定要删除商品 '{product_name}' 吗？",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # 检查是否有销售记录
            sales_count = self.db_manager.execute_query(
                "SELECT COUNT(*) FROM sales_order_details WHERE product_id IN (SELECT id FROM products WHERE product_code = ?)",
                (product_code,)
            )[0][0]
            
            if sales_count > 0:
                QMessageBox.warning(self, "警告", f"该商品已有 {sales_count} 条销售记录，无法删除")
                return
            
            # 删除商品
            self.db_manager.execute_update(
                "DELETE FROM products WHERE product_code = ?",
                (product_code,)
            )
            QMessageBox.information(self, "成功", "商品删除成功")
            self.load_products()
    
    def refresh_data(self):
        """刷新数据"""
        self.load_products()
        self.load_categories()
    
    def export_products(self):
        """导出商品数据为Excel文件"""
        # 获取所有商品数据
        query = """
            SELECT p.product_code, p.name, c.name, p.brand, p.spec, p.unit, p.purchase_price, p.selling_price, p.stock_quantity, p.status
            FROM products p
            LEFT JOIN product_categories c ON p.category_id = c.id
            ORDER BY p.id DESC
        """
        products = self.db_manager.execute_query(query)
        
        if not products:
            QMessageBox.information(self, "提示", "没有商品数据可以导出")
            return
        
        # 创建Excel工作簿
        wb = Workbook()
        ws = wb.active
        ws.title = "商品数据"
        
        # 设置表头
        headers = ["商品编码", "商品名称", "分类", "品牌", "规格", "单位", "进价", "售价", "库存", "状态"]
        ws.append(headers)
        
        # 写入数据
        for product in products:
            row_data = list(product)
            # 将状态转换为文本
            row_data[9] = "启用" if row_data[9] == 1 else "禁用"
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
            self, "导出商品数据", f"商品数据_{datetime.now().strftime('%Y%m%d')}.xlsx", "Excel Files (*.xlsx)"
        )
        
        if file_path:
            try:
                wb.save(file_path)
                QMessageBox.information(self, "成功", f"商品数据已导出到 {file_path}")
            except Exception as e:
                QMessageBox.critical(self, "错误", f"导出失败: {str(e)}")
    
    def import_products(self):
        """从Excel文件导入商品数据"""
        # 选择Excel文件
        file_path, _ = QFileDialog.getOpenFileName(
            self, "导入商品数据", "", "Excel Files (*.xlsx)"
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
            expected_headers = ["商品编码", "商品名称", "分类", "品牌", "规格", "单位", "进价", "售价", "库存", "状态"]
            if headers != expected_headers:
                QMessageBox.critical(self, "错误", f"Excel文件格式不正确，表头应为: {', '.join(expected_headers)}")
                return
            
            # 读取数据行
            for row in ws.iter_rows(min_row=2, values_only=True):
                if not row[0]:  # 跳过空行
                    continue
                
                # 转换状态
                status = 1 if row[9] == "启用" else 0
                
                data.append({
                    "product_code": row[0],
                    "name": row[1],
                    "category_name": row[2],
                    "brand": row[3],
                    "spec": row[4],
                    "unit": row[5],
                    "purchase_price": row[6],
                    "selling_price": row[7],
                    "stock_quantity": row[8],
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
                
                # 获取所有分类
                categories = self.db_manager.execute_query("SELECT id, name FROM product_categories")
                category_map = {name: id for id, name in categories}
                
                for product in data:
                    # 获取分类ID
                    category_name = product["category_name"]
                    if category_name not in category_map:
                        # 创建新分类
                        self.db_manager.execute_update(
                            "INSERT INTO product_categories (name, description, created_at, updated_at) VALUES (?, ?, ?, ?)",
                            (category_name, f"导入时自动创建的分类: {category_name}", now, now)
                        )
                        # 获取新分类ID
                        category_id = self.db_manager.cursor.lastrowid
                        category_map[category_name] = category_id
                    else:
                        category_id = category_map[category_name]
                    
                    # 检查商品编码是否已存在
                    existing = self.db_manager.execute_query(
                        "SELECT id FROM products WHERE product_code = ?",
                        (product["product_code"],)
                    )
                    
                    if existing:
                        # 更新现有商品
                        self.db_manager.execute_update(
                            """
                            UPDATE products SET name = ?, category_id = ?, brand = ?, spec = ?, unit = ?, purchase_price = ?, selling_price = ?, stock_quantity = ?, status = ?, updated_at = ?
                            WHERE product_code = ?
                            """,
                            (
                                product["name"], category_id, product["brand"], product["spec"], product["unit"],
                                product["purchase_price"], product["selling_price"], product["stock_quantity"],
                                product["status"], now, product["product_code"]
                            )
                        )
                    else:
                        # 添加新商品
                        self.db_manager.execute_update(
                            """
                            INSERT INTO products (product_code, name, category_id, brand, spec, unit, purchase_price, selling_price, stock_quantity, min_stock, status, description, created_at, updated_at)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                            """,
                            (
                                product["product_code"], product["name"], category_id, product["brand"], product["spec"],
                                product["unit"], product["purchase_price"], product["selling_price"], product["stock_quantity"],
                                10, product["status"], "", now, now
                            )
                        )
                    
                    success_count += 1
                
                # 提交事务
                self.db_manager.conn.commit()
                
                QMessageBox.information(
                    self, "成功", f"商品数据导入完成！成功导入 {success_count} 条，失败 {fail_count} 条"
                )
                
                # 刷新数据
                self.load_products()
                self.load_categories()
                
            except Exception as e:
                # 回滚事务
                self.db_manager.conn.rollback()
                QMessageBox.critical(self, "错误", f"导入失败: {str(e)}")
            finally:
                # 断开连接
                self.db_manager.disconnect()
                
        except Exception as e:
            QMessageBox.critical(self, "错误", f"读取Excel文件失败: {str(e)}")

class ProductDialog(QDialog):
    """商品对话框"""
    
    def __init__(self, db_manager, product=None):
        super().__init__()
        self.db_manager = db_manager
        self.product = product
        self.is_edit = product is not None
        self.init_ui()
    
    def init_ui(self):
        """初始化UI"""
        self.setWindowTitle("修改商品" if self.is_edit else "添加商品")
        self.setFixedWidth(400)
        
        layout = QVBoxLayout(self)
        
        form_group = QGroupBox("商品信息")
        form_layout = QFormLayout(form_group)
        form_layout.setSpacing(15)
        
        # 商品编码
        self.product_code_edit = QLineEdit()
        self.product_code_edit.setPlaceholderText("请输入商品编码")
        form_layout.addRow("商品编码:", self.product_code_edit)
        
        # 商品名称
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText("请输入商品名称")
        form_layout.addRow("商品名称:", self.name_edit)
        
        # 商品分类
        self.category_combo = QComboBox()
        self.load_categories()
        form_layout.addRow("商品分类:", self.category_combo)
        
        # 品牌
        self.brand_edit = QLineEdit()
        self.brand_edit.setPlaceholderText("请输入品牌")
        form_layout.addRow("品牌:", self.brand_edit)
        
        # 规格
        self.spec_edit = QLineEdit()
        self.spec_edit.setPlaceholderText("请输入规格")
        form_layout.addRow("规格:", self.spec_edit)
        
        # 单位
        self.unit_edit = QLineEdit()
        self.unit_edit.setPlaceholderText("请输入单位")
        form_layout.addRow("单位:", self.unit_edit)
        
        # 进价
        self.purchase_price_spin = QDoubleSpinBox()
        self.purchase_price_spin.setRange(0.01, 999999.99)
        self.purchase_price_spin.setDecimals(2)
        self.purchase_price_spin.setSingleStep(0.01)
        form_layout.addRow("进价:", self.purchase_price_spin)
        
        # 售价
        self.selling_price_spin = QDoubleSpinBox()
        self.selling_price_spin.setRange(0.01, 999999.99)
        self.selling_price_spin.setDecimals(2)
        self.selling_price_spin.setSingleStep(0.01)
        form_layout.addRow("售价:", self.selling_price_spin)
        
        # 库存
        self.stock_quantity_spin = QSpinBox()
        self.stock_quantity_spin.setRange(0, 999999)
        form_layout.addRow("库存:", self.stock_quantity_spin)
        
        # 最低库存
        self.min_stock_spin = QSpinBox()
        self.min_stock_spin.setRange(0, 999999)
        self.min_stock_spin.setValue(10)
        form_layout.addRow("最低库存:", self.min_stock_spin)
        
        # 状态
        self.status_combo = QComboBox()
        self.status_combo.addItem("启用", 1)
        self.status_combo.addItem("禁用", 0)
        form_layout.addRow("状态:", self.status_combo)
        
        # 描述
        self.description_edit = QTextEdit()
        self.description_edit.setPlaceholderText("请输入商品描述")
        self.description_edit.setFixedHeight(80)
        form_layout.addRow("描述:", self.description_edit)
        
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
            self.product_code_edit.setText(self.product[1])
            self.product_code_edit.setReadOnly(True)
            self.name_edit.setText(self.product[2])
            
            # 设置分类
            for i in range(self.category_combo.count()):
                if self.category_combo.itemData(i) == self.product[3]:
                    self.category_combo.setCurrentIndex(i)
                    break
            
            self.brand_edit.setText(self.product[4] or "")
            self.spec_edit.setText(self.product[5] or "")
            self.unit_edit.setText(self.product[6])
            self.purchase_price_spin.setValue(self.product[7])
            self.selling_price_spin.setValue(self.product[8])
            self.stock_quantity_spin.setValue(self.product[9])
            self.min_stock_spin.setValue(self.product[10])
            self.status_combo.setCurrentIndex(0 if self.product[11] == 1 else 1)
            self.description_edit.setText(self.product[12] or "")
    
    def load_categories(self):
        """加载商品分类"""
        categories = self.db_manager.execute_query("SELECT id, name FROM product_categories ORDER BY name")
        for category in categories:
            self.category_combo.addItem(category[1], category[0])
    
    def accept(self):
        """确认添加/修改"""
        product_code = self.product_code_edit.text().strip()
        name = self.name_edit.text().strip()
        category_id = self.category_combo.currentData()
        brand = self.brand_edit.text().strip()
        spec = self.spec_edit.text().strip()
        unit = self.unit_edit.text().strip()
        purchase_price = self.purchase_price_spin.value()
        selling_price = self.selling_price_spin.value()
        stock_quantity = self.stock_quantity_spin.value()
        min_stock = self.min_stock_spin.value()
        status = self.status_combo.currentData()
        description = self.description_edit.toPlainText().strip()
        
        # 验证
        if not product_code:
            QMessageBox.warning(self, "警告", "请输入商品编码")
            return
        
        if not name:
            QMessageBox.warning(self, "警告", "请输入商品名称")
            return
        
        if not unit:
            QMessageBox.warning(self, "警告", "请输入单位")
            return
        
        from datetime import datetime
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        
        if self.is_edit:
            # 修改商品
            self.db_manager.execute_update(
                """
                UPDATE products SET name = ?, category_id = ?, brand = ?, spec = ?, unit = ?,
                       purchase_price = ?, selling_price = ?, stock_quantity = ?, min_stock = ?,
                       status = ?, description = ?, updated_at = ?
                WHERE product_code = ?
                """,
                (name, category_id, brand, spec, unit, purchase_price, selling_price, 
                 stock_quantity, min_stock, status, description, now, product_code)
            )
            QMessageBox.information(self, "成功", "商品修改成功")
        else:
            # 检查商品编码是否已存在
            existing = self.db_manager.execute_query(
                "SELECT id FROM products WHERE product_code = ?",
                (product_code,)
            )
            if existing:
                QMessageBox.warning(self, "警告", "商品编码已存在")
                return
            
            # 添加商品
            self.db_manager.execute_update(
                """
                INSERT INTO products (product_code, name, category_id, brand, spec, unit,
                                     purchase_price, selling_price, stock_quantity, min_stock,
                                     status, description, created_at, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (product_code, name, category_id, brand, spec, unit, purchase_price, 
                 selling_price, stock_quantity, min_stock, status, description, now, now)
            )
            QMessageBox.information(self, "成功", "商品添加成功")
        
        super().accept()
