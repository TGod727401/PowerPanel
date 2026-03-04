# -*- coding: utf-8 -*-
"""
首页 - 仪表盘
"""
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QFrame)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from views.components import CardWidget, StatCard


class DashboardPage(QWidget):
    """仪表盘页面"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self._init_ui()

    def _init_ui(self):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(20, 20, 20, 20)
        layout.setSpacing(20)

        # 标题
        title = QLabel("系统概览")
        title.setFont(QFont("Microsoft YaHei", 18, QFont.Bold))
        title.setStyleSheet("color: #FFFFFF;")
        layout.addWidget(title)

        # 统计卡片行
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(15)

        # 电站总数
        station_card = StatCard("电站总数", "5", "个")
        station_card.setMinimumHeight(100)
        stats_layout.addWidget(station_card)

        # 设备总数
        device_card = StatCard("设备总数", "128", "台")
        device_card.setMinimumHeight(100)
        stats_layout.addWidget(device_card)

        # 告警总数
        alarm_card = StatCard("告警总数", "12", "条")
        alarm_card.setMinimumHeight(100)
        stats_layout.addWidget(alarm_card)

        # 工单总数
        order_card = StatCard("工单总数", "8", "条")
        order_card.setMinimumHeight(100)
        stats_layout.addWidget(order_card)

        layout.addLayout(stats_layout)

        # 第二行统计
        stats_layout2 = QHBoxLayout()
        stats_layout2.setSpacing(15)

        # 电池总容量
        capacity_card = StatCard("电池总容量", "1250", "kWh")
        capacity_card.setMinimumHeight(100)
        stats_layout2.addWidget(capacity_card)

        # 今日充电量
        charge_card = StatCard("今日充电量", "325", "kWh")
        charge_card.setMinimumHeight(100)
        stats_layout2.addWidget(charge_card)

        # 今日放电量
        discharge_card = StatCard("今日放电量", "280", "kWh")
        discharge_card.setMinimumHeight(100)
        stats_layout2.addWidget(discharge_card)

        # 运行策略数
        strategy_card = StatCard("运行策略数", "15", "个")
        strategy_card.setMinimumHeight(100)
        stats_layout2.addWidget(strategy_card)

        layout.addLayout(stats_layout2)

        # 告警提示卡片
        alarm_tip_card = CardWidget("紧急告警")
        alarm_tip_card.setMinimumHeight(150)

        alarm_content = QLabel("暂无紧急告警")
        alarm_content.setFont(QFont("Microsoft YaHei", 12))
        alarm_content.setStyleSheet("color: #4CAF50;")
        alarm_tip_card.content_layout.addWidget(alarm_content)

        layout.addWidget(alarm_tip_card)

        layout.addStretch()
