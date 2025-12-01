#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
检查数据库结构
"""

from database.db_manager import DBManager

if __name__ == "__main__":
    db = DBManager()
    cursor = db.conn.cursor()
    
    # 检查sales_orders表结构
    print("Sales Orders Table Structure:")
    cursor.execute('PRAGMA table_info(sales_orders)')
    for row in cursor.fetchall():
        print(row)
    
    db.disconnect()