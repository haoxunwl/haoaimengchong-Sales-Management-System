#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
添加自动备份相关的系统参数
"""

from database.db_manager import DBManager
from datetime import datetime


def add_backup_params():
    """添加自动备份相关的系统参数"""
    db = DBManager()
    db.connect()
    
    try:
        now = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
        
        # 自动备份相关参数
        backup_params = [
            ('auto_backup_enabled', '0', '启用自动备份', '是否启用系统自动备份功能'),
            ('auto_backup_interval', '7', '备份间隔', '自动备份的间隔天数'),
            ('auto_backup_time', '02:00:00', '备份时间', '自动备份执行的时间'),
            ('backup_retention_days', '30', '备份保留天数', '自动备份文件的保留天数')
        ]
        
        # 添加或忽略已存在的参数
        for param in backup_params:
            db.execute_update(
                'INSERT OR IGNORE INTO system_params (param_key, param_value, param_name, param_desc, created_at, updated_at) VALUES (?, ?, ?, ?, ?, ?)',
                (*param, now, now)
            )
        
        # 查看添加的参数
        params = db.execute_query('SELECT * FROM system_params WHERE param_key LIKE ?', ('%backup%',))
        print('自动备份参数:')
        for param in params:
            print(f"  {param[1]}: {param[2]} ({param[3]})")
        
        print('\n参数添加完成！')
        
    except Exception as e:
        print(f'添加参数时出错: {e}')
    finally:
        db.disconnect()


if __name__ == '__main__':
    add_backup_params()
