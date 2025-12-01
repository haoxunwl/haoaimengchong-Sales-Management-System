#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
销售管理模块
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QLineEdit, QComboBox, QTextEdit, QDialog, QFormLayout,
    QSpinBox, QDoubleSpinBox, QMessageBox, QGroupBox, QDateEdit, QTabWidget,
    QFileDialog
)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont, QColor
from database.db_manager import DBManager
from openpyxl import Workbook, load_workbook
from datetime import datetime

class SalesManagement(QWidget):
    """销售管理类"""
    
    def __init__(self):
        super().__init__()
        self.db_manager = DBManager()
        self.init_ui()
        self.load_sales_orders()
    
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
            QLineEdit, QComboBox, QTextEdit, QDateEdit {
                border: 1px solid #dee2e6;
                border-radius: 6px;
                padding: 8px 12px;
                font-size: 12px;
                background-color: white;
            }
            QLineEdit:focus, QComboBox:focus, QTextEdit:focus, QDateEdit:focus {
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
        
        # 销售订单选项卡
        self.sales_orders_tab = QWidget()
        self.init_sales_orders_tab()
        self.tab_widget.addTab(self.sales_orders_tab, "销售订单")
        
        # 销售退货选项卡
        self.sales_returns_tab = QWidget()
        self.init_sales_returns_tab()
        self.tab_widget.addTab(self.sales_returns_tab, "销售退货")
    
    def init_sales_orders_tab(self):
        """初始化销售订单选项卡"""
        layout = QVBoxLayout(self.sales_orders_tab)
        
        # 搜索和操作区域
        search_group = QGroupBox("搜索和操作")
        search_layout = QHBoxLayout(search_group)
        search_layout.setSpacing(15)
        
        # 搜索框
        self.order_search_edit = QLineEdit()
        self.order_search_edit.setPlaceholderText("请输入订单编号或客户名称")
        self.order_search_edit.setFixedWidth(200)
        search_layout.addWidget(self.order_search_edit)
        
        # 搜索按钮
        search_btn = QPushButton("搜索")
        search_btn.clicked.connect(self.search_sales_orders)
        search_layout.addWidget(search_btn)
        
        # 订单状态筛选
        self.order_status_combo = QComboBox()
        self.order_status_combo.setFixedWidth(150)
        self.order_status_combo.addItem("全部状态", "")
        self.order_status_combo.addItem("待处理", "待处理")
        self.order_status_combo.addItem("已发货", "已发货")
        self.order_status_combo.addItem("已完成", "已完成")
        self.order_status_combo.addItem("已取消", "已取消")
        search_layout.addWidget(self.order_status_combo)
        
        search_layout.addStretch()
        
        # 新增订单按钮
        add_btn = QPushButton("新增订单")
        add_btn.clicked.connect(self.add_sales_order)
        search_layout.addWidget(add_btn)
        
        # 查看订单按钮
        view_btn = QPushButton("查看订单")
        view_btn.clicked.connect(self.view_sales_order)
        search_layout.addWidget(view_btn)
        
        # 修改订单按钮
        edit_btn = QPushButton("修改订单")
        edit_btn.clicked.connect(self.edit_sales_order)
        search_layout.addWidget(edit_btn)
        
        # 发货按钮
        ship_btn = QPushButton("发货")
        ship_btn.clicked.connect(self.ship_sales_order)
        search_layout.addWidget(ship_btn)
        
        # 完成订单按钮
        complete_btn = QPushButton("完成订单")
        complete_btn.clicked.connect(self.complete_sales_order)
        search_layout.addWidget(complete_btn)
        
        # 取消订单按钮
        cancel_btn = QPushButton("取消订单")
        cancel_btn.setObjectName("delete_btn")
        cancel_btn.clicked.connect(self.cancel_sales_order)
        search_layout.addWidget(cancel_btn)
        
        # 删除订单按钮
        delete_btn = QPushButton("删除订单")
        delete_btn.setObjectName("delete_btn")
        delete_btn.clicked.connect(self.delete_sales_order)
        search_layout.addWidget(delete_btn)
        
        # 导出Excel按钮
        export_btn = QPushButton("导出Excel")
        export_btn.clicked.connect(self.export_sales_orders_to_excel)
        search_layout.addWidget(export_btn)
        
        # 导入Excel按钮
        import_btn = QPushButton("导入Excel")
        import_btn.clicked.connect(self.import_sales_orders_from_excel)
        search_layout.addWidget(import_btn)
        
        layout.addWidget(search_group)
        
        # 订单列表
        table_group = QGroupBox("订单列表")
        table_layout = QVBoxLayout(table_group)
        
        self.sales_orders_table = QTableWidget()
        self.sales_orders_table.setColumnCount(9)
        self.sales_orders_table.setHorizontalHeaderLabels([
            "订单编号", "客户名称", "订单日期", "总金额", "折扣", "实际金额",
            "支付状态", "订单状态", "销售渠道"
        ])
        self.sales_orders_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.sales_orders_table.setEditTriggers(QTableWidget.NoEditTriggers)
        table_layout.addWidget(self.sales_orders_table)
        
        layout.addWidget(table_group, 1)
    
    def init_sales_returns_tab(self):
        """初始化销售退货选项卡"""
        layout = QVBoxLayout(self.sales_returns_tab)
        
        # 搜索和操作区域
        search_group = QGroupBox("搜索和操作")
        search_layout = QHBoxLayout(search_group)
        search_layout.setSpacing(15)
        
        # 搜索框
        self.return_search_edit = QLineEdit()
        self.return_search_edit.setPlaceholderText("请输入退货单号或客户名称")
        self.return_search_edit.setFixedWidth(200)
        search_layout.addWidget(self.return_search_edit)
        
        # 搜索按钮
        search_btn = QPushButton("搜索")
        search_btn.clicked.connect(self.search_sales_returns)
        search_layout.addWidget(search_btn)
        
        # 退货状态筛选
        self.return_status_combo = QComboBox()
        self.return_status_combo.setFixedWidth(150)
        self.return_status_combo.addItem("全部状态", "")
        self.return_status_combo.addItem("待审核", "待审核")
        self.return_status_combo.addItem("已审核", "已审核")
        self.return_status_combo.addItem("已完成", "已完成")
        self.return_status_combo.addItem("已拒绝", "已拒绝")
        search_layout.addWidget(self.return_status_combo)
        
        search_layout.addStretch()
        
        # 新增退货按钮
        add_btn = QPushButton("新增退货")
        add_btn.clicked.connect(self.add_sales_return)
        search_layout.addWidget(add_btn)
        
        # 查看退货按钮
        view_btn = QPushButton("查看退货")
        view_btn.clicked.connect(self.view_sales_return)
        search_layout.addWidget(view_btn)
        
        # 审核通过按钮
        approve_btn = QPushButton("审核通过")
        approve_btn.clicked.connect(self.approve_sales_return)
        search_layout.addWidget(approve_btn)
        
        # 拒绝审核按钮
        reject_btn = QPushButton("拒绝审核")
        reject_btn.setObjectName("delete_btn")
        reject_btn.clicked.connect(self.reject_sales_return)
        search_layout.addWidget(reject_btn)
        
        # 删除退货按钮
        delete_btn = QPushButton("删除退货")
        delete_btn.setObjectName("delete_btn")
        delete_btn.clicked.connect(self.delete_sales_return)
        search_layout.addWidget(delete_btn)
        
        layout.addWidget(search_group)
        
        # 退货列表
        table_group = QGroupBox("退货列表")
        table_layout = QVBoxLayout(table_group)
        
        self.sales_returns_table = QTableWidget()
        self.sales_returns_table.setColumnCount(8)
        self.sales_returns_table.setHorizontalHeaderLabels([
            "退货单号", "订单编号", "客户名称", "退货日期", "退货金额", "退货原因",
            "审核状态", "处理状态"
        ])
        self.sales_returns_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.sales_returns_table.setEditTriggers(QTableWidget.NoEditTriggers)
        table_layout.addWidget(self.sales_returns_table)
        
        layout.addWidget(table_group, 1)
        
        # 加载初始数据
        self.load_sales_returns()
    
    def load_sales_returns(self, search_text="", status=""):
        """加载销售退货列表"""
        query = """
            SELECT sr.id, sr.return_code, so.order_code, c.name, sr.return_date, sr.total_amount, 
                   sr.return_reason, sr.audit_status, sr.process_status
            FROM sales_returns sr
            LEFT JOIN sales_orders so ON sr.order_id = so.id
            LEFT JOIN customers c ON sr.customer_id = c.id
            WHERE 1=1
        """
        params = []
        
        if search_text:
            query += " AND (sr.return_code LIKE ? OR c.name LIKE ?)"
            params.extend([f"%{search_text}%", f"%{search_text}%"])
        
        if status:
            query += " AND sr.audit_status = ?"
            params.append(status)
        
        query += " ORDER BY sr.id DESC"
        
        returns = self.db_manager.execute_query(query, params)
        
        self.sales_returns_table.setRowCount(0)
        
        for row_idx, return_data in enumerate(returns):
            self.sales_returns_table.insertRow(row_idx)
            
            for col_idx, value in enumerate(return_data[1:]):
                if col_idx == 4:
                    # 金额类型，保留两位小数
                    item = QTableWidgetItem(f"{value:.2f}")
                    item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                else:
                    # 其他类型
                    item = QTableWidgetItem(str(value))
                    item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
                self.sales_returns_table.setItem(row_idx, col_idx, item)
            
            self.sales_returns_table.setRowHeight(row_idx, 30)
        
        # 调整列宽
        self.sales_returns_table.resizeColumnsToContents()
    
    def search_sales_returns(self):
        """搜索销售退货"""
        search_text = self.return_search_edit.text().strip()
        status = self.return_status_combo.currentData()
        self.load_sales_returns(search_text, status)
    
    def add_sales_return(self):
        """新增销售退货"""
        from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QGroupBox, 
                                    QFormLayout, QLabel, QComboBox, QDateEdit, 
                                    QLineEdit, QTableWidget, QTableWidgetItem, 
                                    QPushButton, QSpinBox, QDoubleSpinBox, QMessageBox)
        from PyQt5.QtCore import Qt, QDate
        from datetime import datetime
        
        class SalesReturnDialog(QDialog):
            """销售退货对话框"""
            
            def __init__(self, db_manager):
                super().__init__()
                self.db_manager = db_manager
                self.total_amount = 0.0
                self.return_items = []
                self.init_ui()
            
            def init_ui(self):
                """初始化UI"""
                self.setWindowTitle("新增销售退货")
                self.setMinimumSize(800, 600)
                
                main_layout = QVBoxLayout(self)
                
                # 退货基本信息
                return_info_group = QGroupBox("退货基本信息")
                return_info_layout = QFormLayout(return_info_group)
                
                # 退货编号（自动生成）
                self.return_code_edit = QLineEdit()
                self.return_code_edit.setText(f"SR{datetime.now().strftime('%Y%m%d%H%M%S')}")
                self.return_code_edit.setReadOnly(True)
                return_info_layout.addRow(QLabel("退货单号:"), self.return_code_edit)
                
                # 原订单选择
                self.order_combo = self.create_order_combo()
                return_info_layout.addRow(QLabel("原订单:"), self.order_combo)
                
                # 退货日期
                self.return_date_edit = QDateEdit()
                self.return_date_edit.setDate(QDate.currentDate())
                self.return_date_edit.setCalendarPopup(True)
                return_info_layout.addRow(QLabel("退货日期:"), self.return_date_edit)
                
                # 操作员
                self.operator_edit = QLineEdit()
                self.operator_edit.setText("admin")
                self.operator_edit.setReadOnly(True)
                return_info_layout.addRow(QLabel("操作员:"), self.operator_edit)
                
                main_layout.addWidget(return_info_group)
                
                # 商品选择和退货明细
                return_detail_group = QGroupBox("退货明细")
                return_detail_layout = QVBoxLayout(return_detail_group)
                
                # 商品选择区域
                product_select_layout = QHBoxLayout()
                
                # 商品选择
                product_select_layout.addWidget(QLabel("商品:"))
                self.product_combo = self.create_product_combo()
                product_select_layout.addWidget(self.product_combo)
                
                # 数量
                product_select_layout.addWidget(QLabel("数量:"))
                self.quantity_spin = QSpinBox()
                self.quantity_spin.setRange(1, 9999)
                self.quantity_spin.setValue(1)
                product_select_layout.addWidget(self.quantity_spin)
                
                # 单价（只读）
                product_select_layout.addWidget(QLabel("单价:"))
                self.price_edit = QDoubleSpinBox()
                self.price_edit.setReadOnly(True)
                self.price_edit.setDecimals(2)
                self.price_edit.setRange(0.01, 999999.99)
                product_select_layout.addWidget(self.price_edit)
                
                # 添加按钮
                add_btn = QPushButton("添加到退货单")
                add_btn.clicked.connect(self.add_return_item)
                product_select_layout.addWidget(add_btn)
                
                product_select_layout.addStretch()
                return_detail_layout.addLayout(product_select_layout)
                
                # 退货明细表格
                self.return_detail_table = QTableWidget()
                self.return_detail_table.setColumnCount(7)
                self.return_detail_table.setHorizontalHeaderLabels([
                    "商品编码", "商品名称", "规格", "单位", "数量", "单价", "金额"
                ])
                self.return_detail_table.setSelectionBehavior(QTableWidget.SelectRows)
                self.return_detail_table.setEditTriggers(QTableWidget.NoEditTriggers)
                return_detail_layout.addWidget(self.return_detail_table)
                
                # 删除行按钮
                delete_row_btn = QPushButton("删除选中行")
                delete_row_btn.clicked.connect(self.delete_return_item)
                return_detail_layout.addWidget(delete_row_btn)
                
                # 退货原因
                return_reason_group = QGroupBox("退货原因")
                return_reason_layout = QVBoxLayout(return_reason_group)
                
                self.return_reason_edit = QLineEdit()
                self.return_reason_edit.setPlaceholderText("请输入退货原因")
                return_reason_layout.addWidget(self.return_reason_edit)
                main_layout.addWidget(return_reason_group)
                
                # 退货金额信息
                amount_info_layout = QHBoxLayout()
                amount_info_layout.addStretch()
                
                # 合计金额
                amount_info_layout.addWidget(QLabel("合计金额:"))
                self.total_amount_edit = QDoubleSpinBox()
                self.total_amount_edit.setReadOnly(True)
                self.total_amount_edit.setDecimals(2)
                self.total_amount_edit.setRange(0.00, 9999999.99)
                amount_info_layout.addWidget(self.total_amount_edit)
                
                main_layout.addLayout(amount_info_layout)
                
                # 按钮
                btn_layout = QHBoxLayout()
                btn_layout.addStretch()
                
                cancel_btn = QPushButton("取消")
                cancel_btn.clicked.connect(self.reject)
                btn_layout.addWidget(cancel_btn)
                
                ok_btn = QPushButton("保存退货单")
                ok_btn.clicked.connect(self.accept)
                btn_layout.addWidget(ok_btn)
                
                main_layout.addLayout(btn_layout)
                
                # 连接商品选择信号
                self.product_combo.currentIndexChanged.connect(self.update_product_price)
                self.update_product_price()
            
            def create_order_combo(self):
                """创建原订单选择下拉框"""
                combo = QComboBox()
                orders = self.db_manager.execute_query(
                    "SELECT id, order_code, customer_id FROM sales_orders WHERE order_status IN ('待处理', '已发货', '已完成') ORDER BY id DESC"
                )
                for order in orders:
                    # 获取客户名称
                    customer = self.db_manager.execute_query(
                        "SELECT name FROM customers WHERE id = ?", (order[2],)
                    )[0][0]
                    combo.addItem(f"{order[1]} - {customer}", order)
                return combo
            
            def create_product_combo(self):
                """创建商品选择下拉框"""
                combo = QComboBox()
                self.products = self.db_manager.execute_query(
                    "SELECT id, product_code, name, spec, unit, selling_price, stock_quantity FROM products WHERE status = 1 ORDER BY name"
                )
                for product in self.products:
                    combo.addItem(f"{product[1]} - {product[2]}", product)
                return combo
            
            def update_product_price(self):
                """更新商品单价"""
                product = self.product_combo.currentData()
                if product:
                    self.price_edit.setValue(product[5])
            
            def add_return_item(self):
                """添加退货商品"""
                product = self.product_combo.currentData()
                if not product:
                    QMessageBox.warning(self, "警告", "请选择商品")
                    return
                
                quantity = self.quantity_spin.value()
                if quantity <= 0:
                    QMessageBox.warning(self, "警告", "数量必须大于0")
                    return
                
                # 计算金额
                price = product[5]
                amount = quantity * price
                
                # 检查是否已存在该商品
                for i in range(self.return_detail_table.rowCount()):
                    if self.return_detail_table.item(i, 0).text() == product[1]:
                        # 更新数量和金额
                        current_quantity = int(self.return_detail_table.item(i, 4).text())
                        new_quantity = current_quantity + quantity
                        
                        self.return_detail_table.setItem(i, 4, QTableWidgetItem(str(new_quantity)))
                        new_amount = new_quantity * price
                        self.return_detail_table.setItem(i, 6, QTableWidgetItem(f"{new_amount:.2f}"))
                        
                        # 更新退货项
                        for item in self.return_items:
                            if item["product_id"] == product[0]:
                                item["quantity"] = new_quantity
                                item["amount"] = new_amount
                                break
                        break
                else:
                    # 添加新行
                    row = self.return_detail_table.rowCount()
                    self.return_detail_table.insertRow(row)
                    
                    self.return_detail_table.setItem(row, 0, QTableWidgetItem(product[1]))
                    self.return_detail_table.setItem(row, 1, QTableWidgetItem(product[2]))
                    self.return_detail_table.setItem(row, 2, QTableWidgetItem(product[3]))
                    self.return_detail_table.setItem(row, 3, QTableWidgetItem(product[4]))
                    self.return_detail_table.setItem(row, 4, QTableWidgetItem(str(quantity)))
                    self.return_detail_table.setItem(row, 5, QTableWidgetItem(f"{price:.2f}"))
                    self.return_detail_table.setItem(row, 6, QTableWidgetItem(f"{amount:.2f}"))
                    
                    # 添加到退货项列表
                    self.return_items.append({
                        "product_id": product[0],
                        "product_code": product[1],
                        "name": product[2],
                        "spec": product[3],
                        "unit": product[4],
                        "quantity": quantity,
                        "price": price,
                        "amount": amount
                    })
                
                # 更新合计金额
                self.calculate_total_amount()
            
            def delete_return_item(self):
                """删除选中的退货商品"""
                selected_row = self.return_detail_table.currentRow()
                if selected_row < 0:
                    QMessageBox.warning(self, "警告", "请选择要删除的行")
                    return
                
                # 从退货项列表中删除
                product_code = self.return_detail_table.item(selected_row, 0).text()
                for i, item in enumerate(self.return_items):
                    if item["product_code"] == product_code:
                        del self.return_items[i]
                        break
                
                # 从表格中删除
                self.return_detail_table.removeRow(selected_row)
                
                # 更新合计金额
                self.calculate_total_amount()
            
            def calculate_total_amount(self):
                """计算合计金额"""
                self.total_amount = sum(item["amount"] for item in self.return_items)
                self.total_amount_edit.setValue(self.total_amount)
            
            def accept(self):
                """保存退货单"""
                if not self.return_items:
                    QMessageBox.warning(self, "警告", "退货单中没有商品")
                    return
                
                # 获取退货基本信息
                order = self.order_combo.currentData()
                if not order:
                    QMessageBox.warning(self, "警告", "请选择原订单")
                    return
                
                return_date = self.return_date_edit.date().toString("yyyy-MM-dd")
                return_reason = self.return_reason_edit.text().strip()
                
                if not return_reason:
                    QMessageBox.warning(self, "警告", "请输入退货原因")
                    return
                
                # 开始事务
                self.db_manager.connect()
                try:
                    # 插入退货单
                    self.db_manager.cursor.execute(
                        "INSERT INTO sales_returns (return_code, order_id, customer_id, user_id, return_date, total_amount, return_reason, audit_status, process_status, remark, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                        (self.return_code_edit.text(), order[0], order[2], 1, return_date, self.total_amount, return_reason, "待审核", "待处理", "", datetime.now().strftime("%Y-%m-%d %H:%M:%S"), datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
                    )
                    return_id = self.db_manager.cursor.lastrowid
                    
                    # 插入退货明细
                    for item in self.return_items:
                        self.db_manager.cursor.execute(
                            "INSERT INTO sales_return_details (return_id, product_id, quantity, unit_price, subtotal) VALUES (?, ?, ?, ?, ?)",
                            (return_id, item["product_id"], item["quantity"], item["price"], item["amount"])
                        )
                        
                        # 更新商品库存（增加）
                        self.db_manager.cursor.execute(
                            "UPDATE products SET stock_quantity = stock_quantity + ?, updated_at = ? WHERE id = ?",
                            (item["quantity"], datetime.now().strftime("%Y-%m-%d %H:%M:%S"), item["product_id"])
                        )
                        
                        # 记录库存变动日志
                        self.db_manager.cursor.execute(
                            "INSERT INTO inventory_logs (product_id, change_type, change_quantity, before_quantity, after_quantity, operator_id, operation_time, remark) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                            (item["product_id"], "退货", item["quantity"], item["quantity"] - item["quantity"], item["quantity"], 1, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), f"销售退货 {self.return_code_edit.text()}")
                        )
                    
                    # 提交事务
                    self.db_manager.conn.commit()
                    QMessageBox.information(self, "成功", "退货单保存成功")
                    super().accept()
                except Exception as e:
                    # 回滚事务
                    self.db_manager.conn.rollback()
                    QMessageBox.critical(self, "错误", f"退货单保存失败: {e}")
                finally:
                    self.db_manager.disconnect()
        
        dialog = SalesReturnDialog(self.db_manager)
        if dialog.exec_() == QDialog.Accepted:
            self.load_sales_returns()
    
    def view_sales_return(self):
        """查看销售退货"""
        selected_row = self.sales_returns_table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "警告", "请选择要查看的退货")
            return
        
        return_code = self.sales_returns_table.item(selected_row, 0).text()
        
        # 获取退货基本信息
        return_query = """
            SELECT sr.id, sr.return_code, so.order_code, c.name, sr.return_date, sr.total_amount, 
                   sr.return_reason, sr.audit_status, sr.process_status, sr.remark
            FROM sales_returns sr
            LEFT JOIN sales_orders so ON sr.order_id = so.id
            LEFT JOIN customers c ON sr.customer_id = c.id
            WHERE sr.return_code = ?
        """
        return_info = self.db_manager.execute_query(return_query, (return_code,))
        if not return_info:
            QMessageBox.warning(self, "警告", "退货单不存在")
            return
        
        return_info = return_info[0]
        
        # 获取退货明细
        return_details_query = """
            SELECT p.product_code, p.name, p.spec, p.unit, srd.quantity, srd.unit_price, srd.subtotal
            FROM sales_return_details srd
            JOIN products p ON srd.product_id = p.id
            WHERE srd.return_id = ?
        """
        return_details = self.db_manager.execute_query(return_details_query, (return_info[0],))
        
        # 创建退货详情对话框
        from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QGroupBox, 
                                    QFormLayout, QLabel, QTableWidget, QTableWidgetItem,
                                    QPushButton)
        from PyQt5.QtCore import Qt
        
        dialog = QDialog(self)
        dialog.setWindowTitle(f"退货详情 - {return_code}")
        dialog.setMinimumSize(800, 600)
        
        main_layout = QVBoxLayout(dialog)
        
        # 退货基本信息
        return_info_group = QGroupBox("退货基本信息")
        return_info_layout = QFormLayout(return_info_group)
        
        return_info_layout.addRow("退货单号:", QLabel(return_info[1]))
        return_info_layout.addRow("原订单号:", QLabel(return_info[2]))
        return_info_layout.addRow("客户名称:", QLabel(return_info[3]))
        return_info_layout.addRow("退货日期:", QLabel(str(return_info[4])))
        return_info_layout.addRow("退货金额:", QLabel(f"{return_info[5]:.2f}"))
        return_info_layout.addRow("退货原因:", QLabel(return_info[6]))
        return_info_layout.addRow("审核状态:", QLabel(return_info[7]))
        return_info_layout.addRow("处理状态:", QLabel(return_info[8]))
        return_info_layout.addRow("备注:", QLabel(return_info[9] if return_info[9] else "无"))
        
        main_layout.addWidget(return_info_group)
        
        # 退货明细
        return_detail_group = QGroupBox("退货明细")
        return_detail_layout = QVBoxLayout(return_detail_group)
        
        # 退货明细表格
        detail_table = QTableWidget()
        detail_table.setColumnCount(7)
        detail_table.setHorizontalHeaderLabels([
            "商品编码", "商品名称", "规格", "单位", "数量", "单价", "金额"
        ])
        
        # 填充退货明细
        detail_table.setRowCount(0)
        for row_idx, row_data in enumerate(return_details):
            detail_table.insertRow(row_idx)
            for col_idx, value in enumerate(row_data):
                if col_idx in (4, 5, 6):
                    # 数值类型，保留两位小数
                    item = QTableWidgetItem(f"{value:.2f}")
                    item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                else:
                    # 字符串类型
                    item = QTableWidgetItem(str(value))
                    item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
                detail_table.setItem(row_idx, col_idx, item)
            detail_table.setRowHeight(row_idx, 30)
        
        # 调整列宽
        detail_table.resizeColumnsToContents()
        return_detail_layout.addWidget(detail_table)
        
        main_layout.addWidget(return_detail_group, 1)
        
        # 按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(dialog.reject)
        btn_layout.addWidget(close_btn)
        
        main_layout.addLayout(btn_layout)
        
        dialog.exec_()
    
    def approve_sales_return(self):
        """审核通过销售退货"""
        selected_row = self.sales_returns_table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "警告", "请选择要审核的退货")
            return
        
        return_code = self.sales_returns_table.item(selected_row, 0).text()
        audit_status = self.sales_returns_table.item(selected_row, 6).text()
        
        # 只有待审核状态的退货才能审核通过
        if audit_status != "待审核":
            QMessageBox.warning(self, "警告", f"只有待审核状态的退货才能审核通过，当前审核状态为：{audit_status}")
            return
        
        reply = QMessageBox.question(
            self, "确认审核通过", f"确定要将退货单 '{return_code}' 审核通过吗？",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            from datetime import datetime
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # 更新退货单状态
            self.db_manager.execute_update(
                "UPDATE sales_returns SET audit_status = '已审核', process_status = '已完成', updated_at = ? WHERE return_code = ?",
                (now, return_code)
            )
            
            QMessageBox.information(self, "成功", "退货单审核通过成功")
            self.load_sales_returns()
    
    def reject_sales_return(self):
        """拒绝销售退货"""
        selected_row = self.sales_returns_table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "警告", "请选择要拒绝的退货")
            return
        
        return_code = self.sales_returns_table.item(selected_row, 0).text()
        audit_status = self.sales_returns_table.item(selected_row, 6).text()
        
        # 只有待审核状态的退货才能拒绝
        if audit_status != "待审核":
            QMessageBox.warning(self, "警告", f"只有待审核状态的退货才能拒绝，当前审核状态为：{audit_status}")
            return
        
        reply = QMessageBox.question(
            self, "确认拒绝", f"确定要将退货单 '{return_code}' 拒绝吗？",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            from datetime import datetime
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # 更新退货单状态
            self.db_manager.execute_update(
                "UPDATE sales_returns SET audit_status = '已拒绝', process_status = '已完成', updated_at = ? WHERE return_code = ?",
                (now, return_code)
            )
            
            QMessageBox.information(self, "成功", "退货单拒绝成功")
            self.load_sales_returns()
    
    def delete_sales_return(self):
        """删除销售退货"""
        selected_row = self.sales_returns_table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "警告", "请选择要删除的退货")
            return
        
        return_code = self.sales_returns_table.item(selected_row, 0).text()
        
        reply = QMessageBox.question(
            self, "删除退货", f"确定要删除退货单 '{return_code}' 吗？",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # 删除退货单
            self.db_manager.execute_update(
                "DELETE FROM sales_returns WHERE return_code = ?",
                (return_code,)
            )
            QMessageBox.information(self, "成功", "退货单删除成功")
            self.load_sales_returns()
    
    def load_sales_orders(self, search_text="", status=""):
        """加载销售订单列表"""
        query = """
            SELECT so.id, so.order_code, c.name, so.order_date, so.total_amount, so.discount, 
                   so.actual_amount, so.payment_status, so.order_status, so.sales_channel
            FROM sales_orders so
            LEFT JOIN customers c ON so.customer_id = c.id
            WHERE 1=1
        """
        params = []
        
        if search_text:
            query += " AND (so.order_code LIKE ? OR c.name LIKE ?)"
            params.extend([f"%{search_text}%", f"%{search_text}%"])
        
        if status:
            query += " AND so.order_status = ?"
            params.append(status)
        
        query += " ORDER BY so.id DESC"
        
        orders = self.db_manager.execute_query(query, params)
        
        self.sales_orders_table.setRowCount(0)
        
        for row_idx, order in enumerate(orders):
            self.sales_orders_table.insertRow(row_idx)
            
            for col_idx, value in enumerate(order[1:]):
                item = QTableWidgetItem(str(value))
                item.setTextAlignment(Qt.AlignCenter)
                self.sales_orders_table.setItem(row_idx, col_idx, item)
            
            self.sales_orders_table.setRowHeight(row_idx, 30)
        
        # 调整列宽
        self.sales_orders_table.resizeColumnsToContents()
    
    def search_sales_orders(self):
        """搜索销售订单"""
        search_text = self.order_search_edit.text().strip()
        status = self.order_status_combo.currentData()
        self.load_sales_orders(search_text, status)
    
    def search_sales_returns(self):
        """搜索销售退货"""
        # 暂时为空，等待功能开发
        pass
    
    def add_sales_order(self):
        """新增销售订单"""
        from PyQt5.QtWidgets import (
            QDialog, QVBoxLayout, QHBoxLayout, QGroupBox, QFormLayout, QLabel, 
            QComboBox, QDateEdit, QLineEdit, QTableWidget, QTableWidgetItem, 
            QPushButton, QSpinBox, QDoubleSpinBox, QMessageBox
        )
        from PyQt5.QtCore import Qt, QDate
        from datetime import datetime
        
        class SalesOrderDialog(QDialog):
            """销售订单对话框"""
            
            def __init__(self, db_manager):
                super().__init__()
                self.db_manager = db_manager
                self.total_amount = 0.0
                self.discount = 0.0
                self.actual_amount = 0.0
                self.order_items = []
                self.init_ui()
            
            def init_ui(self):
                """初始化UI"""
                self.setWindowTitle("新增销售订单")
                self.setMinimumSize(800, 600)
                
                main_layout = QVBoxLayout(self)
                
                # 订单基本信息
                order_info_group = QGroupBox("订单基本信息")
                order_info_layout = QFormLayout(order_info_group)
                
                # 订单编号（自动生成）
                self.order_code_edit = QLineEdit()
                self.order_code_edit.setText(f"SO{datetime.now().strftime('%Y%m%d%H%M%S')}")
                self.order_code_edit.setReadOnly(True)
                order_info_layout.addRow(QLabel("订单编号:"), self.order_code_edit)
                
                # 客户选择
                self.customer_combo = self.create_customer_combo()
                order_info_layout.addRow(QLabel("客户:"), self.customer_combo)
                
                # 订单日期
                self.order_date_edit = QDateEdit()
                self.order_date_edit.setDate(QDate.currentDate())
                self.order_date_edit.setCalendarPopup(True)
                order_info_layout.addRow(QLabel("订单日期:"), self.order_date_edit)
                
                # 操作员
                self.operator_edit = QLineEdit()
                self.operator_edit.setText("admin")
                self.operator_edit.setReadOnly(True)
                order_info_layout.addRow(QLabel("操作员:"), self.operator_edit)
                
                # 销售渠道
                self.sales_channel_combo = QComboBox()
                # 添加销售渠道选项
                sales_channels = ["线下门店", "线上销售", "电话销售", "微信销售", "抖音", "快手", "拼多多", "淘宝", "京东", "天猫", "其他"]
                for channel in sales_channels:
                    self.sales_channel_combo.addItem(channel)
                order_info_layout.addRow(QLabel("销售渠道:"), self.sales_channel_combo)
                
                main_layout.addWidget(order_info_group)
                
                # 商品选择和订单明细
                order_detail_group = QGroupBox("订单明细")
                order_detail_layout = QVBoxLayout(order_detail_group)
                
                # 商品选择区域
                product_select_layout = QHBoxLayout()
                
                # 商品选择
                product_select_layout.addWidget(QLabel("商品:"))
                self.product_combo = self.create_product_combo()
                product_select_layout.addWidget(self.product_combo)
                
                # 数量
                product_select_layout.addWidget(QLabel("数量:"))
                self.quantity_spin = QSpinBox()
                self.quantity_spin.setRange(1, 9999)
                self.quantity_spin.setValue(1)
                product_select_layout.addWidget(self.quantity_spin)
                
                # 单价（只读）
                product_select_layout.addWidget(QLabel("单价:"))
                self.price_edit = QDoubleSpinBox()
                self.price_edit.setReadOnly(True)
                self.price_edit.setDecimals(2)
                self.price_edit.setRange(0.01, 999999.99)
                product_select_layout.addWidget(self.price_edit)
                
                # 添加按钮
                add_btn = QPushButton("添加到订单")
                add_btn.clicked.connect(self.add_order_item)
                product_select_layout.addWidget(add_btn)
                
                product_select_layout.addStretch()
                order_detail_layout.addLayout(product_select_layout)
                
                # 订单明细表格
                self.order_detail_table = QTableWidget()
                self.order_detail_table.setColumnCount(6)
                self.order_detail_table.setHorizontalHeaderLabels([
                    "商品编码", "商品名称", "规格", "单位", "数量", "单价", "金额"
                ])
                self.order_detail_table.setSelectionBehavior(QTableWidget.SelectRows)
                self.order_detail_table.setEditTriggers(QTableWidget.NoEditTriggers)
                order_detail_layout.addWidget(self.order_detail_table)
                
                # 删除行按钮
                delete_row_btn = QPushButton("删除选中行")
                delete_row_btn.clicked.connect(self.delete_order_item)
                order_detail_layout.addWidget(delete_row_btn)
                
                main_layout.addWidget(order_detail_group)
                
                # 订单金额信息
                amount_info_layout = QHBoxLayout()
                amount_info_layout.addStretch()
                
                # 合计金额
                amount_info_layout.addWidget(QLabel("合计金额:"))
                self.total_amount_edit = QDoubleSpinBox()
                self.total_amount_edit.setReadOnly(True)
                self.total_amount_edit.setDecimals(2)
                self.total_amount_edit.setRange(0.00, 9999999.99)
                amount_info_layout.addWidget(self.total_amount_edit)
                
                # 折扣
                amount_info_layout.addWidget(QLabel("折扣:"))
                self.discount_spin = QDoubleSpinBox()
                self.discount_spin.setDecimals(2)
                self.discount_spin.setRange(0.00, 9999999.99)
                self.discount_spin.valueChanged.connect(self.calculate_actual_amount)
                amount_info_layout.addWidget(self.discount_spin)
                
                # 实际金额
                amount_info_layout.addWidget(QLabel("实际金额:"))
                self.actual_amount_edit = QDoubleSpinBox()
                self.actual_amount_edit.setReadOnly(True)
                self.actual_amount_edit.setDecimals(2)
                self.actual_amount_edit.setRange(0.00, 9999999.99)
                amount_info_layout.addWidget(self.actual_amount_edit)
                
                main_layout.addLayout(amount_info_layout)
                
                # 订单备注
                remark_group = QGroupBox("订单备注")
                remark_layout = QVBoxLayout(remark_group)
                
                self.remark_edit = QLineEdit()
                remark_layout.addWidget(self.remark_edit)
                
                main_layout.addWidget(remark_group)
                
                # 按钮
                btn_layout = QHBoxLayout()
                btn_layout.addStretch()
                
                cancel_btn = QPushButton("取消")
                cancel_btn.clicked.connect(self.reject)
                btn_layout.addWidget(cancel_btn)
                
                ok_btn = QPushButton("保存订单")
                ok_btn.clicked.connect(self.accept)
                btn_layout.addWidget(ok_btn)
                
                main_layout.addLayout(btn_layout)
                
                # 连接商品选择信号
                self.product_combo.currentIndexChanged.connect(self.update_product_price)
                self.update_product_price()
            
            def create_customer_combo(self):
                """创建客户选择下拉框"""
                combo = QComboBox()
                combo.setEditable(True)  # 设置为可编辑模式，允许手动输入客户名称
                customers = self.db_manager.execute_query(
                    "SELECT id, customer_code, name FROM customers WHERE status = 1 ORDER BY name"
                )
                for customer in customers:
                    combo.addItem(f"{customer[1]} - {customer[2]}", customer[0])
                return combo
            
            def create_product_combo(self):
                """创建商品选择下拉框"""
                combo = QComboBox()
                # 从数据库中获取最新的商品信息，确保与数据库同步
                self.products = self.db_manager.execute_query(
                    "SELECT id, product_code, name, spec, unit, selling_price, stock_quantity FROM products WHERE status = 1 AND stock_quantity > 0 ORDER BY name"
                )
                for product in self.products:
                    # 显示更完整的商品信息，包括商品编码、名称、规格和单位
                    combo.addItem(f"{product[1]} - {product[2]} - {product[3]} - {product[4]}", product)
                return combo
            
            def update_product_price(self):
                """更新商品单价"""
                product = self.product_combo.currentData()
                if product:
                    self.price_edit.setValue(product[5])
            
            def add_order_item(self):
                """添加订单商品"""
                product = self.product_combo.currentData()
                if not product:
                    QMessageBox.warning(self, "警告", "请选择商品")
                    return
                
                quantity = self.quantity_spin.value()
                if quantity <= 0:
                    QMessageBox.warning(self, "警告", "数量必须大于0")
                    return
                
                # 检查库存
                if quantity > product[6]:
                    QMessageBox.warning(self, "警告", f"库存不足，当前库存为 {product[6]}")
                    return
                
                # 计算金额
                price = product[5]
                amount = quantity * price
                
                # 检查是否已存在该商品
                for i in range(self.order_detail_table.rowCount()):
                    if self.order_detail_table.item(i, 0).text() == product[1]:
                        # 更新数量和金额
                        current_quantity = int(self.order_detail_table.item(i, 4).text())
                        new_quantity = current_quantity + quantity
                        
                        # 检查库存
                        if new_quantity > product[6]:
                            QMessageBox.warning(self, "警告", f"库存不足，当前库存为 {product[6]}")
                            return
                        
                        self.order_detail_table.setItem(i, 4, QTableWidgetItem(str(new_quantity)))
                        new_amount = new_quantity * price
                        self.order_detail_table.setItem(i, 6, QTableWidgetItem(f"{new_amount:.2f}"))
                        
                        # 更新订单项
                        for item in self.order_items:
                            if item["product_id"] == product[0]:
                                item["quantity"] = new_quantity
                                item["amount"] = new_amount
                                break
                        break
                else:
                    # 添加新行
                    row = self.order_detail_table.rowCount()
                    self.order_detail_table.insertRow(row)
                    
                    self.order_detail_table.setItem(row, 0, QTableWidgetItem(product[1]))
                    self.order_detail_table.setItem(row, 1, QTableWidgetItem(product[2]))
                    self.order_detail_table.setItem(row, 2, QTableWidgetItem(product[3]))
                    self.order_detail_table.setItem(row, 3, QTableWidgetItem(product[4]))
                    self.order_detail_table.setItem(row, 4, QTableWidgetItem(str(quantity)))
                    self.order_detail_table.setItem(row, 5, QTableWidgetItem(f"{price:.2f}"))
                    self.order_detail_table.setItem(row, 6, QTableWidgetItem(f"{amount:.2f}"))
                    
                    # 添加到订单项列表
                    self.order_items.append({
                        "product_id": product[0],
                        "product_code": product[1],
                        "name": product[2],
                        "spec": product[3],
                        "unit": product[4],
                        "quantity": quantity,
                        "price": price,
                        "amount": amount
                    })
                
                # 更新合计金额
                self.calculate_total_amount()
            
            def delete_order_item(self):
                """删除选中的订单商品"""
                selected_row = self.order_detail_table.currentRow()
                if selected_row < 0:
                    QMessageBox.warning(self, "警告", "请选择要删除的行")
                    return
                
                # 从订单项列表中删除
                product_code = self.order_detail_table.item(selected_row, 0).text()
                for i, item in enumerate(self.order_items):
                    if item["product_code"] == product_code:
                        del self.order_items[i]
                        break
                
                # 从表格中删除
                self.order_detail_table.removeRow(selected_row)
                
                # 更新合计金额
                self.calculate_total_amount()
            
            def calculate_total_amount(self):
                """计算合计金额"""
                self.total_amount = sum(item["amount"] for item in self.order_items)
                self.total_amount_edit.setValue(self.total_amount)
                self.calculate_actual_amount()
            
            def calculate_actual_amount(self):
                """计算实际金额"""
                self.discount = self.discount_spin.value()
                self.actual_amount = self.total_amount - self.discount
                self.actual_amount_edit.setValue(self.actual_amount)
            
            def accept(self):
                """保存订单"""
                if not self.order_items:
                    QMessageBox.warning(self, "警告", "订单中没有商品")
                    return
                
                # 获取订单基本信息
                customer_text = self.customer_combo.currentText().strip()
                order_date = self.order_date_edit.date().toString("yyyy-MM-dd")
                
                # 开始事务
                self.db_manager.connect()
                try:
                    # 处理客户信息
                    customer_id = self.customer_combo.currentData()
                    if not customer_id:
                        # 用户手动输入了新客户名称
                        # 提取客户名称（去掉可能的客户编码前缀）
                        if " - " in customer_text:
                            customer_name = customer_text.split(" - ")[1].strip()
                        else:
                            customer_name = customer_text.strip()
                        
                        # 检查客户是否已存在
                        self.db_manager.cursor.execute(
                            "SELECT id FROM customers WHERE name = ? AND status = 1",
                            (customer_name,)
                        )
                        existing_customer = self.db_manager.cursor.fetchone()
                        
                        if existing_customer:
                            # 客户已存在，直接使用其ID
                            customer_id = existing_customer[0]
                        else:
                            # 客户不存在，创建新客户
                            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                            # 生成客户编码
                            self.db_manager.cursor.execute(
                                "SELECT MAX(CAST(SUBSTR(customer_code, 3) AS INTEGER)) FROM customers"
                            )
                            max_code = self.db_manager.cursor.fetchone()[0]
                            new_code = f"KH{str((max_code or 0) + 1).zfill(4)}"
                            
                            # 插入新客户
                            self.db_manager.cursor.execute(
                                "INSERT INTO customers (customer_code, name, contact_person, phone, email, address, level, credit_limit, status, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                                (new_code, customer_name, "", "", "", "", "普通", 0, 1, now, now)
                            )
                            customer_id = self.db_manager.cursor.lastrowid
                    
                    # 获取销售渠道
                    sales_channel = self.sales_channel_combo.currentText()
                    
                    # 插入订单，默认状态为已发货
                    self.db_manager.cursor.execute(
                        "INSERT INTO sales_orders (order_code, customer_id, user_id, order_date, total_amount, discount, actual_amount, payment_status, order_status, sales_channel, remark, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                        (self.order_code_edit.text(), customer_id, 1, order_date, self.total_amount, self.discount, self.actual_amount, "未付款", "已发货", sales_channel, self.remark_edit.text(), datetime.now().strftime("%Y-%m-%d %H:%M:%S"), datetime.now().strftime("%Y-%m-%d %H:%M:%S"))
                    )
                    order_id = self.db_manager.cursor.lastrowid
                    
                    # 插入订单明细
                    for item in self.order_items:
                        self.db_manager.cursor.execute(
                            "INSERT INTO sales_order_details (order_id, product_id, quantity, unit_price, subtotal) VALUES (?, ?, ?, ?, ?)",
                            (order_id, item["product_id"], item["quantity"], item["price"], item["amount"])
                        )
                        
                        # 更新商品库存
                        self.db_manager.cursor.execute(
                            "UPDATE products SET stock_quantity = stock_quantity - ?, updated_at = ? WHERE id = ?",
                            (item["quantity"], datetime.now().strftime("%Y-%m-%d %H:%M:%S"), item["product_id"])
                        )
                        
                        # 记录库存变动日志
                        self.db_manager.cursor.execute(
                            "INSERT INTO inventory_logs (product_id, change_type, change_quantity, before_quantity, after_quantity, operator_id, operation_time, remark) VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                            (item["product_id"], "销售", -item["quantity"], item["quantity"] + item["quantity"], item["quantity"], 1, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), f"销售订单 {self.order_code_edit.text()}")
                        )
                    
                    # 提交事务
                    self.db_manager.conn.commit()
                    QMessageBox.information(self, "成功", "订单保存成功")
                    super().accept()
                except Exception as e:
                    # 回滚事务
                    self.db_manager.conn.rollback()
                    QMessageBox.critical(self, "错误", f"订单保存失败: {e}")
                finally:
                    self.db_manager.disconnect()
        
        dialog = SalesOrderDialog(self.db_manager)
        if dialog.exec_() == QDialog.Accepted:
            self.load_sales_orders()
    
    def view_sales_order(self):
        """查看销售订单"""
        selected_row = self.sales_orders_table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "警告", "请选择要查看的订单")
            return
        
        order_code = self.sales_orders_table.item(selected_row, 0).text()
        
        # 获取订单基本信息
        order_query = """
            SELECT so.id, so.order_code, c.name, so.order_date, so.total_amount, so.discount, 
                   so.actual_amount, so.payment_status, so.order_status, so.remark
            FROM sales_orders so
            LEFT JOIN customers c ON so.customer_id = c.id
            WHERE so.order_code = ?
        """
        order_info = self.db_manager.execute_query(order_query, (order_code,))
        if not order_info:
            QMessageBox.warning(self, "警告", "订单不存在")
            return
        
        order_info = order_info[0]
        
        # 获取订单明细
        order_details_query = """
            SELECT p.product_code, p.name, p.spec, p.unit, sod.quantity, sod.unit_price, sod.subtotal
            FROM sales_order_details sod
            JOIN products p ON sod.product_id = p.id
            WHERE sod.order_id = ?
        """
        order_details = self.db_manager.execute_query(order_details_query, (order_info[0],))
        
        # 创建订单详情对话框
        from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QGroupBox, 
                                    QFormLayout, QLabel, QTableWidget, QTableWidgetItem,
                                    QPushButton)
        from PyQt5.QtCore import Qt
        
        dialog = QDialog(self)
        dialog.setWindowTitle(f"订单详情 - {order_code}")
        dialog.setMinimumSize(800, 600)
        
        main_layout = QVBoxLayout(dialog)
        
        # 订单基本信息
        order_info_group = QGroupBox("订单基本信息")
        order_info_layout = QFormLayout(order_info_group)
        
        order_info_layout.addRow("订单编号:", QLabel(order_info[1]))
        order_info_layout.addRow("客户名称:", QLabel(order_info[2]))
        order_info_layout.addRow("订单日期:", QLabel(str(order_info[3])))
        order_info_layout.addRow("总金额:", QLabel(f"{order_info[4]:.2f}"))
        order_info_layout.addRow("折扣:", QLabel(f"{order_info[5]:.2f}"))
        order_info_layout.addRow("实际金额:", QLabel(f"{order_info[6]:.2f}"))
        order_info_layout.addRow("支付状态:", QLabel(order_info[7]))
        order_info_layout.addRow("订单状态:", QLabel(order_info[8]))
        order_info_layout.addRow("备注:", QLabel(order_info[9] if order_info[9] else "无"))
        
        main_layout.addWidget(order_info_group)
        
        # 订单明细
        order_detail_group = QGroupBox("订单明细")
        order_detail_layout = QVBoxLayout(order_detail_group)
        
        # 订单明细表格
        detail_table = QTableWidget()
        detail_table.setColumnCount(7)
        detail_table.setHorizontalHeaderLabels([
            "商品编码", "商品名称", "规格", "单位", "数量", "单价", "金额"
        ])
        
        # 填充订单明细
        detail_table.setRowCount(0)
        for row_idx, row_data in enumerate(order_details):
            detail_table.insertRow(row_idx)
            for col_idx, value in enumerate(row_data):
                if col_idx in (4, 5, 6):
                    # 数值类型，保留两位小数
                    item = QTableWidgetItem(f"{value:.2f}")
                    item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                else:
                    # 字符串类型
                    item = QTableWidgetItem(str(value))
                    item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
                detail_table.setItem(row_idx, col_idx, item)
            detail_table.setRowHeight(row_idx, 30)
        
        # 调整列宽
        detail_table.resizeColumnsToContents()
        order_detail_layout.addWidget(detail_table)
        
        main_layout.addWidget(order_detail_group, 1)
        
        # 按钮
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        close_btn = QPushButton("关闭")
        close_btn.clicked.connect(dialog.reject)
        btn_layout.addWidget(close_btn)
        
        main_layout.addLayout(btn_layout)
        
        dialog.exec_()
    
    def edit_sales_order(self):
        """修改销售订单"""
        selected_row = self.sales_orders_table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "警告", "请选择要修改的订单")
            return
        
        order_code = self.sales_orders_table.item(selected_row, 0).text()
        order_status = self.sales_orders_table.item(selected_row, 7).text()
        
        # 获取订单基本信息
        order_query = """
            SELECT so.id, so.order_code, so.customer_id, so.order_date, so.total_amount, so.discount, 
                   so.actual_amount, so.payment_status, so.order_status, so.sales_channel, so.remark
            FROM sales_orders so
            WHERE so.order_code = ?
        """
        order_info = self.db_manager.execute_query(order_query, (order_code,))
        if not order_info:
            QMessageBox.warning(self, "警告", "订单不存在")
            return
        
        order_info = order_info[0]
        
        # 获取订单明细
        order_details_query = """
            SELECT p.id, p.product_code, p.name, p.spec, p.unit, p.selling_price, p.stock_quantity,
                   sod.quantity, sod.unit_price, sod.subtotal
            FROM sales_order_details sod
            JOIN products p ON sod.product_id = p.id
            WHERE sod.order_id = ?
        """
        order_details = self.db_manager.execute_query(order_details_query, (order_info[0],))
        
        # 创建修改订单对话框
        from PyQt5.QtCore import QDate
        from datetime import datetime
        
        class EditSalesOrderDialog(QDialog):
            """修改销售订单对话框"""
            
            def __init__(self, db_manager, order_info, order_details):
                super().__init__()
                self.db_manager = db_manager
                self.order_id = order_info[0]
                self.order_code = order_info[1]
                self.customer_id = order_info[2]
                self.order_date = order_info[3]
                self.total_amount = order_info[4]
                self.discount = order_info[5]
                self.actual_amount = order_info[6]
                self.payment_status = order_info[7]
                self.order_status = order_info[8]
                self.sales_channel = order_info[9]
                self.remark = order_info[10]
                self.order_items = []
                
                # 初始化订单项
                for detail in order_details:
                    self.order_items.append({
                        "product_id": detail[0],
                        "product_code": detail[1],
                        "name": detail[2],
                        "spec": detail[3],
                        "unit": detail[4],
                        "price": detail[5],
                        "stock_quantity": detail[6],
                        "quantity": detail[7],
                        "amount": detail[9]
                    })
                
                self.init_ui()
            
            def init_ui(self):
                """初始化UI"""
                self.setWindowTitle(f"修改销售订单 - {self.order_code}")
                self.setMinimumSize(800, 600)
                
                main_layout = QVBoxLayout(self)
                
                # 订单基本信息
                order_info_group = QGroupBox("订单基本信息")
                order_info_layout = QFormLayout(order_info_group)
                
                # 订单编号（只读）
                self.order_code_edit = QLineEdit()
                self.order_code_edit.setText(self.order_code)
                self.order_code_edit.setReadOnly(True)
                order_info_layout.addRow(QLabel("订单编号:"), self.order_code_edit)
                
                # 客户选择
                self.customer_combo = self.create_customer_combo()
                # 设置当前客户
                for i in range(self.customer_combo.count()):
                    if self.customer_combo.itemData(i) == self.customer_id:
                        self.customer_combo.setCurrentIndex(i)
                        break
                order_info_layout.addRow(QLabel("客户:"), self.customer_combo)
                
                # 订单日期
                self.order_date_edit = QDateEdit()
                self.order_date_edit.setDate(QDate.fromString(self.order_date, "yyyy-MM-dd"))
                self.order_date_edit.setCalendarPopup(True)
                order_info_layout.addRow(QLabel("订单日期:"), self.order_date_edit)
                
                # 操作员
                self.operator_edit = QLineEdit()
                self.operator_edit.setText("admin")
                self.operator_edit.setReadOnly(True)
                order_info_layout.addRow(QLabel("操作员:"), self.operator_edit)
                
                # 支付状态
                self.payment_status_combo = QComboBox()
                payment_statuses = ["未付款", "已付款", "部分付款", "已退款"]
                for status in payment_statuses:
                    self.payment_status_combo.addItem(status)
                # 设置当前支付状态
                self.payment_status_combo.setCurrentText(self.payment_status)
                order_info_layout.addRow(QLabel("支付状态:"), self.payment_status_combo)
                
                # 订单状态
                self.order_status_combo = QComboBox()
                order_statuses = ["待处理", "已发货", "已完成", "已取消"]
                for status in order_statuses:
                    self.order_status_combo.addItem(status)
                # 设置当前订单状态
                self.order_status_combo.setCurrentText(self.order_status)
                order_info_layout.addRow(QLabel("订单状态:"), self.order_status_combo)
                
                # 销售渠道
                self.sales_channel_combo = QComboBox()
                sales_channels = ["线下门店", "线上销售", "电话销售", "微信销售", "抖音", "快手", "拼多多", "淘宝", "京东", "天猫", "其他"]
                for channel in sales_channels:
                    self.sales_channel_combo.addItem(channel)
                # 设置当前销售渠道
                self.sales_channel_combo.setCurrentText(self.sales_channel)
                order_info_layout.addRow(QLabel("销售渠道:"), self.sales_channel_combo)
                
                main_layout.addWidget(order_info_group)
                
                # 商品选择和订单明细
                order_detail_group = QGroupBox("订单明细")
                order_detail_layout = QVBoxLayout(order_detail_group)
                
                # 商品选择区域
                product_select_layout = QHBoxLayout()
                
                # 商品选择
                product_select_layout.addWidget(QLabel("商品:"))
                self.product_combo = self.create_product_combo()
                product_select_layout.addWidget(self.product_combo)
                
                # 数量
                product_select_layout.addWidget(QLabel("数量:"))
                self.quantity_spin = QSpinBox()
                self.quantity_spin.setRange(1, 9999)
                self.quantity_spin.setValue(1)
                product_select_layout.addWidget(self.quantity_spin)
                
                # 单价（只读）
                product_select_layout.addWidget(QLabel("单价:"))
                self.price_edit = QDoubleSpinBox()
                self.price_edit.setReadOnly(True)
                self.price_edit.setDecimals(2)
                self.price_edit.setRange(0.01, 999999.99)
                product_select_layout.addWidget(self.price_edit)
                
                # 添加按钮
                add_btn = QPushButton("添加到订单")
                add_btn.clicked.connect(self.add_order_item)
                product_select_layout.addWidget(add_btn)
                
                product_select_layout.addStretch()
                order_detail_layout.addLayout(product_select_layout)
                
                # 订单明细表格
                self.order_detail_table = QTableWidget()
                self.order_detail_table.setColumnCount(7)
                self.order_detail_table.setHorizontalHeaderLabels([
                    "商品编码", "商品名称", "规格", "单位", "数量", "单价", "金额"
                ])
                self.order_detail_table.setSelectionBehavior(QTableWidget.SelectRows)
                self.order_detail_table.setEditTriggers(QTableWidget.NoEditTriggers)
                order_detail_layout.addWidget(self.order_detail_table)
                
                # 删除行按钮
                delete_row_btn = QPushButton("删除选中行")
                delete_row_btn.clicked.connect(self.delete_order_item)
                order_detail_layout.addWidget(delete_row_btn)
                
                main_layout.addWidget(order_detail_group)
                
                # 订单金额信息
                amount_info_layout = QHBoxLayout()
                amount_info_layout.addStretch()
                
                # 合计金额
                amount_info_layout.addWidget(QLabel("合计金额:"))
                self.total_amount_edit = QDoubleSpinBox()
                self.total_amount_edit.setReadOnly(True)
                self.total_amount_edit.setDecimals(2)
                self.total_amount_edit.setRange(0.00, 9999999.99)
                self.total_amount_edit.setValue(self.total_amount)
                amount_info_layout.addWidget(self.total_amount_edit)
                
                # 折扣
                amount_info_layout.addWidget(QLabel("折扣:"))
                self.discount_spin = QDoubleSpinBox()
                self.discount_spin.setDecimals(2)
                self.discount_spin.setRange(0.00, 9999999.99)
                self.discount_spin.setValue(self.discount)
                self.discount_spin.valueChanged.connect(self.calculate_actual_amount)
                amount_info_layout.addWidget(self.discount_spin)
                
                # 实际金额
                amount_info_layout.addWidget(QLabel("实际金额:"))
                self.actual_amount_edit = QDoubleSpinBox()
                self.actual_amount_edit.setReadOnly(True)
                self.actual_amount_edit.setDecimals(2)
                self.actual_amount_edit.setRange(0.00, 9999999.99)
                self.actual_amount_edit.setValue(self.actual_amount)
                amount_info_layout.addWidget(self.actual_amount_edit)
                
                main_layout.addLayout(amount_info_layout)
                
                # 订单备注
                remark_group = QGroupBox("订单备注")
                remark_layout = QVBoxLayout(remark_group)
                
                self.remark_edit = QLineEdit()
                self.remark_edit.setText(self.remark)
                remark_layout.addWidget(self.remark_edit)
                
                main_layout.addWidget(remark_group)
                
                # 按钮
                btn_layout = QHBoxLayout()
                btn_layout.addStretch()
                
                cancel_btn = QPushButton("取消")
                cancel_btn.clicked.connect(self.reject)
                btn_layout.addWidget(cancel_btn)
                
                ok_btn = QPushButton("保存修改")
                ok_btn.clicked.connect(self.accept)
                btn_layout.addWidget(ok_btn)
                
                main_layout.addLayout(btn_layout)
                
                # 连接商品选择信号
                self.product_combo.currentIndexChanged.connect(self.update_product_price)
                self.update_product_price()
                
                # 填充订单明细表格
                self.fill_order_detail_table()
            
            def create_customer_combo(self):
                """创建客户选择下拉框"""
                combo = QComboBox()
                customers = self.db_manager.execute_query(
                    "SELECT id, customer_code, name FROM customers WHERE status = 1 ORDER BY name"
                )
                for customer in customers:
                    combo.addItem(f"{customer[1]} - {customer[2]}", customer[0])
                return combo
            
            def create_product_combo(self):
                """创建商品选择下拉框"""
                combo = QComboBox()
                # 从数据库中获取最新的商品信息，确保与数据库同步
                self.products = self.db_manager.execute_query(
                    "SELECT id, product_code, name, spec, unit, selling_price, stock_quantity FROM products WHERE status = 1 ORDER BY name"
                )
                for product in self.products:
                    # 显示更完整的商品信息，包括商品编码、名称、规格和单位
                    combo.addItem(f"{product[1]} - {product[2]} - {product[3]} - {product[4]}", product)
                return combo
            
            def update_product_price(self):
                """更新商品单价"""
                product = self.product_combo.currentData()
                if product:
                    self.price_edit.setValue(product[5])
            
            def fill_order_detail_table(self):
                """填充订单明细表格"""
                self.order_detail_table.setRowCount(0)
                for row_idx, item in enumerate(self.order_items):
                    self.order_detail_table.insertRow(row_idx)
                    self.order_detail_table.setItem(row_idx, 0, QTableWidgetItem(item["product_code"]))
                    self.order_detail_table.setItem(row_idx, 1, QTableWidgetItem(item["name"]))
                    self.order_detail_table.setItem(row_idx, 2, QTableWidgetItem(item["spec"]))
                    self.order_detail_table.setItem(row_idx, 3, QTableWidgetItem(item["unit"]))
                    self.order_detail_table.setItem(row_idx, 4, QTableWidgetItem(str(item["quantity"])))
                    self.order_detail_table.setItem(row_idx, 5, QTableWidgetItem(f"{item['price']:.2f}"))
                    self.order_detail_table.setItem(row_idx, 6, QTableWidgetItem(f"{item['amount']:.2f}"))
                    self.order_detail_table.setRowHeight(row_idx, 30)
            
            def add_order_item(self):
                """添加订单商品"""
                product = self.product_combo.currentData()
                if not product:
                    QMessageBox.warning(self, "警告", "请选择商品")
                    return
                
                quantity = self.quantity_spin.value()
                if quantity <= 0:
                    QMessageBox.warning(self, "警告", "数量必须大于0")
                    return
                
                # 检查库存
                if quantity > product[6]:
                    QMessageBox.warning(self, "警告", f"库存不足，当前库存为 {product[6]}")
                    return
                
                # 计算金额
                price = product[5]
                amount = quantity * price
                
                # 检查是否已存在该商品
                for i in range(self.order_detail_table.rowCount()):
                    if self.order_detail_table.item(i, 0).text() == product[1]:
                        # 更新数量和金额
                        current_quantity = int(self.order_detail_table.item(i, 4).text())
                        new_quantity = current_quantity + quantity
                        
                        # 检查库存
                        if new_quantity > product[6]:
                            QMessageBox.warning(self, "警告", f"库存不足，当前库存为 {product[6]}")
                            return
                        
                        self.order_detail_table.setItem(i, 4, QTableWidgetItem(str(new_quantity)))
                        new_amount = new_quantity * price
                        self.order_detail_table.setItem(i, 6, QTableWidgetItem(f"{new_amount:.2f}"))
                        
                        # 更新订单项
                        for item in self.order_items:
                            if item["product_id"] == product[0]:
                                item["quantity"] = new_quantity
                                item["amount"] = new_amount
                                break
                        break
                else:
                    # 添加新行
                    row = self.order_detail_table.rowCount()
                    self.order_detail_table.insertRow(row)
                    
                    self.order_detail_table.setItem(row, 0, QTableWidgetItem(product[1]))
                    self.order_detail_table.setItem(row, 1, QTableWidgetItem(product[2]))
                    self.order_detail_table.setItem(row, 2, QTableWidgetItem(product[3]))
                    self.order_detail_table.setItem(row, 3, QTableWidgetItem(product[4]))
                    self.order_detail_table.setItem(row, 4, QTableWidgetItem(str(quantity)))
                    self.order_detail_table.setItem(row, 5, QTableWidgetItem(f"{price:.2f}"))
                    self.order_detail_table.setItem(row, 6, QTableWidgetItem(f"{amount:.2f}"))
                    
                    # 添加到订单项列表
                    self.order_items.append({
                        "product_id": product[0],
                        "product_code": product[1],
                        "name": product[2],
                        "spec": product[3],
                        "unit": product[4],
                        "price": price,
                        "stock_quantity": product[6],
                        "quantity": quantity,
                        "amount": amount
                    })
                
                # 更新合计金额
                self.calculate_total_amount()
            
            def delete_order_item(self):
                """删除选中的订单商品"""
                selected_row = self.order_detail_table.currentRow()
                if selected_row < 0:
                    QMessageBox.warning(self, "警告", "请选择要删除的行")
                    return
                
                # 从订单项列表中删除
                product_code = self.order_detail_table.item(selected_row, 0).text()
                for i, item in enumerate(self.order_items):
                    if item["product_code"] == product_code:
                        del self.order_items[i]
                        break
                
                # 从表格中删除
                self.order_detail_table.removeRow(selected_row)
                
                # 更新合计金额
                self.calculate_total_amount()
            
            def calculate_total_amount(self):
                """计算合计金额"""
                self.total_amount = sum(item["amount"] for item in self.order_items)
                self.total_amount_edit.setValue(self.total_amount)
                self.calculate_actual_amount()
            
            def calculate_actual_amount(self):
                """计算实际金额"""
                self.discount = self.discount_spin.value()
                self.actual_amount = self.total_amount - self.discount
                self.actual_amount_edit.setValue(self.actual_amount)
            
            def accept(self):
                """保存修改"""
                if not self.order_items:
                    QMessageBox.warning(self, "警告", "订单中没有商品")
                    return
                
                # 获取订单基本信息
                customer_id = self.customer_combo.currentData()
                order_date = self.order_date_edit.date().toString("yyyy-MM-dd")
                payment_status = self.payment_status_combo.currentText()
                order_status = self.order_status_combo.currentText()
                sales_channel = self.sales_channel_combo.currentText()
                remark = self.remark_edit.text().strip()
                
                # 开始事务
                self.db_manager.connect()
                try:
                    # 更新订单基本信息
                    self.db_manager.cursor.execute(
                        "UPDATE sales_orders SET customer_id = ?, order_date = ?, total_amount = ?, discount = ?, actual_amount = ?, payment_status = ?, order_status = ?, sales_channel = ?, remark = ?, updated_at = ? WHERE id = ?",
                        (customer_id, order_date, self.total_amount, self.discount, self.actual_amount, payment_status, order_status, sales_channel, remark, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), self.order_id)
                    )
                    
                    # 删除原订单明细
                    self.db_manager.cursor.execute(
                        "DELETE FROM sales_order_details WHERE order_id = ?",
                        (self.order_id,)
                    )
                    
                    # 重新插入订单明细
                    for item in self.order_items:
                        self.db_manager.cursor.execute(
                            "INSERT INTO sales_order_details (order_id, product_id, quantity, unit_price, subtotal) VALUES (?, ?, ?, ?, ?)",
                            (self.order_id, item["product_id"], item["quantity"], item["price"], item["amount"])
                        )
                    
                    # 提交事务
                    self.db_manager.conn.commit()
                    QMessageBox.information(self, "成功", "订单修改成功")
                    super().accept()
                except Exception as e:
                    # 回滚事务
                    self.db_manager.conn.rollback()
                    QMessageBox.critical(self, "错误", f"订单修改失败: {e}")
                finally:
                    self.db_manager.disconnect()
        
        dialog = EditSalesOrderDialog(self.db_manager, order_info, order_details)
        if dialog.exec_() == QDialog.Accepted:
            self.load_sales_orders()
    
    def cancel_sales_order(self):
        """取消销售订单"""
        selected_row = self.sales_orders_table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "警告", "请选择要取消的订单")
            return
        
        order_code = self.sales_orders_table.item(selected_row, 0).text()
        order_status = self.sales_orders_table.item(selected_row, 7).text()
        
        # 只有待处理和已发货状态的订单才能取消
        if order_status not in ["待处理", "已发货"]:
            QMessageBox.warning(self, "警告", f"只有待处理和已发货状态的订单才能取消，当前订单状态为：{order_status}")
            return
        
        reply = QMessageBox.question(
            self, "确认取消", f"确定要取消订单 '{order_code}' 吗？",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            from datetime import datetime
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # 更新订单状态为已取消
            self.db_manager.execute_update(
                "UPDATE sales_orders SET order_status = ?, updated_at = ? WHERE order_code = ?",
                ("已取消", now, order_code)
            )
            
            QMessageBox.information(self, "成功", "订单取消成功")
            self.load_sales_orders()
    
    def ship_sales_order(self):
        """发货处理"""
        selected_row = self.sales_orders_table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "警告", "请选择要发货的订单")
            return
        
        order_code = self.sales_orders_table.item(selected_row, 0).text()
        order_status = self.sales_orders_table.item(selected_row, 7).text()
        
        # 只有待处理状态的订单才能发货
        if order_status != "待处理":
            QMessageBox.warning(self, "警告", f"只有待处理状态的订单才能发货，当前订单状态为：{order_status}")
            return
        
        reply = QMessageBox.question(
            self, "确认发货", f"确定要将订单 '{order_code}' 标记为已发货吗？",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            from datetime import datetime
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # 更新订单状态为已发货
            self.db_manager.execute_update(
                "UPDATE sales_orders SET order_status = ?, updated_at = ? WHERE order_code = ?",
                ("已发货", now, order_code)
            )
            
            QMessageBox.information(self, "成功", "订单发货成功")
            self.load_sales_orders()
    
    def complete_sales_order(self):
        """完成订单处理"""
        selected_row = self.sales_orders_table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "警告", "请选择要完成的订单")
            return
        
        order_code = self.sales_orders_table.item(selected_row, 0).text()
        order_status = self.sales_orders_table.item(selected_row, 7).text()
        
        # 只有已发货状态的订单才能完成
        if order_status != "已发货":
            QMessageBox.warning(self, "警告", f"只有已发货状态的订单才能完成，当前订单状态为：{order_status}")
            return
        
        reply = QMessageBox.question(
            self, "确认完成", f"确定要将订单 '{order_code}' 标记为已完成吗？",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            from datetime import datetime
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            # 更新订单状态为已完成
            self.db_manager.execute_update(
                "UPDATE sales_orders SET order_status = ?, updated_at = ? WHERE order_code = ?",
                ("已完成", now, order_code)
            )
            
            QMessageBox.information(self, "成功", "订单完成成功")
            self.load_sales_orders()
    
    def delete_sales_order(self):
        """删除销售订单"""
        selected_row = self.sales_orders_table.currentRow()
        if selected_row < 0:
            QMessageBox.warning(self, "警告", "请选择要删除的订单")
            return
        
        order_code = self.sales_orders_table.item(selected_row, 0).text()
        order_status = self.sales_orders_table.item(selected_row, 7).text()
        
        # 只有待处理状态的订单才能删除
        if order_status != "待处理":
            QMessageBox.warning(self, "警告", f"只有待处理状态的订单才能删除，当前订单状态为：{order_status}")
            return
        
        reply = QMessageBox.question(
            self, "确认删除", f"确定要删除订单 '{order_code}' 吗？",
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            # 删除订单详情
            self.db_manager.execute_update(
                "DELETE FROM sales_order_details WHERE order_id IN (SELECT id FROM sales_orders WHERE order_code = ?)",
                (order_code,)
            )
            # 删除订单
            self.db_manager.execute_update(
                "DELETE FROM sales_orders WHERE order_code = ?",
                (order_code,)
            )
            QMessageBox.information(self, "成功", "订单删除成功")
            self.load_sales_orders()
    
    def export_sales_orders_to_excel(self):
        """导出销售订单到Excel"""
        # 获取所有销售订单数据
        query = """
            SELECT so.order_code, c.name, so.order_date, so.total_amount, so.discount, 
                   so.actual_amount, so.payment_status, so.order_status
            FROM sales_orders so
            LEFT JOIN customers c ON so.customer_id = c.id
            ORDER BY so.id DESC
        """
        orders = self.db_manager.execute_query(query)
        
        if not orders:
            QMessageBox.warning(self, "警告", "没有销售订单数据可以导出")
            return
        
        # 选择保存文件路径
        file_path, _ = QFileDialog.getSaveFileName(
            self, "导出销售订单", "", "Excel文件 (*.xlsx);;所有文件 (*.*)"
        )
        
        if not file_path:
            return
        
        try:
            # 创建Excel工作簿
            wb = Workbook()
            ws = wb.active
            ws.title = "销售订单"
            
            # 写入表头
            headers = ["订单编号", "客户名称", "订单日期", "总金额", "折扣", "实际金额", "支付状态", "订单状态"]
            ws.append(headers)
            
            # 写入数据
            for order in orders:
                ws.append(order)
            
            # 保存文件
            wb.save(file_path)
            QMessageBox.information(self, "成功", f"销售订单已成功导出到 {file_path}")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"导出销售订单失败: {e}")
    
    def import_sales_orders_from_excel(self):
        """从Excel导入销售订单"""
        # 选择Excel文件
        file_path, _ = QFileDialog.getOpenFileName(
            self, "导入销售订单", "", "Excel文件 (*.xlsx);;所有文件 (*.*)"
        )
        
        if not file_path:
            return
        
        try:
            # 加载Excel文件
            wb = load_workbook(file_path)
            ws = wb.active
            
            # 读取数据
            orders = []
            for row in ws.iter_rows(min_row=2, values_only=True):
                if all(cell is None for cell in row):
                    continue
                orders.append(row)
            
            if not orders:
                QMessageBox.warning(self, "警告", "Excel文件中没有有效的销售订单数据")
                return
            
            # 开始导入数据
            self.db_manager.connect()
            try:
                # 开始事务
                self.db_manager.cursor.execute("BEGIN TRANSACTION")
                
                imported_count = 0
                for order in orders:
                    if len(order) < 8:
                        continue
                    
                    order_code, customer_name, order_date, total_amount, discount, actual_amount, payment_status, order_status = order
                    
                    # 检查订单编号是否已存在
                    self.db_manager.cursor.execute(
                        "SELECT id FROM sales_orders WHERE order_code = ?",
                        (order_code,)
                    )
                    if self.db_manager.cursor.fetchone():
                        continue  # 订单已存在，跳过
                    
                    # 检查客户是否存在
                    self.db_manager.cursor.execute(
                        "SELECT id FROM customers WHERE name = ? AND status = 1",
                        (customer_name,)
                    )
                    customer = self.db_manager.cursor.fetchone()
                    if not customer:
                        # 客户不存在，创建新客户
                        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                        # 生成客户编码
                        self.db_manager.cursor.execute(
                            "SELECT MAX(CAST(SUBSTR(customer_code, 3) AS INTEGER)) FROM customers"
                        )
                        max_code = self.db_manager.cursor.fetchone()[0]
                        new_code = f"KH{str((max_code or 0) + 1).zfill(4)}"
                        
                        # 插入新客户
                        self.db_manager.cursor.execute(
                            "INSERT INTO customers (customer_code, name, contact_person, phone, email, address, level, credit_limit, status, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                            (new_code, customer_name, "", "", "", "", "普通", 0, 1, now, now)
                        )
                        customer_id = self.db_manager.cursor.lastrowid
                    else:
                        customer_id = customer[0]
                    
                    # 插入销售订单
                    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                    self.db_manager.cursor.execute(
                        "INSERT INTO sales_orders (order_code, customer_id, user_id, order_date, total_amount, discount, actual_amount, payment_status, order_status, remark, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)",
                        (order_code, customer_id, 1, order_date, total_amount, discount, actual_amount, payment_status, order_status, "", now, now)
                    )
                    imported_count += 1
                
                # 提交事务
                self.db_manager.cursor.execute("COMMIT")
                QMessageBox.information(self, "成功", f"成功导入 {imported_count} 条销售订单")
                self.load_sales_orders()
            except Exception as e:
                # 回滚事务
                self.db_manager.cursor.execute("ROLLBACK")
                QMessageBox.critical(self, "错误", f"导入销售订单失败: {e}")
            finally:
                self.db_manager.disconnect()
        except Exception as e:
            QMessageBox.critical(self, "错误", f"读取Excel文件失败: {e}")
    
    def add_sales_return(self):
        """新增销售退货"""
        QMessageBox.information(self, "提示", "新增退货功能开发中...")
    
    def view_sales_return(self):
        """查看销售退货"""
        QMessageBox.information(self, "提示", "查看退货功能开发中...")
    
    def delete_sales_return(self):
        """删除销售退货"""
        QMessageBox.information(self, "提示", "删除退货功能开发中...")
    
    def refresh_data(self):
        """刷新数据"""
        self.load_sales_orders()
