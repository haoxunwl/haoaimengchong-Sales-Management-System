#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
浩讯亿通宠物用品销售管理系统
"""

import sys
import os
import time
import threading
from datetime import datetime, timedelta
from PyQt5.QtWidgets import QApplication
from PyQt5.QtGui import QIcon
from PyQt5.QtCore import QSettings, QTranslator, QLocale, QThread, pyqtSignal

# 添加项目路径
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from ui.login_window import LoginWindow
from ui.main_window import MainWindow
from database.db_manager import DBManager
from utils.logger import setup_logger

class AutoBackupThread(QThread):
    """自动备份线程类"""
    backup_signal = pyqtSignal(str)  # 备份完成信号
    
    def __init__(self, db_manager):
        super().__init__()
        self.db_manager = db_manager
        self.logger = setup_logger()
        self.running = True
    
    def run(self):
        """线程运行函数"""
        self.logger.info("自动备份线程启动")
        while self.running:
            try:
                # 检查是否需要执行备份
                if self.need_backup():
                    self.perform_backup()
                # 每小时检查一次
                time.sleep(3600)
            except Exception as e:
                self.logger.error(f"自动备份线程错误: {e}")
                time.sleep(3600)
        self.logger.info("自动备份线程停止")
    
    def need_backup(self):
        """检查是否需要执行备份"""
        # 获取自动备份配置
        auto_backup_enabled = self.db_manager.execute_query(
            "SELECT param_value FROM system_params WHERE param_key = 'auto_backup_enabled'"
        )
        
        if not auto_backup_enabled or auto_backup_enabled[0][0] != '1':
            return False
        
        # 获取备份间隔和备份时间
        backup_interval = int(self.db_manager.execute_query(
            "SELECT param_value FROM system_params WHERE param_key = 'auto_backup_interval'"
        )[0][0])
        
        backup_time_str = self.db_manager.execute_query(
            "SELECT param_value FROM system_params WHERE param_key = 'auto_backup_time'"
        )[0][0]
        
        # 解析备份时间
        backup_time = datetime.strptime(backup_time_str, "%H:%M:%S").time()
        
        # 获取当前时间
        now = datetime.now()
        current_time = now.time()
        
        # 检查是否到达备份时间
        if current_time.hour == backup_time.hour and current_time.minute == backup_time.minute:
            # 检查距离上次备份是否超过了备份间隔
            last_backup = self.db_manager.execute_query(
                "SELECT MAX(backup_time) FROM backup_records WHERE backup_status = '成功'"
            )
            
            if not last_backup or not last_backup[0][0]:
                # 从未备份过，需要备份
                return True
            
            last_backup_time = datetime.strptime(last_backup[0][0], "%Y-%m-%d %H:%M:%S")
            days_since_last_backup = (now - last_backup_time).days
            
            if days_since_last_backup >= backup_interval:
                return True
        
        return False
    
    def perform_backup(self):
        """执行自动备份"""
        self.logger.info("开始执行自动备份")
        
        try:
            import os
            import shutil
            from datetime import datetime
            
            # 创建备份目录
            backup_dir = "backups"
            if not os.path.exists(backup_dir):
                os.makedirs(backup_dir)
            
            # 生成备份文件名
            backup_time = datetime.now().strftime("%Y%m%d_%H%M%S")
            backup_file = os.path.join(backup_dir, f"pet_sales_backup_{backup_time}.db")
            
            # 复制数据库文件
            shutil.copy2("database/pet_sales.db", backup_file)
            
            # 获取备份文件大小
            backup_size = os.path.getsize(backup_file)
            
            # 记录备份信息
            self.db_manager.execute_update(
                "INSERT INTO backup_records (backup_file, backup_size, backup_time, backup_status, operator_id) VALUES (?, ?, ?, ?, ?)",
                (backup_file, backup_size, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), "成功", 1)
            )
            
            # 清理过期备份
            self.cleanup_old_backups()
            
            self.logger.info(f"自动备份成功，备份文件：{backup_file}")
            self.backup_signal.emit(f"自动备份成功，备份文件：{backup_file}")
        except Exception as e:
            self.logger.error(f"自动备份失败：{e}")
            
            # 记录失败信息
            self.db_manager.execute_update(
                "INSERT INTO backup_records (backup_file, backup_size, backup_time, backup_status, operator_id) VALUES (?, ?, ?, ?, ?)",
                (backup_file, 0, datetime.now().strftime("%Y-%m-%d %H:%M:%S"), f"失败：{e}", 1)
            )
    
    def cleanup_old_backups(self):
        """清理过期备份"""
        try:
            # 获取备份保留天数
            retention_days = int(self.db_manager.execute_query(
                "SELECT param_value FROM system_params WHERE param_key = 'backup_retention_days'"
            )[0][0])
            
            # 计算过期时间
            expire_time = datetime.now() - timedelta(days=retention_days)
            
            # 获取过期备份记录
            expired_backups = self.db_manager.execute_query(
                "SELECT id, backup_file FROM backup_records WHERE backup_time < ?",
                (expire_time.strftime("%Y-%m-%d %H:%M:%S"),)
            )
            
            # 删除过期备份文件和记录
            for backup in expired_backups:
                backup_id, backup_file = backup
                
                # 删除备份文件
                if os.path.exists(backup_file):
                    os.remove(backup_file)
                    self.logger.info(f"已删除过期备份文件：{backup_file}")
                
                # 删除备份记录
                self.db_manager.execute_update(
                    "DELETE FROM backup_records WHERE id = ?",
                    (backup_id,)
                )
        except Exception as e:
            self.logger.error(f"清理过期备份失败：{e}")
    
    def stop(self):
        """停止线程"""
        self.running = False
        self.wait()

class PetSalesSystem:
    """宠物用品销售管理系统主类"""
    
    def __init__(self):
        self.app = QApplication(sys.argv)
        self.app.setApplicationName("浩艾萌宠销售管理系统")
        self.app.setApplicationVersion("1.0.0")
        self.app.setOrganizationName("浩讯亿通")
        self.app.setOrganizationDomain("haoxunyitong.com")
        
        # 设置图标
        # self.app.setWindowIcon(QIcon("resources/icons/app_icon.png"))
        
        # 初始化日志
        self.logger = setup_logger()
        self.logger.info("系统启动")
        
        # 初始化数据库
        self.db_manager = DBManager()
        self.db_manager.init_database()
        
        # 初始化设置
        self.settings = QSettings("浩讯亿通", "PetSalesSystem")
        
        # 初始化自动备份线程
        self.auto_backup_thread = AutoBackupThread(self.db_manager)
        self.auto_backup_thread.start()
        
        # 初始化登录窗口
        self.login_window = LoginWindow()
        self.login_window.login_success.connect(self.show_main_window)
        
    def show_main_window(self, user_info):
        """显示主窗口"""
        self.main_window = MainWindow(user_info)
        self.login_window.close()
        self.main_window.show()
        self.logger.info(f"用户 {user_info['username']} 登录成功")
        
        # 执行系统自检
        from utils.system_check import SystemChecker
        checker = SystemChecker()
        checker.show_check_results(self.main_window)
        
    def run(self):
        """运行系统"""
        self.login_window.show()
        result = self.app.exec_()
        
        # 停止自动备份线程
        self.auto_backup_thread.stop()
        
        return result

if __name__ == "__main__":
    system = PetSalesSystem()
    sys.exit(system.run())
