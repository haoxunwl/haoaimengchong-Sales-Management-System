#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
为销售订单表添加销售渠道字段
"""

from database.db_manager import DBManager

if __name__ == "__main__":
    db = DBManager()
    
    # 为销售订单表添加销售渠道字段
    try:
        db.connect()
        # 检查字段是否已存在
        db.cursor.execute("PRAGMA table_info(sales_orders)")
        columns = [row[1] for row in db.cursor.fetchall()]
        
        if "sales_channel" not in columns:
            # 添加销售渠道字段
            db.cursor.execute("ALTER TABLE sales_orders ADD COLUMN sales_channel TEXT DEFAULT '线下门店'")
            db.conn.commit()
            print("成功为sales_orders表添加sales_channel字段")
        else:
            print("sales_channel字段已存在")
    except Exception as e:
        print(f"添加字段失败: {e}")
        if db.conn:
            db.conn.rollback()
    finally:
        db.disconnect()