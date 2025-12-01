#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
统计报表模块
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QPushButton, QTableWidget,
    QTableWidgetItem, QLineEdit, QComboBox, QTextEdit, QDialog, QFormLayout,
    QSpinBox, QDoubleSpinBox, QMessageBox, QGroupBox, QDateEdit, QTabWidget
)
from PyQt5.QtCore import Qt, QDate
from PyQt5.QtGui import QFont, QColor
from database.db_manager import DBManager

class ReportManagement(QWidget):
    """统计报表类"""
    
    def __init__(self):
        super().__init__()
        self.db_manager = DBManager()
        self.init_ui()
    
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
        
        # 销售统计选项卡
        self.sales_report_tab = QWidget()
        self.init_sales_report_tab()
        self.tab_widget.addTab(self.sales_report_tab, "销售统计")
        
        # 库存统计选项卡
        self.inventory_report_tab = QWidget()
        self.init_inventory_report_tab()
        self.tab_widget.addTab(self.inventory_report_tab, "库存统计")
        
        # 客户统计选项卡
        self.customer_report_tab = QWidget()
        self.init_customer_report_tab()
        self.tab_widget.addTab(self.customer_report_tab, "客户统计")
    
    def init_sales_report_tab(self):
        """初始化销售统计选项卡"""
        layout = QVBoxLayout(self.sales_report_tab)
        
        # 查询条件区域
        query_group = QGroupBox("查询条件")
        query_layout = QHBoxLayout(query_group)
        query_layout.setSpacing(15)
        
        # 开始日期
        start_date_label = QLabel("开始日期:")
        query_layout.addWidget(start_date_label)
        
        self.start_date_edit = QDateEdit()
        self.start_date_edit.setDate(QDate.currentDate().addMonths(-1))
        self.start_date_edit.setCalendarPopup(True)
        query_layout.addWidget(self.start_date_edit)
        
        # 结束日期
        end_date_label = QLabel("结束日期:")
        query_layout.addWidget(end_date_label)
        
        self.end_date_edit = QDateEdit()
        self.end_date_edit.setDate(QDate.currentDate())
        self.end_date_edit.setCalendarPopup(True)
        query_layout.addWidget(self.end_date_edit)
        
        # 统计方式
        self.stat_type_combo = QComboBox()
        self.stat_type_combo.setFixedWidth(150)
        self.stat_type_combo.addItem("按商品统计", "product")
        self.stat_type_combo.addItem("按客户统计", "customer")
        self.stat_type_combo.addItem("按日期统计", "date")
        query_layout.addWidget(self.stat_type_combo)
        
        query_layout.addStretch()
        
        # 生成报表按钮
        generate_btn = QPushButton("生成报表")
        generate_btn.clicked.connect(self.generate_sales_report)
        query_layout.addWidget(generate_btn)
        
        # 导出数据按钮
        export_btn = QPushButton("导出数据")
        export_btn.clicked.connect(self.export_sales_report)
        query_layout.addWidget(export_btn)
        
        layout.addWidget(query_group)
        
        # 报表结果区域
        result_group = QGroupBox("销售统计报表")
        result_layout = QVBoxLayout(result_group)
        
        self.sales_report_table = QTableWidget()
        self.sales_report_table.setColumnCount(6)
        self.sales_report_table.setHorizontalHeaderLabels([
            "序号", "名称", "销售数量", "销售金额", "平均单价", "毛利率"
        ])
        self.sales_report_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.sales_report_table.setEditTriggers(QTableWidget.NoEditTriggers)
        result_layout.addWidget(self.sales_report_table)
        
        layout.addWidget(result_group, 1)
    
    def init_inventory_report_tab(self):
        """初始化库存统计选项卡"""
        layout = QVBoxLayout(self.inventory_report_tab)
        
        # 查询和操作区域
        query_group = QGroupBox("查询条件")
        query_layout = QHBoxLayout(query_group)
        query_layout.setSpacing(15)
        
        # 商品搜索
        self.inventory_search_edit = QLineEdit()
        self.inventory_search_edit.setPlaceholderText("请输入商品编码或名称")
        self.inventory_search_edit.setFixedWidth(200)
        query_layout.addWidget(self.inventory_search_edit)
        
        # 搜索按钮
        search_btn = QPushButton("搜索")
        search_btn.clicked.connect(self.search_inventory)
        query_layout.addWidget(search_btn)
        
        # 库存状态筛选
        self.inventory_status_combo = QComboBox()
        self.inventory_status_combo.setFixedWidth(150)
        self.inventory_status_combo.addItem("全部库存", "")
        self.inventory_status_combo.addItem("库存充足", "sufficient")
        self.inventory_status_combo.addItem("库存预警", "warning")
        self.inventory_status_combo.addItem("库存不足", "shortage")
        query_layout.addWidget(self.inventory_status_combo)
        
        query_layout.addStretch()
        
        # 刷新按钮
        refresh_btn = QPushButton("刷新数据")
        refresh_btn.clicked.connect(self.load_inventory_data)
        query_layout.addWidget(refresh_btn)
        
        # 导出按钮
        export_btn = QPushButton("导出数据")
        export_btn.clicked.connect(self.export_inventory_data)
        query_layout.addWidget(export_btn)
        
        layout.addWidget(query_group)
        
        # 库存统计表格
        self.inventory_table = QTableWidget()
        self.inventory_table.setColumnCount(8)
        self.inventory_table.setHorizontalHeaderLabels([
            "商品编码", "商品名称", "规格", "单位", "当前库存", "安全库存", "库存状态", "最后更新时间"
        ])
        self.inventory_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.inventory_table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.inventory_table)
        
        # 加载初始数据
        self.load_inventory_data()
    
    def load_inventory_data(self, search_text="", status=""):
        """加载库存数据"""
        query = """
            SELECT product_code, name, spec, unit, stock_quantity, min_stock, updated_at
            FROM products
            WHERE 1=1
        """
        params = []
        
        if search_text:
            query += " AND (product_code LIKE ? OR name LIKE ?)"
            params.extend([f"%{search_text}%", f"%{search_text}%"])
        
        # 根据库存状态筛选
        if status == "sufficient":
            # 库存充足：stock_quantity >= min_stock
            query += " AND stock_quantity >= min_stock"
        elif status == "warning":
            # 库存预警：0 < stock_quantity < min_stock
            query += " AND stock_quantity > 0 AND stock_quantity < min_stock"
        elif status == "shortage":
            # 库存不足：stock_quantity <= 0
            query += " AND stock_quantity <= 0"
        
        query += " ORDER BY name"
        
        results = self.db_manager.execute_query(query, params)
        
        # 填充数据
        self.inventory_table.setRowCount(0)
        for row_idx, row_data in enumerate(results):
            self.inventory_table.insertRow(row_idx)
            
            # 商品编码、名称、规格、单位
            for col_idx in range(4):
                item = QTableWidgetItem(str(row_data[col_idx]))
                item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
                self.inventory_table.setItem(row_idx, col_idx, item)
            
            # 当前库存
            stock_quantity = row_data[4]
            item = QTableWidgetItem(f"{stock_quantity:.0f}")
            item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.inventory_table.setItem(row_idx, 4, item)
            
            # 安全库存
            min_stock = row_data[5]
            item = QTableWidgetItem(f"{min_stock:.0f}")
            item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
            self.inventory_table.setItem(row_idx, 5, item)
            
            # 库存状态
            if stock_quantity <= 0:
                status_text = "库存不足"
                status_color = "#d32f2f"
            elif stock_quantity < min_stock:
                status_text = "库存预警"
                status_color = "#ff9800"
            else:
                status_text = "库存充足"
                status_color = "#4caf50"
            
            item = QTableWidgetItem(status_text)
            item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
            item.setForeground(QColor(status_color))
            self.inventory_table.setItem(row_idx, 6, item)
            
            # 最后更新时间
            item = QTableWidgetItem(str(row_data[6]))
            item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
            self.inventory_table.setItem(row_idx, 7, item)
            
            self.inventory_table.setRowHeight(row_idx, 30)
        
        # 调整列宽
        self.inventory_table.resizeColumnsToContents()
    
    def search_inventory(self):
        """搜索库存"""
        search_text = self.inventory_search_edit.text().strip()
        status = self.inventory_status_combo.currentData()
        self.load_inventory_data(search_text, status)
    
    def init_customer_report_tab(self):
        """初始化客户统计选项卡"""
        layout = QVBoxLayout(self.customer_report_tab)
        
        # 查询和操作区域
        query_group = QGroupBox("查询条件")
        query_layout = QHBoxLayout(query_group)
        query_layout.setSpacing(15)
        
        # 客户搜索
        self.customer_search_edit = QLineEdit()
        self.customer_search_edit.setPlaceholderText("请输入客户编码或名称")
        self.customer_search_edit.setFixedWidth(200)
        query_layout.addWidget(self.customer_search_edit)
        
        # 搜索按钮
        search_btn = QPushButton("搜索")
        search_btn.clicked.connect(self.search_customer)
        query_layout.addWidget(search_btn)
        
        # 客户类型筛选
        self.customer_type_combo = QComboBox()
        self.customer_type_combo.setFixedWidth(150)
        self.customer_type_combo.addItem("全部客户", "")
        self.customer_type_combo.addItem("企业客户", "企业")
        self.customer_type_combo.addItem("个人客户", "个人")
        query_layout.addWidget(self.customer_type_combo)
        
        query_layout.addStretch()
        
        # 刷新按钮
        refresh_btn = QPushButton("刷新数据")
        refresh_btn.clicked.connect(self.load_customer_data)
        query_layout.addWidget(refresh_btn)
        
        # 导出按钮
        export_btn = QPushButton("导出数据")
        export_btn.clicked.connect(self.export_customer_data)
        query_layout.addWidget(export_btn)
        
        layout.addWidget(query_group)
        
        # 客户统计表格
        self.customer_table = QTableWidget()
        self.customer_table.setColumnCount(9)
        self.customer_table.setHorizontalHeaderLabels([
            "客户编码", "客户名称", "客户类型", "联系人", "联系电话", "地址", "订单数量", "总消费金额", "最近消费日期"
        ])
        self.customer_table.setSelectionBehavior(QTableWidget.SelectRows)
        self.customer_table.setEditTriggers(QTableWidget.NoEditTriggers)
        layout.addWidget(self.customer_table)
        
        # 加载初始数据
        self.load_customer_data()
    
    def load_customer_data(self, search_text="", customer_level=""):
        """加载客户统计数据"""
        query = """
            SELECT c.customer_code, c.name, c.level, c.contact_person, c.phone, c.address,
                   COUNT(DISTINCT so.id) as order_count,
                   COALESCE(SUM(so.actual_amount), 0) as total_amount,
                   MAX(so.order_date) as last_order_date
            FROM customers c
            LEFT JOIN sales_orders so ON c.id = so.customer_id
            WHERE 1=1
        """
        params = []
        
        if search_text:
            query += " AND (c.customer_code LIKE ? OR c.name LIKE ?)"
            params.extend([f"%{search_text}%", f"%{search_text}%"])
        
        if customer_level:
            query += " AND c.level = ?"
            params.append(customer_level)
        
        query += " GROUP BY c.id, c.customer_code, c.name, c.level, c.contact_person, c.phone, c.address"
        query += " ORDER BY total_amount DESC"
        
        results = self.db_manager.execute_query(query, params)
        
        # 填充数据
        self.customer_table.setRowCount(0)
        for row_idx, row_data in enumerate(results):
            self.customer_table.insertRow(row_idx)
            
            for col_idx, value in enumerate(row_data):
                if col_idx in (6, 7):
                    # 数值类型，保留两位小数
                    item = QTableWidgetItem(f"{value:.2f}")
                    item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                elif col_idx == 8:
                    # 日期类型
                    if value:
                        item = QTableWidgetItem(str(value))
                    else:
                        item = QTableWidgetItem("无")
                    item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
                else:
                    # 字符串类型
                    item = QTableWidgetItem(str(value))
                    item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
                self.customer_table.setItem(row_idx, col_idx, item)
            
            self.customer_table.setRowHeight(row_idx, 30)
        
        # 调整列宽
        self.customer_table.resizeColumnsToContents()
    
    def search_customer(self):
        """搜索客户"""
        search_text = self.customer_search_edit.text().strip()
        customer_level = self.customer_type_combo.currentData()
        self.load_customer_data(search_text, customer_level)
    
    def generate_sales_report(self):
        """生成销售报表"""
        start_date = self.start_date_edit.date().toString("yyyy-MM-dd")
        end_date = self.end_date_edit.date().toString("yyyy-MM-dd")
        stat_type = self.stat_type_combo.currentData()
        
        if stat_type == "product":
            self.generate_product_sales_report(start_date, end_date)
        elif stat_type == "customer":
            self.generate_customer_sales_report(start_date, end_date)
        elif stat_type == "date":
            self.generate_date_sales_report(start_date, end_date)
    
    def generate_product_sales_report(self, start_date, end_date):
        """按商品生成销售报表"""
        query = """
            SELECT p.product_code, p.name, p.spec, p.unit, 
                   SUM(sod.quantity) as sales_quantity, 
                   SUM(sod.subtotal) as sales_amount,
                   AVG(sod.unit_price) as avg_price
            FROM sales_order_details sod
            JOIN sales_orders so ON sod.order_id = so.id
            JOIN products p ON sod.product_id = p.id
            WHERE so.order_date BETWEEN ? AND ?
            GROUP BY p.id, p.product_code, p.name, p.spec, p.unit
            ORDER BY sales_amount DESC
        """
        results = self.db_manager.execute_query(query, (start_date, end_date))
        
        # 设置表格列
        self.sales_report_table.setColumnCount(7)
        self.sales_report_table.setHorizontalHeaderLabels([
            "商品编码", "商品名称", "规格", "单位", "销售数量", "销售金额", "平均单价"
        ])
        
        # 填充数据
        self.sales_report_table.setRowCount(0)
        for row_idx, row_data in enumerate(results):
            self.sales_report_table.insertRow(row_idx)
            for col_idx, value in enumerate(row_data):
                if col_idx in (4, 5, 6):
                    # 数值类型，保留两位小数
                    item = QTableWidgetItem(f"{value:.2f}")
                    item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                else:
                    # 字符串类型
                    item = QTableWidgetItem(str(value))
                    item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
                self.sales_report_table.setItem(row_idx, col_idx, item)
            self.sales_report_table.setRowHeight(row_idx, 30)
        
        # 调整列宽
        self.sales_report_table.resizeColumnsToContents()
    
    def generate_customer_sales_report(self, start_date, end_date):
        """按客户生成销售报表"""
        query = """
            SELECT c.customer_code, c.name, c.contact_person, c.phone,
                   COUNT(DISTINCT so.id) as order_count,
                   SUM(so.actual_amount) as total_amount
            FROM sales_orders so
            JOIN customers c ON so.customer_id = c.id
            WHERE so.order_date BETWEEN ? AND ?
            GROUP BY c.id, c.customer_code, c.name, c.contact_person, c.phone
            ORDER BY total_amount DESC
        """
        results = self.db_manager.execute_query(query, (start_date, end_date))
        
        # 设置表格列
        self.sales_report_table.setColumnCount(6)
        self.sales_report_table.setHorizontalHeaderLabels([
            "客户编码", "客户名称", "联系人", "联系电话", "订单数量", "销售金额"
        ])
        
        # 填充数据
        self.sales_report_table.setRowCount(0)
        for row_idx, row_data in enumerate(results):
            self.sales_report_table.insertRow(row_idx)
            for col_idx, value in enumerate(row_data):
                if col_idx in (4, 5):
                    # 数值类型，保留两位小数
                    item = QTableWidgetItem(f"{value:.2f}")
                    item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                else:
                    # 字符串类型
                    item = QTableWidgetItem(str(value))
                    item.setTextAlignment(Qt.AlignLeft | Qt.AlignVCenter)
                self.sales_report_table.setItem(row_idx, col_idx, item)
            self.sales_report_table.setRowHeight(row_idx, 30)
        
        # 调整列宽
        self.sales_report_table.resizeColumnsToContents()
    
    def generate_date_sales_report(self, start_date, end_date):
        """按日期生成销售报表"""
        query = """
            SELECT so.order_date,
                   COUNT(DISTINCT so.id) as order_count,
                   COUNT(DISTINCT sod.product_id) as product_count,
                   SUM(sod.quantity) as total_quantity,
                   SUM(so.total_amount) as total_amount,
                   SUM(so.discount) as total_discount,
                   SUM(so.actual_amount) as actual_amount
            FROM sales_orders so
            JOIN sales_order_details sod ON so.id = sod.order_id
            WHERE so.order_date BETWEEN ? AND ?
            GROUP BY so.order_date
            ORDER BY so.order_date
        """
        results = self.db_manager.execute_query(query, (start_date, end_date))
        
        # 设置表格列
        self.sales_report_table.setColumnCount(7)
        self.sales_report_table.setHorizontalHeaderLabels([
            "日期", "订单数量", "商品种类", "销售数量", "总金额", "总折扣", "实际金额"
        ])
        
        # 填充数据
        self.sales_report_table.setRowCount(0)
        for row_idx, row_data in enumerate(results):
            self.sales_report_table.insertRow(row_idx)
            for col_idx, value in enumerate(row_data):
                if col_idx == 0:
                    # 日期类型
                    item = QTableWidgetItem(str(value))
                    item.setTextAlignment(Qt.AlignCenter | Qt.AlignVCenter)
                else:
                    # 数值类型，保留两位小数
                    item = QTableWidgetItem(f"{value:.2f}")
                    item.setTextAlignment(Qt.AlignRight | Qt.AlignVCenter)
                self.sales_report_table.setItem(row_idx, col_idx, item)
            self.sales_report_table.setRowHeight(row_idx, 30)
        
        # 调整列宽
        self.sales_report_table.resizeColumnsToContents()
    
    def export_sales_report(self):
        """导出销售报表数据"""
        import csv
        from PyQt5.QtWidgets import QFileDialog
        
        # 获取当前表格中的数据
        table = self.sales_report_table
        row_count = table.rowCount()
        col_count = table.columnCount()
        
        if row_count == 0:
            QMessageBox.warning(self, "警告", "当前报表中没有数据可以导出")
            return
        
        # 弹出文件保存对话框
        file_path, _ = QFileDialog.getSaveFileName(
            self, "导出数据", "", "CSV文件 (*.csv);;所有文件 (*.*)"
        )
        
        if not file_path:
            return
        
        try:
            with open(file_path, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.writer(f)
                
                # 写入表头
                headers = [table.horizontalHeaderItem(col).text() for col in range(col_count)]
                writer.writerow(headers)
                
                # 写入数据
                for row in range(row_count):
                    row_data = []
                    for col in range(col_count):
                        item = table.item(row, col)
                        if item:
                            row_data.append(item.text())
                        else:
                            # 如果是单元格小部件，获取其文本
                            widget = table.cellWidget(row, col)
                            if widget and hasattr(widget, "text"):
                                row_data.append(widget.text())
                            else:
                                row_data.append("")
                    writer.writerow(row_data)
            
            QMessageBox.information(self, "成功", f"数据已成功导出到 {file_path}")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"导出数据失败: {e}")
    
    def export_inventory_data(self):
        """导出库存数据"""
        import csv
        from PyQt5.QtWidgets import QFileDialog
        
        # 获取当前表格中的数据
        table = self.inventory_table
        row_count = table.rowCount()
        col_count = table.columnCount()
        
        if row_count == 0:
            QMessageBox.warning(self, "警告", "当前库存报表中没有数据可以导出")
            return
        
        # 弹出文件保存对话框
        file_path, _ = QFileDialog.getSaveFileName(
            self, "导出数据", "", "CSV文件 (*.csv);;所有文件 (*.*)"
        )
        
        if not file_path:
            return
        
        try:
            with open(file_path, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.writer(f)
                
                # 写入表头
                headers = [table.horizontalHeaderItem(col).text() for col in range(col_count)]
                writer.writerow(headers)
                
                # 写入数据
                for row in range(row_count):
                    row_data = []
                    for col in range(col_count):
                        item = table.item(row, col)
                        if item:
                            row_data.append(item.text())
                        else:
                            # 如果是单元格小部件，获取其文本
                            widget = table.cellWidget(row, col)
                            if widget and hasattr(widget, "text"):
                                row_data.append(widget.text())
                            else:
                                row_data.append("")
                    writer.writerow(row_data)
            
            QMessageBox.information(self, "成功", f"数据已成功导出到 {file_path}")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"导出数据失败: {e}")
    
    def export_customer_data(self):
        """导出客户数据"""
        import csv
        from PyQt5.QtWidgets import QFileDialog
        
        # 获取当前表格中的数据
        table = self.customer_table
        row_count = table.rowCount()
        col_count = table.columnCount()
        
        if row_count == 0:
            QMessageBox.warning(self, "警告", "当前客户报表中没有数据可以导出")
            return
        
        # 弹出文件保存对话框
        file_path, _ = QFileDialog.getSaveFileName(
            self, "导出数据", "", "CSV文件 (*.csv);;所有文件 (*.*)"
        )
        
        if not file_path:
            return
        
        try:
            with open(file_path, 'w', newline='', encoding='utf-8-sig') as f:
                writer = csv.writer(f)
                
                # 写入表头
                headers = [table.horizontalHeaderItem(col).text() for col in range(col_count)]
                writer.writerow(headers)
                
                # 写入数据
                for row in range(row_count):
                    row_data = []
                    for col in range(col_count):
                        item = table.item(row, col)
                        if item:
                            row_data.append(item.text())
                        else:
                            # 如果是单元格小部件，获取其文本
                            widget = table.cellWidget(row, col)
                            if widget and hasattr(widget, "text"):
                                row_data.append(widget.text())
                            else:
                                row_data.append("")
                    writer.writerow(row_data)
            
            QMessageBox.information(self, "成功", f"数据已成功导出到 {file_path}")
        except Exception as e:
            QMessageBox.critical(self, "错误", f"导出数据失败: {e}")
    
    def refresh_data(self):
        """刷新数据"""
        pass
