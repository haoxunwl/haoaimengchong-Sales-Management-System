#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据库管理模块
"""

import sqlite3
import os
from datetime import datetime, timedelta
from werkzeug.security import generate_password_hash, check_password_hash
from utils.logger import setup_logger

class DBManager:
    """数据库管理类"""
    
    def __init__(self, db_path="database/pet_sales.db"):
        """初始化数据库连接"""
        self.db_path = db_path
        self.conn = None
        self.cursor = None
        self.logger = setup_logger()
    
    def connect(self):
        """连接数据库"""
        try:
            self.conn = sqlite3.connect(self.db_path)
            self.cursor = self.conn.cursor()
            # 启用外键约束
            self.cursor.execute("PRAGMA foreign_keys = ON")
            return True
        except sqlite3.Error as e:
            print(f"数据库连接失败: {e}")
            return False
    
    def disconnect(self):
        """断开数据库连接"""
        if self.conn:
            self.conn.close()
            self.conn = None
            self.cursor = None
    
    def init_database(self):
        """初始化数据库表结构"""
        self.connect()
        
        # 创建用户表
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password TEXT NOT NULL,
                real_name TEXT NOT NULL,
                role TEXT NOT NULL DEFAULT 'employee',
                status INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                last_login_time TEXT
            )
        ''')
        
        # 创建商品分类表
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS product_categories (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT UNIQUE NOT NULL,
                description TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        ''')
        
        # 创建商品表
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS products (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_code TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                category_id INTEGER NOT NULL,
                brand TEXT,
                spec TEXT,
                unit TEXT NOT NULL,
                purchase_price REAL NOT NULL,
                selling_price REAL NOT NULL,
                stock_quantity INTEGER NOT NULL DEFAULT 0,
                min_stock INTEGER NOT NULL DEFAULT 10,
                status INTEGER NOT NULL DEFAULT 1,
                description TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (category_id) REFERENCES product_categories (id)
            )
        ''')
        
        # 创建客户表
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS customers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                customer_code TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                contact_person TEXT,
                phone TEXT NOT NULL,
                email TEXT,
                address TEXT,
                level TEXT NOT NULL DEFAULT '普通',
                credit_limit REAL NOT NULL DEFAULT 0,
                status INTEGER NOT NULL DEFAULT 1,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        ''')
        
        # 创建销售订单表
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS sales_orders (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_code TEXT UNIQUE NOT NULL,
                customer_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                order_date TEXT NOT NULL,
                total_amount REAL NOT NULL,
                discount REAL NOT NULL DEFAULT 0,
                actual_amount REAL NOT NULL,
                payment_status TEXT NOT NULL DEFAULT '未付款',
                order_status TEXT NOT NULL DEFAULT '待处理',
                remark TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (customer_id) REFERENCES customers (id),
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # 创建销售订单明细表
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS sales_order_details (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                order_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                unit_price REAL NOT NULL,
                subtotal REAL NOT NULL,
                FOREIGN KEY (order_id) REFERENCES sales_orders (id),
                FOREIGN KEY (product_id) REFERENCES products (id)
            )
        ''')
        
        # 创建库存变动表
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS inventory_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                product_id INTEGER NOT NULL,
                change_type TEXT NOT NULL,
                change_quantity INTEGER NOT NULL,
                before_quantity INTEGER NOT NULL,
                after_quantity INTEGER NOT NULL,
                operator_id INTEGER NOT NULL,
                operation_time TEXT NOT NULL,
                remark TEXT,
                FOREIGN KEY (product_id) REFERENCES products (id),
                FOREIGN KEY (operator_id) REFERENCES users (id)
            )
        ''')
        
        # 创建销售退货表
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS sales_returns (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                return_code TEXT UNIQUE NOT NULL,
                order_id INTEGER NOT NULL,
                customer_id INTEGER NOT NULL,
                user_id INTEGER NOT NULL,
                return_date TEXT NOT NULL,
                total_amount REAL NOT NULL,
                return_reason TEXT NOT NULL,
                audit_status TEXT NOT NULL DEFAULT '待审核',
                process_status TEXT NOT NULL DEFAULT '待处理',
                remark TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL,
                FOREIGN KEY (order_id) REFERENCES sales_orders (id),
                FOREIGN KEY (customer_id) REFERENCES customers (id),
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # 创建销售退货明细表
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS sales_return_details (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                return_id INTEGER NOT NULL,
                product_id INTEGER NOT NULL,
                quantity INTEGER NOT NULL,
                unit_price REAL NOT NULL,
                subtotal REAL NOT NULL,
                FOREIGN KEY (return_id) REFERENCES sales_returns (id),
                FOREIGN KEY (product_id) REFERENCES products (id)
            )
        ''')
        
        # 创建系统日志表
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS system_logs (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER,
                operation TEXT NOT NULL,
                module TEXT NOT NULL,
                ip_address TEXT,
                operation_time TEXT NOT NULL,
                remark TEXT,
                FOREIGN KEY (user_id) REFERENCES users (id)
            )
        ''')
        
        # 创建登录尝试表
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS login_attempts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT NOT NULL,
                attempt_time TEXT NOT NULL,
                is_success INTEGER NOT NULL DEFAULT 0,
                ip_address TEXT
            )
        ''')
        
        # 创建系统参数表
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS system_params (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                param_key TEXT UNIQUE NOT NULL,
                param_value TEXT NOT NULL,
                param_name TEXT NOT NULL,
                param_desc TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        ''')
        
        # 创建数据备份记录表
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS backup_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                backup_file TEXT NOT NULL,
                backup_size INTEGER NOT NULL,
                backup_time TEXT NOT NULL,
                backup_status TEXT NOT NULL,
                operator_id INTEGER NOT NULL,
                FOREIGN KEY (operator_id) REFERENCES users(id)
            )
        ''')
        
        # 创建自动备份任务表
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS backup_tasks (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                task_name TEXT NOT NULL,
                task_type TEXT NOT NULL DEFAULT 'auto',
                interval_days INTEGER DEFAULT 1,
                backup_time TEXT DEFAULT '02:00:00',
                is_enabled INTEGER DEFAULT 0,
                last_run_time TEXT,
                next_run_time TEXT,
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
        ''')
        
        # 插入初始系统参数
        self.cursor.execute("SELECT COUNT(*) FROM system_params")
        if self.cursor.fetchone()[0] == 0:
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            initial_params = [
                ("company_name", "浩讯亿通宠物用品有限公司", "公司名称", "系统显示的公司名称", now, now),
                ("system_name", "浩讯亿通宠物用品销售管理系统", "系统名称", "系统的正式名称", now, now),
                ("system_version", "1.0.0", "系统版本", "系统的当前版本", now, now),
                ("default_safety_stock", "10", "默认安全库存", "新商品的默认安全库存数量", now, now),
                ("invoice_prefix", "INV", "发票前缀", "发票编号的前缀", now, now),
                ("order_prefix", "SO", "订单前缀", "订单编号的前缀", now, now),
                ("return_prefix", "SR", "退货前缀", "退货编号的前缀", now, now),
                ("auto_backup_enabled", "0", "自动备份开关", "是否启用自动备份功能", now, now),
                ("auto_backup_interval", "1", "自动备份间隔", "自动备份的天数间隔", now, now),
                ("auto_backup_time", "02:00:00", "自动备份时间", "自动备份执行的时间", now, now),
                ("backup_retention_days", "30", "备份保留天数", "自动备份文件的保留天数", now, now)
            ]
            
            self.cursor.executemany(
                "INSERT INTO system_params (param_key, param_value, param_name, param_desc, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
                initial_params
            )
        
        # 插入默认管理员用户
        self.cursor.execute("SELECT COUNT(*) FROM users")
        if self.cursor.fetchone()[0] == 0:
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            hashed_password = generate_password_hash("123456")
            self.cursor.execute(
                "INSERT INTO users (username, password, real_name, role, status, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
                ("admin", hashed_password, "管理员", "admin", 1, now, now)
            )
        
        # 插入默认商品分类
        self.cursor.execute("SELECT COUNT(*) FROM product_categories")
        if self.cursor.fetchone()[0] == 0:
            now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            categories = [
                ("狗粮", "各种品牌和规格的狗粮", now, now),
                ("猫粮", "各种品牌和规格的猫粮", now, now),
                ("宠物零食", "宠物零食和罐头", now, now),
                ("宠物用品", "宠物玩具、窝具、牵引绳等", now, now),
                ("宠物保健品", "宠物营养补充剂和保健品", now, now)
            ]
            self.cursor.executemany(
                "INSERT INTO product_categories (name, description, created_at, updated_at) VALUES (?, ?, ?, ?)",
                categories
            )
        
        # 创建索引，优化查询性能
        # users表：username字段索引
        self.cursor.execute("CREATE INDEX IF NOT EXISTS idx_users_username ON users(username)")
        
        # products表：product_code和name字段索引
        self.cursor.execute("CREATE INDEX IF NOT EXISTS idx_products_product_code ON products(product_code)")
        self.cursor.execute("CREATE INDEX IF NOT EXISTS idx_products_name ON products(name)")
        self.cursor.execute("CREATE INDEX IF NOT EXISTS idx_products_category_id ON products(category_id)")
        
        # customers表：customer_code和name字段索引
        self.cursor.execute("CREATE INDEX IF NOT EXISTS idx_customers_customer_code ON customers(customer_code)")
        self.cursor.execute("CREATE INDEX IF NOT EXISTS idx_customers_name ON customers(name)")
        
        # sales_orders表：order_code和customer_id字段索引
        self.cursor.execute("CREATE INDEX IF NOT EXISTS idx_sales_orders_order_code ON sales_orders(order_code)")
        self.cursor.execute("CREATE INDEX IF NOT EXISTS idx_sales_orders_customer_id ON sales_orders(customer_id)")
        
        # sales_order_details表：order_id和product_id字段索引
        self.cursor.execute("CREATE INDEX IF NOT EXISTS idx_sales_order_details_order_id ON sales_order_details(order_id)")
        self.cursor.execute("CREATE INDEX IF NOT EXISTS idx_sales_order_details_product_id ON sales_order_details(product_id)")
        
        self.conn.commit()
        self.disconnect()
    
    def execute_query(self, query, params=None):
        """执行查询"""
        result = []
        try:
            self.connect()
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            result = self.cursor.fetchall()
            self.logger.info(f"查询执行成功: {query}，参数: {params}")
        except sqlite3.Error as e:
            error_msg = f"查询执行失败: {e}，SQL: {query}，参数: {params}"
            print(error_msg)
            self.logger.error(error_msg)
        finally:
            self.disconnect()
        return result
    
    def execute_update(self, query, params=None):
        """执行更新操作"""
        affected_rows = 0
        try:
            self.connect()
            if params:
                self.cursor.execute(query, params)
            else:
                self.cursor.execute(query)
            self.conn.commit()
            affected_rows = self.cursor.rowcount
            self.logger.info(f"更新执行成功: {query}，参数: {params}，影响行数: {affected_rows}")
        except sqlite3.Error as e:
            error_msg = f"更新执行失败: {e}，SQL: {query}，参数: {params}"
            print(error_msg)
            self.logger.error(error_msg)
            if self.conn:
                self.conn.rollback()
        finally:
            self.disconnect()
        return affected_rows
    
    def execute_many(self, query, params_list):
        """执行批量操作"""
        affected_rows = 0
        try:
            self.connect()
            self.cursor.executemany(query, params_list)
            self.conn.commit()
            affected_rows = self.cursor.rowcount
            self.logger.info(f"批量操作执行成功: {query}，参数列表: {params_list}，影响行数: {affected_rows}")
        except sqlite3.Error as e:
            error_msg = f"批量操作执行失败: {e}，SQL: {query}"
            print(error_msg)
            self.logger.error(error_msg)
            if self.conn:
                self.conn.rollback()
        finally:
            self.disconnect()
        return affected_rows
    
    def record_login_attempt(self, username, is_success, ip_address=None):
        """记录登录尝试"""
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        query = "INSERT INTO login_attempts (username, attempt_time, is_success, ip_address) VALUES (?, ?, ?, ?)"
        params = (username, now, 1 if is_success else 0, ip_address)
        return self.execute_update(query, params)
    
    def get_failed_login_attempts(self, username):
        """获取指定用户名在12小时内的失败尝试次数"""
        # 计算12小时前的时间
        twelve_hours_ago = (datetime.now() - timedelta(hours=12)).strftime("%Y-%m-%d %H:%M:%S")
        query = """
            SELECT COUNT(*) FROM login_attempts 
            WHERE username = ? AND is_success = 0 AND attempt_time >= ?
        """
        result = self.execute_query(query, (username, twelve_hours_ago))
        return result[0][0] if result else 0
    
    def is_account_locked(self, username):
        """检查指定用户名是否被冻结"""
        # 计算1分钟前的时间
        one_minute_ago = (datetime.now() - timedelta(minutes=1)).strftime("%Y-%m-%d %H:%M:%S")
        # 检查12小时内失败次数是否超过10次，且最后一次失败时间在1分钟内
        query = """
            SELECT COUNT(*), MAX(attempt_time) FROM login_attempts 
            WHERE username = ? AND is_success = 0 AND attempt_time >= ?
        """
        twelve_hours_ago = (datetime.now() - timedelta(hours=12)).strftime("%Y-%m-%d %H:%M:%S")
        result = self.execute_query(query, (username, twelve_hours_ago))
        if result and result[0][0] >= 10:
            last_attempt_time = result[0][1]
            # 检查最后一次失败时间是否在1分钟内
            if last_attempt_time >= one_minute_ago:
                return True
        return False
    
    def clear_login_attempts(self, username):
        """清除指定用户名的登录尝试记录"""
        query = "DELETE FROM login_attempts WHERE username = ?"
        return self.execute_update(query, (username,))
    
    def authenticate_user(self, username, password):
        """用户认证"""
        # 查询用户
        query = "SELECT id, username, real_name, role, password FROM users WHERE username = ? AND status = 1"
        result = self.execute_query(query, (username,))
        
        if result:
            user = result[0]
            # 验证密码
            if check_password_hash(user[4], password):
                return {
                    "id": user[0],
                    "username": user[1],
                    "real_name": user[2],
                    "role": user[3]
                }
        return None
    
    def log_operation(self, user_id, operation, module, ip_address=None, remark=None):
        """记录系统操作日志"""
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        query = """
            INSERT INTO system_logs (user_id, operation, module, ip_address, operation_time, remark)
            VALUES (?, ?, ?, ?, ?, ?)
        """
        params = (user_id, operation, module, ip_address, now, remark)
        return self.execute_update(query, params)
    
    def record_user_login(self, user_id, username, ip_address=None):
        """记录用户登录"""
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        # 记录登录日志
        self.log_operation(user_id, "登录系统", "登录模块", ip_address, f"用户 {username} 登录成功")
        
        # 更新用户最后登录时间
        self.execute_update(
            "UPDATE users SET last_login_time = ? WHERE id = ?",
            (now, user_id)
        )
        return True
    
    def record_user_logout(self, user_id, username, ip_address=None):
        """记录用户登出"""
        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        # 记录登出日志
        self.log_operation(user_id, "退出系统", "登录模块", ip_address, f"用户 {username} 退出成功")
        return True
