#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
系统自检模块
"""

from database.db_manager import DBManager
from PyQt5.QtWidgets import QMessageBox

class SystemChecker:
    """系统自检类"""
    
    def __init__(self):
        """初始化自检类"""
        self.db_manager = DBManager()
        self.check_results = []
    
    def run_checks(self):
        """运行所有检查"""
        self.check_results = []
        
        # 运行各项检查
        self.check_database_connection()
        self.check_database_tables()
        self.check_initial_data()
        self.check_system_functions()
        
        return self.check_results
    
    def check_database_connection(self):
        """检查数据库连接"""
        try:
            self.db_manager.connect()
            self.db_manager.disconnect()
            self.check_results.append(("数据库连接", "成功", True))
        except Exception as e:
            self.check_results.append(("数据库连接", f"失败: {e}", False))
    
    def check_database_tables(self):
        """检查数据库表结构"""
        required_tables = [
            "users", "product_categories", "products", "customers", 
            "sales_orders", "sales_order_details", "inventory_logs", 
            "sales_returns", "sales_return_details", "system_logs"
        ]
        
        try:
            self.db_manager.connect()
            
            # 获取所有表名
            self.db_manager.cursor.execute("SELECT name FROM sqlite_master WHERE type='table'")
            existing_tables = [table[0] for table in self.db_manager.cursor.fetchall()]
            
            for table in required_tables:
                if table in existing_tables:
                    self.check_results.append((f"表 {table}", "存在", True))
                else:
                    self.check_results.append((f"表 {table}", "不存在", False))
            
            self.db_manager.disconnect()
        except Exception as e:
            self.check_results.append(("表结构检查", f"失败: {e}", False))
    
    def check_initial_data(self):
        """检查初始数据完整性"""
        try:
            self.db_manager.connect()
            
            # 检查管理员用户
            self.db_manager.cursor.execute("SELECT COUNT(*) FROM users WHERE username = 'admin'")
            admin_count = self.db_manager.cursor.fetchone()[0]
            if admin_count > 0:
                self.check_results.append(("管理员用户", "存在", True))
            else:
                self.check_results.append(("管理员用户", "不存在", False))
            
            # 检查商品分类
            self.db_manager.cursor.execute("SELECT COUNT(*) FROM product_categories")
            category_count = self.db_manager.cursor.fetchone()[0]
            if category_count > 0:
                self.check_results.append(("商品分类", f"存在 {category_count} 个", True))
            else:
                self.check_results.append(("商品分类", "不存在", False))
            
            self.db_manager.disconnect()
        except Exception as e:
            self.check_results.append(("初始数据检查", f"失败: {e}", False))
    
    def check_system_functions(self):
        """检查系统功能可用性"""
        try:
            # 检查商品管理模块
            from ui.product_management import ProductManagement
            product_management = ProductManagement()
            self.check_results.append(("商品管理模块", "初始化成功", True))
            
            # 检查客户管理模块
            from ui.customer_management import CustomerManagement
            customer_management = CustomerManagement()
            self.check_results.append(("客户管理模块", "初始化成功", True))
            
            # 检查销售管理模块
            from ui.sales_management import SalesManagement
            sales_management = SalesManagement()
            self.check_results.append(("销售管理模块", "初始化成功", True))
            
            # 检查库存管理模块
            from ui.inventory_management import InventoryManagement
            inventory_management = InventoryManagement()
            self.check_results.append(("库存管理模块", "初始化成功", True))
            
            # 检查统计报表模块
            from ui.report_management import ReportManagement
            report_management = ReportManagement()
            self.check_results.append(("统计报表模块", "初始化成功", True))
            
            # 检查系统设置模块
            from ui.system_settings import SystemSettings
            system_settings = SystemSettings()
            self.check_results.append(("系统设置模块", "初始化成功", True))
            
        except Exception as e:
            self.check_results.append(("功能模块检查", f"失败: {e}", False))
    
    def show_check_results(self, parent=None):
        """显示检查结果"""
        # 直接执行系统自检，无需询问用户
        results = self.run_checks()
        
        # 生成检查结果文本
        success_count = sum(1 for _, _, success in results if success)
        total_count = len(results)
        
        result_text = f"系统自检结果：{success_count}/{total_count} 项检查通过\n\n"
        for item, status, success in results:
            status_icon = "✓" if success else "✗"
            result_text += f"{status_icon} {item}: {status}\n"
        
        # 显示检查结果
        QMessageBox.information(parent, "系统自检", result_text)
        
        return success_count == total_count