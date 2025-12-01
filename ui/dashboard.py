#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
数据大屏模块
"""

from PyQt5.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QLabel, QGroupBox, QGridLayout,
    QFrame, QPushButton, QTableWidget, QTableWidgetItem, QSizePolicy,
    QScrollArea
)
from PyQt5.QtCore import Qt, QTimer, QPropertyAnimation, QEasingCurve
from PyQt5.QtGui import QFont, QColor, QPalette
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure
import matplotlib.pyplot as plt
# 设置matplotlib中文显示
plt.rcParams['font.sans-serif'] = ['SimHei', 'Microsoft YaHei', 'Arial Unicode MS']
plt.rcParams['axes.unicode_minus'] = False
from database.db_manager import DBManager
from datetime import datetime, timedelta
import numpy as np

class ChartCanvas(FigureCanvas):
    """图表画布类"""
    
    def __init__(self, parent=None, width=8, height=4, dpi=100):
        self.fig = Figure(figsize=(width, height), dpi=dpi)
        self.axes = self.fig.add_subplot(111)
        super().__init__(self.fig)
        self.setParent(parent)
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        self.updateGeometry()
    
    def clear(self):
        """清除图表"""
        self.axes.clear()
    
    def draw_chart(self):
        """绘制图表，子类实现"""
        pass

class LineChartCanvas(ChartCanvas):
    """折线图画布类"""
    
    def draw_chart(self, dates, values, title="折线图"):
        """绘制折线图"""
        self.clear()
        # 设置深色主题样式，与容器背景一致
        self.fig.patch.set_facecolor('#334155')
        self.axes.set_facecolor('#334155')
        
        # 设置坐标轴颜色
        self.axes.spines['bottom'].set_color('#94a3b8')
        self.axes.spines['left'].set_color('#94a3b8')
        self.axes.spines['top'].set_color('none')
        self.axes.spines['right'].set_color('none')
        
        # 设置刻度颜色
        self.axes.tick_params(axis='x', colors='#94a3b8', rotation=45, labelsize=11)
        self.axes.tick_params(axis='y', colors='#94a3b8', labelsize=11)
        
        # 设置网格颜色
        self.axes.grid(True, linestyle='--', alpha=0.2, color='#94a3b8')
        
        # 绘制折线图，使用更现代的样式
        self.axes.plot(dates, values, marker='o', linestyle='-', color='#3b82f6', linewidth=2.5, markersize=6, alpha=0.9)
        
        # 设置标题和标签颜色
        self.axes.set_title(title, fontsize=13, fontweight='600', color='#f1f5f9', pad=15)
        self.axes.set_xlabel('日期', fontsize=11, color='#94a3b8', labelpad=10)
        self.axes.set_ylabel('销售额 (元)', fontsize=11, color='#94a3b8', labelpad=10)
        
        self.fig.tight_layout()
        self.draw()

class BarChartCanvas(ChartCanvas):
    """柱形图画布类"""
    
    def draw_chart(self, labels, values, title="柱形图"):
        """绘制柱形图"""
        self.clear()
        # 设置深色主题样式，与容器背景一致
        self.fig.patch.set_facecolor('#334155')
        self.axes.set_facecolor('#334155')
        
        # 设置坐标轴颜色
        self.axes.spines['bottom'].set_color('#94a3b8')
        self.axes.spines['left'].set_color('#94a3b8')
        self.axes.spines['top'].set_color('none')
        self.axes.spines['right'].set_color('none')
        
        # 设置刻度颜色
        self.axes.tick_params(axis='x', colors='#94a3b8', rotation=45, labelsize=11)
        self.axes.tick_params(axis='y', colors='#94a3b8', labelsize=11)
        
        # 设置网格颜色
        self.axes.grid(True, linestyle='--', alpha=0.2, color='#94a3b8', axis='y')
        
        # 绘制柱形图，使用更现代的样式
        colors = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6']
        self.axes.bar(labels, values, color=colors, alpha=0.9, edgecolor='none')
        
        # 设置标题和标签颜色
        self.axes.set_title(title, fontsize=13, fontweight='600', color='#f1f5f9', pad=15)
        self.axes.set_xlabel('商品', fontsize=11, color='#94a3b8', labelpad=10)
        self.axes.set_ylabel('销售量', fontsize=11, color='#94a3b8', labelpad=10)
        
        self.fig.tight_layout()
        self.draw()

class PieChartCanvas(ChartCanvas):
    """饼图画布类"""
    
    def draw_chart(self, labels, values, title="饼图"):
        """绘制饼图"""
        self.clear()
        # 设置深色主题样式，与容器背景一致
        self.fig.patch.set_facecolor('#334155')
        self.axes.set_facecolor('#334155')
        
        colors = ['#3b82f6', '#10b981', '#f59e0b', '#ef4444', '#8b5cf6', '#ec4899']
        
        # 处理所有值都为0的情况，避免NaN错误
        total = sum(values)
        if total == 0:
            # 如果所有值都为0，绘制一个简单的饼图，只有一个扇区
            wedges, texts, autotexts = self.axes.pie([1], labels=['无数据'], autopct='%1.1f%%',
                                               startangle=90, colors=['#475569'], shadow=False)
        else:
            # 正常绘制饼图，添加柔和的阴影效果
            wedges, texts, autotexts = self.axes.pie(values, labels=labels, autopct='%1.1f%%',
                                               startangle=90, colors=colors, shadow=False,
                                               wedgeprops={'edgecolor': '#334155', 'linewidth': 2})
            # 设置文本样式
            for text in texts:
                text.set_fontsize(11)
                text.set_color('#f1f5f9')
                text.set_fontweight('500')
            for autotext in autotexts:
                autotext.set_fontsize(10)
                autotext.set_color('white')
                autotext.set_fontweight('600')
        
        # 设置标题颜色
        self.axes.set_title(title, fontsize=13, fontweight='600', color='#f1f5f9', pad=15)
        self.axes.axis('equal')  # 保证饼图是正圆形
        self.fig.tight_layout()
        self.draw()

class Dashboard(QWidget):
    """数据大屏类"""
    
    def __init__(self):
        super().__init__()
        self.db_manager = DBManager()
        self.init_ui()
        self.refresh_data()
        
        # 创建定时器，每30秒刷新一次数据
        self.timer = QTimer(self)
        self.timer.timeout.connect(self.refresh_data)
        self.timer.start(30000)
    
    def init_ui(self):
        """初始化UI"""
        # 使用简约现代的深色主题
        self.setStyleSheet("""
            QWidget {
                background-color: #1e293b;
                color: #f1f5f9;
            }
            QGroupBox {
                background-color: #334155;
                border: 1px solid #475569;
                border-radius: 16px;
                margin: 8px 0;
                padding: 20px;
                box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1), 0 1px 3px rgba(0, 0, 0, 0.08);
                transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
                backdrop-filter: blur(10px);
            }
            QGroupBox:hover {
                box-shadow: 0 6px 20px rgba(0, 0, 0, 0.15), 0 3px 10px rgba(0, 0, 0, 0.1);
                border-color: #64748b;
            }
            QGroupBox::title {
                color: #f1f5f9;
                font-weight: 600;
                font-size: 15px;
                padding: 0 12px;
                letter-spacing: 0.5px;
            }
            QLabel {
                font-family: 'Segoe UI', 'Microsoft YaHei', 'SF Pro Display', -apple-system, BlinkMacSystemFont, sans-serif;
                line-height: 1.5;
            }
            .title_label {
                font-size: 28px;
                font-weight: 700;
                color: #f1f5f9;
                letter-spacing: -0.5px;
            }
            .subtitle_label {
                font-size: 14px;
                color: #94a3b8;
                font-weight: 400;
            }
            .stat_value {
                font-size: 36px;
                font-weight: 700;
                color: #f1f5f9;
                letter-spacing: -0.5px;
            }
            .stat_label {
                font-size: 14px;
                color: #94a3b8;
                font-weight: 500;
                letter-spacing: 0.5px;
            }
            QPushButton {
                background-color: #3b82f6;
                color: white;
                border: none;
                border-radius: 8px;
                padding: 10px 20px;
                font-size: 13px;
                font-weight: 500;
                transition: all 0.2s ease;
            }
            QPushButton:hover {
                background-color: #2563eb;
                transform: translateY(-1px);
            }
            QPushButton:pressed {
                transform: translateY(0);
            }
            QTableWidget {
                background-color: #334155;
                border: 1px solid #475569;
                border-radius: 12px;
                color: #f1f5f9;
            }
            QTableWidget::header {
                background-color: #475569;
                color: #f1f5f9;
                font-weight: 600;
            }
            QTableWidget::item {
                background-color: #334155;
                color: #f1f5f9;
                border-bottom: 1px solid #475569;
            }
            QTableWidget::item:selected {
                background-color: #3b82f6;
                color: white;
            }
            QScrollArea {
                background-color: #1e293b;
                border: none;
            }
            QScrollArea::viewport {
                background-color: #1e293b;
            }
        """)
        
        # 创建滚动区域作为主容器
        scroll_area = QScrollArea(self)
        scroll_area.setWidgetResizable(True)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarAsNeeded)
        
        # 创建内容widget
        content_widget = QWidget()
        main_layout = QVBoxLayout(content_widget)
        main_layout.setContentsMargins(20, 20, 20, 40)  # 增加底部边距
        main_layout.setSpacing(24)  # 统一间距
        
        # 标题区域 - 简约设计
        title_container = QWidget()
        title_layout = QHBoxLayout(title_container)
        title_layout.setContentsMargins(0, 0, 0, 0)
        title_layout.setSpacing(15)
        
        title_label = QLabel("销售数据大屏")
        title_label.setObjectName("title_label")
        title_label.setStyleSheet(".title_label { font-size: 24px; font-weight: 600; color: #f1f5f9; }")
        title_layout.addWidget(title_label)
        
        title_layout.addStretch()
        
        refresh_btn = QPushButton("刷新数据")
        refresh_btn.clicked.connect(self.refresh_data)
        title_layout.addWidget(refresh_btn)
        
        main_layout.addWidget(title_container)
        
        # 统计卡片区域 - 简约网格布局
        stat_container = QWidget()
        stat_layout = QGridLayout(stat_container)
        stat_layout.setContentsMargins(0, 0, 0, 0)
        stat_layout.setSpacing(16)
        
        # 设置列拉伸因子，使布局更灵活
        for i in range(4):
            stat_layout.setColumnStretch(i, 1)
        
        # 今日销售额
        self.today_sales_widget = self.create_stat_card("今日销售额", "¥0.00", "#3b82f6")
        self.today_sales_widget.setMinimumSize(200, 120)
        stat_layout.addWidget(self.today_sales_widget, 0, 0)
        
        # 本月销售额
        self.month_sales_widget = self.create_stat_card("本月销售额", "¥0.00", "#10b981")
        self.month_sales_widget.setMinimumSize(200, 120)
        stat_layout.addWidget(self.month_sales_widget, 0, 1)
        
        # 总订单数
        self.total_orders_widget = self.create_stat_card("总订单数", "0", "#f59e0b")
        self.total_orders_widget.setMinimumSize(200, 120)
        stat_layout.addWidget(self.total_orders_widget, 0, 2)
        
        # 客户总数
        self.total_customers_widget = self.create_stat_card("客户总数", "0", "#8b5cf6")
        self.total_customers_widget.setMinimumSize(200, 120)
        stat_layout.addWidget(self.total_customers_widget, 0, 3)
        
        main_layout.addWidget(stat_container)
        
        # 图表区域 - 响应式网格
        chart_container = QWidget()
        chart_layout = QGridLayout(chart_container)
        chart_layout.setContentsMargins(0, 0, 0, 0)
        chart_layout.setSpacing(16)
        
        # 设置列拉伸因子，使布局更灵活
        chart_layout.setColumnStretch(0, 2)
        chart_layout.setColumnStretch(1, 1)
        chart_layout.setRowStretch(0, 1)
        chart_layout.setRowStretch(1, 1)
        
        # 销售趋势图
        self.sales_trend_chart = self.create_sales_trend_chart()
        self.sales_trend_chart.setMinimumSize(400, 300)
        chart_layout.addWidget(self.sales_trend_chart, 0, 0, 1, 1)
        
        # 商品销售排行榜
        self.product_rank_chart = self.create_product_rank_chart()
        self.product_rank_chart.setMinimumSize(300, 300)
        chart_layout.addWidget(self.product_rank_chart, 0, 1, 1, 1)
        
        # 销售渠道分布
        self.channel_distribution_chart = self.create_channel_distribution_chart()
        self.channel_distribution_chart.setMinimumSize(400, 300)
        chart_layout.addWidget(self.channel_distribution_chart, 1, 0, 1, 1)
        
        # 客户类型分布
        self.customer_type_chart = self.create_customer_type_chart()
        self.customer_type_chart.setMinimumSize(300, 300)
        chart_layout.addWidget(self.customer_type_chart, 1, 1, 1, 1)
        
        main_layout.addWidget(chart_container)
        
        # 库存预警
        self.stock_warning_widget = self.create_stock_warning_widget()
        main_layout.addWidget(self.stock_warning_widget)
        
        # 设置滚动区域内容
        scroll_area.setWidget(content_widget)
        
        # 设置主布局
        root_layout = QVBoxLayout(self)
        root_layout.setContentsMargins(0, 0, 0, 0)
        root_layout.addWidget(scroll_area)
        
        # 添加页面加载动画
        self.add_entrance_animations()
    
    def create_stat_card(self, title, value, color):
        """创建统计卡片"""
        widget = QFrame()
        widget.setStyleSheet(f"""
            QFrame {{
                background-color: {color};
                border: 1px solid {color};
                border-radius: 16px;
                padding: 15px 20px;
                box-shadow: 0 2px 8px rgba(0, 0, 0, 0.15);
                transition: all 0.3s ease;
            }}
            QFrame:hover {{
                box-shadow: 0 6px 20px rgba(0, 0, 0, 0.2);
                transform: translateY(-2px);
            }}
        """)
        
        layout = QVBoxLayout(widget)
        layout.setAlignment(Qt.AlignCenter)
        layout.setSpacing(5)
        layout.setContentsMargins(0, 0, 0, 0)
        
        title_label = QLabel(title)
        title_label.setStyleSheet(".stat_label { font-size: 12px; color: white; font-weight: 500; line-height: 1.2; }")
        title_label.setWordWrap(True)
        title_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(title_label)
        
        value_label = QLabel(value)
        value_label.setStyleSheet(".stat_value { font-size: 24px; font-weight: bold; color: white; line-height: 1.1; }")
        value_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(value_label)
        
        # 添加装饰条
        decorator = QFrame()
        decorator.setFixedHeight(2)
        decorator.setStyleSheet("background: linear-gradient(90deg, rgba(255, 255, 255, 0.8) 0%, rgba(255, 255, 255, 0.5) 100%); border-radius: 1px;")
        layout.addWidget(decorator)
        
        return widget
    
    def create_sales_trend_chart(self):
        """创建销售趋势图"""
        group_box = QGroupBox("销售趋势")
        layout = QVBoxLayout(group_box)
        
        # 创建折线图
        self.sales_trend_canvas = LineChartCanvas(self, width=8, height=4)
        layout.addWidget(self.sales_trend_canvas)
        
        # 初始化图表数据
        today = datetime.now()
        dates = [(today - timedelta(days=i)).strftime("%Y-%m-%d") for i in range(6, -1, -1)]
        values = [0] * 7
        self.sales_trend_canvas.draw_chart(dates, values, title="近7天销售趋势")
        
        return group_box
    
    def create_product_rank_chart(self):
        """创建商品销售排行榜"""
        group_box = QGroupBox("商品销售排行")
        layout = QVBoxLayout(group_box)
        
        # 创建柱形图
        self.product_rank_canvas = BarChartCanvas(self, width=6, height=4)
        layout.addWidget(self.product_rank_canvas)
        
        # 初始化图表数据
        labels = [f"商品{i+1}" for i in range(5)]
        values = [0] * 5
        self.product_rank_canvas.draw_chart(labels, values, title="Top 5 销售商品")
        
        return group_box
    
    def create_channel_distribution_chart(self):
        """创建销售渠道分布图"""
        group_box = QGroupBox("销售渠道分布")
        layout = QVBoxLayout(group_box)
        
        # 创建饼图
        self.channel_distribution_canvas = PieChartCanvas(self, width=6, height=4)
        layout.addWidget(self.channel_distribution_canvas)
        
        # 初始化图表数据
        labels = ["线上销售", "线下门店", "电话销售", "微信销售"]
        values = [0] * 4
        self.channel_distribution_canvas.draw_chart(labels, values, title="销售渠道占比")
        
        return group_box
    
    def create_customer_type_chart(self):
        """创建客户类型分布图"""
        group_box = QGroupBox("客户类型分布")
        layout = QVBoxLayout(group_box)
        
        # 创建饼图
        self.customer_type_canvas = PieChartCanvas(self, width=6, height=4)
        layout.addWidget(self.customer_type_canvas)
        
        # 初始化图表数据
        labels = ["个人客户", "企业客户", "经销商", "代理商"]
        values = [0] * 4
        self.customer_type_canvas.draw_chart(labels, values, title="客户类型占比")
        
        return group_box
    
    def create_stock_warning_widget(self):
        """创建库存预警组件"""
        group_box = QGroupBox("库存预警")
        layout = QVBoxLayout(group_box)
        
        # 暂时用标签代替，后续可以实现更复杂的列表
        warning_label = QLabel("暂无库存预警信息")
        warning_label.setAlignment(Qt.AlignCenter)
        warning_label.setStyleSheet("color: #94a3b8; font-size: 14px;")
        layout.addWidget(warning_label)
        
        return group_box
    
    def refresh_data(self):
        """刷新数据"""
        # 获取今日销售额
        today = datetime.now().strftime("%Y-%m-%d")
        today_sales_query = """
            SELECT SUM(actual_amount) FROM sales_orders 
            WHERE order_date = ? AND payment_status = '已付款'
        """
        today_sales = self.db_manager.execute_query(today_sales_query, (today,))[0][0] or 0
        
        # 获取本月销售额
        month_start = datetime.now().strftime("%Y-%m-01")
        month_sales_query = """
            SELECT SUM(actual_amount) FROM sales_orders 
            WHERE order_date >= ? AND payment_status = '已付款'
        """
        month_sales = self.db_manager.execute_query(month_sales_query, (month_start,))[0][0] or 0
        
        # 获取总订单数
        total_orders_query = "SELECT COUNT(*) FROM sales_orders"
        total_orders = self.db_manager.execute_query(total_orders_query)[0][0]
        
        # 获取客户总数
        total_customers_query = "SELECT COUNT(*) FROM customers WHERE status = 1"
        total_customers = self.db_manager.execute_query(total_customers_query)[0][0]
        
        # 更新统计卡片
        self.update_stat_card(self.today_sales_widget, f"¥{today_sales:.2f}")
        self.update_stat_card(self.month_sales_widget, f"¥{month_sales:.2f}")
        self.update_stat_card(self.total_orders_widget, str(total_orders))
        self.update_stat_card(self.total_customers_widget, str(total_customers))
        
        # 刷新销售趋势图
        self.refresh_sales_trend_chart()
        
        # 刷新商品销售排行榜
        self.refresh_product_rank_chart()
        
        # 刷新销售渠道分布图
        self.refresh_channel_distribution_chart()
        
        # 刷新客户类型分布图
        self.refresh_customer_type_chart()
    
    def refresh_sales_trend_chart(self):
        """刷新销售趋势图"""
        # 获取近7天的销售数据
        today = datetime.now()
        dates = []
        values = []
        
        for i in range(6, -1, -1):
            date = (today - timedelta(days=i)).strftime("%Y-%m-%d")
            dates.append(date)
            
            # 查询当天销售额
            sales_query = """
                SELECT SUM(actual_amount) FROM sales_orders 
                WHERE order_date = ? AND payment_status = '已付款'
            """
            sales = self.db_manager.execute_query(sales_query, (date,))[0][0] or 0
            values.append(sales)
        
        # 更新图表
        self.sales_trend_canvas.draw_chart(dates, values, title="近7天销售趋势")
    
    def refresh_product_rank_chart(self):
        """刷新商品销售排行榜"""
        # 查询销售排行前5的商品
        rank_query = """
            SELECT p.name, SUM(sod.quantity) as total_quantity
            FROM sales_order_details sod
            LEFT JOIN products p ON sod.product_id = p.id
            GROUP BY sod.product_id
            ORDER BY total_quantity DESC
            LIMIT 5
        """
        rank_data = self.db_manager.execute_query(rank_query)
        
        # 准备图表数据
        labels = []
        values = []
        
        if rank_data:
            for product_name, quantity in rank_data:
                labels.append(product_name)
                values.append(quantity)
        else:
            # 如果没有数据，使用默认值
            labels = [f"商品{i+1}" for i in range(5)]
            values = [0] * 5
        
        # 更新图表
        self.product_rank_canvas.draw_chart(labels, values, title="Top 5 销售商品")
    
    def refresh_channel_distribution_chart(self):
        """刷新销售渠道分布图"""
        # 模拟渠道销售数据
        # 实际项目中应该从数据库获取
        channels = ["线上销售", "线下门店", "电话销售", "微信销售"]
        values = [0] * 4
        
        # 更新图表
        self.channel_distribution_canvas.draw_chart(channels, values, title="销售渠道占比")
    
    def refresh_customer_type_chart(self):
        """刷新客户类型分布图"""
        # 查询客户类型分布
        type_query = """
            SELECT level, COUNT(*) as count
            FROM customers
            WHERE status = 1
            GROUP BY level
        """
        type_data = self.db_manager.execute_query(type_query)
        
        # 准备图表数据
        labels = []
        values = []
        
        if type_data:
            for customer_type, count in type_data:
                labels.append(customer_type)
                values.append(count)
        else:
            # 如果没有数据，使用默认值
            labels = ["个人客户", "企业客户", "经销商", "代理商"]
            values = [0] * 4
        
        # 更新图表
        self.customer_type_canvas.draw_chart(labels, values, title="客户类型占比")
    
    def add_entrance_animations(self):
        """添加页面入场动画"""
        # 为统计卡片添加淡入上移动画
        stat_cards = [
            self.today_sales_widget,
            self.month_sales_widget,
            self.total_orders_widget,
            self.total_customers_widget
        ]
        
        # 为图表容器添加淡入动画
        chart_containers = [
            self.sales_trend_chart,
            self.product_rank_chart,
            self.channel_distribution_chart,
            self.customer_type_chart,
            self.stock_warning_widget
        ]
        
        # 初始化所有元素为透明和上移状态
        for i, card in enumerate(stat_cards):
            card.setStyleSheet(card.styleSheet() + " opacity: 0; transform: translateY(20px);")
            
        for i, container in enumerate(chart_containers):
            container.setStyleSheet(container.styleSheet() + " opacity: 0;")
        
        # 使用定时器依次显示元素，创建错落有致的入场效果
        def animate_element(element, delay, is_card=True):
            # 移除初始动画样式
            style = element.styleSheet().replace(" opacity: 0;", "").replace(" transform: translateY(20px);", "")
            element.setStyleSheet(style)
            
            # 创建动画
            if is_card:
                # 为卡片添加淡入和上移动画
                opacity_anim = QPropertyAnimation(element, b"windowOpacity")
                opacity_anim.setDuration(800)
                opacity_anim.setStartValue(0.0)
                opacity_anim.setEndValue(1.0)
                opacity_anim.setEasingCurve(QEasingCurve.OutCubic)
                
                # 注意：PyQt5中不支持直接对transform进行动画，这里使用样式表过渡
                element.setStyleSheet(style + " opacity: 1; transform: translateY(0); transition: opacity 0.8s cubic-bezier(0.4, 0, 0.2, 1), transform 0.8s cubic-bezier(0.4, 0, 0.2, 1);")
            else:
                # 为图表容器添加淡入动画
                element.setStyleSheet(style + " opacity: 1; transition: opacity 0.8s cubic-bezier(0.4, 0, 0.2, 1);")
        
        # 依次启动动画
        for i, card in enumerate(stat_cards):
            QTimer.singleShot(100 + i * 150, lambda card=card: animate_element(card, 100 + i * 150, is_card=True))
        
        for i, container in enumerate(chart_containers):
            QTimer.singleShot(700 + i * 200, lambda container=container: animate_element(container, 700 + i * 200, is_card=False))
    
    def update_stat_card(self, widget, value):
        """更新统计卡片值，添加动画效果"""
        layout = widget.layout()
        if layout and layout.count() > 1:
            value_label = layout.itemAt(1).widget()
            if isinstance(value_label, QLabel):
                # 保存原有的样式
                original_style = value_label.styleSheet()
                
                # 添加淡入淡出动画
                value_label.setStyleSheet(f"{original_style} opacity: 0; transition: opacity 0.3s ease;")
                
                # 使用定时器来更新文本和恢复透明度
                def update_text():
                    value_label.setText(value)
                    value_label.setStyleSheet(f"{original_style} opacity: 1; transition: opacity 0.3s ease;")
                
                QTimer.singleShot(150, update_text)
    
    def refresh_charts(self):
        """刷新图表数据"""
        # 刷新销售趋势图
        self.refresh_sales_trend_chart()
        
        # 刷新商品销售排行榜
        self.refresh_product_rank_chart()
        
        # 刷新销售渠道分布图
        self.refresh_channel_distribution_chart()
        
        # 刷新客户类型分布图
        self.refresh_customer_type_chart()
        
        # 刷新库存预警
        self.refresh_stock_warning()
    
    def refresh_sales_trend_chart(self):
        """刷新销售趋势图"""
        # 实现销售趋势图数据刷新
        pass
    
    def refresh_product_rank_chart(self):
        """刷新商品销售排行榜"""
        # 实现商品销售排行榜数据刷新
        pass
    
    def refresh_channel_distribution_chart(self):
        """刷新销售渠道分布图"""
        # 实现销售渠道分布图数据刷新
        pass
    
    def refresh_customer_type_chart(self):
        """刷新客户类型分布图"""
        # 实现客户类型分布图数据刷新
        pass
    
    def refresh_stock_warning(self):
        """刷新库存预警"""
        # 实现库存预警数据刷新
        pass
