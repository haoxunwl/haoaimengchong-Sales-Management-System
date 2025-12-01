#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查数据库结构并创建必要的表
"""

from database.db_manager import DBManager
from datetime import datetime

# 连接数据库
db = DBManager()
db.connect()

# 检查系统参数表是否存在
db.cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='system_params'")
if not db.cursor.fetchone():
    # 创建系统参数表
    db.cursor.execute("""
        CREATE TABLE IF NOT EXISTS system_params (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            param_key TEXT UNIQUE NOT NULL,
            param_value TEXT NOT NULL,
            param_name TEXT NOT NULL,
            param_desc TEXT,
            created_at DATETIME NOT NULL,
            updated_at DATETIME NOT NULL
        )
    """)
    print("创建系统参数表成功")
    
    # 插入初始系统参数
    initial_params = [
        ("company_name", "浩讯亿通宠物用品有限公司", "公司名称", "系统显示的公司名称", datetime.now(), datetime.now()),
        ("system_name", "浩讯亿通宠物用品销售管理系统", "系统名称", "系统的正式名称", datetime.now(), datetime.now()),
        ("system_version", "1.0.0", "系统版本", "系统的当前版本", datetime.now(), datetime.now()),
        ("default_safety_stock", "10", "默认安全库存", "新商品的默认安全库存数量", datetime.now(), datetime.now()),
        ("invoice_prefix", "INV", "发票前缀", "发票编号的前缀", datetime.now(), datetime.now()),
        ("order_prefix", "SO", "订单前缀", "订单编号的前缀", datetime.now(), datetime.now()),
        ("return_prefix", "SR", "退货前缀", "退货编号的前缀", datetime.now(), datetime.now())
    ]
    
    db.cursor.executemany(
        "INSERT INTO system_params (param_key, param_value, param_name, param_desc, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)",
        initial_params
    )
    db.conn.commit()
    print("插入初始系统参数成功")
else:
    print("系统参数表已存在")

# 检查数据备份表是否存在
db.cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='backup_records'")
if not db.cursor.fetchone():
    # 创建数据备份记录表
    db.cursor.execute("""
        CREATE TABLE IF NOT EXISTS backup_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            backup_file TEXT NOT NULL,
            backup_size INTEGER NOT NULL,
            backup_time DATETIME NOT NULL,
            backup_status TEXT NOT NULL,
            operator_id INTEGER NOT NULL,
            FOREIGN KEY (operator_id) REFERENCES users(id)
        )
    """)
    print("创建数据备份记录表成功")
else:
    print("数据备份记录表已存在")

# 关闭数据库连接
db.disconnect()
print("数据库检查完成")