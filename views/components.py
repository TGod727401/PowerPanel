# -*- coding: utf-8 -*-
"""
基础UI组件
"""
from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                             QPushButton, QFrame, QGridLayout)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont, QIcon


class CardWidget(QFrame):
    """卡片组件"""
    def __init__(self, title: str = "", parent=None):
        super().__init__(parent)
        self.setObjectName("cardWidget")
        self._setup_ui(title)

    def _setup_ui(self, title: str):
        layout = QVBoxLayout(self)
        layout.setContentsMargins(15, 15, 15, 15)

        if title:
            title_label = QLabel(title)
            title_label.setObjectName("cardTitle")
            title_label.setFont(QFont("Microsoft YaHei", 10, QFont.Bold))
            layout.addWidget(title_label)

        self.content_layout = QVBoxLayout()
        self.content_layout.setSpacing(10)
        layout.addLayout(self.content_layout)

        layout.addStretch()


class StatCard(CardWidget):
    """统计卡片组件"""
    def __init__(self, title: str, value: str = "0", unit: str = "", icon: str = "", parent=None):
        super().__init__(title, parent)
        self._unit = unit
        self._icon = icon
        self.setMinimumHeight(100)
        self._setup_stat_ui(value, unit, icon)

    def _setup_stat_ui(self, value: str, unit: str, icon: str):
        # 清除之前的布局内容
        while self.content_layout.count():
            item = self.content_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()

        main_layout = QHBoxLayout()
        main_layout.setSpacing(15)

        # 左侧标题和值
        left_layout = QVBoxLayout()
        left_layout.setSpacing(5)

        title_label = QLabel(self.title if hasattr(self, 'title') else "")
        title_label.setObjectName("cardTitle")
        title_label.setFont(QFont("Microsoft YaHei", 10))
        left_layout.addWidget(title_label)

        value_layout = QHBoxLayout()
        value_layout.setSpacing(5)

        value_label = QLabel(value)
        value_label.setObjectName("cardValue")
        value_label.setFont(QFont("Microsoft YaHei", 24, QFont.Bold))
        value_layout.addWidget(value_label)

        if unit:
            unit_label = QLabel(unit)
            unit_label.setObjectName("cardUnit")
            unit_label.setFont(QFont("Microsoft YaHei", 12))
            value_layout.addWidget(unit_label)

        value_layout.addStretch()
        left_layout.addLayout(value_layout)

        main_layout.addLayout(left_layout)
        main_layout.addStretch()

        self.content_layout.addLayout(main_layout)

    def setValue(self, value: str):
        """设置值"""
        self._setup_stat_ui(value, self._unit, self._icon)


class TitleBar(QWidget):
    """自定义标题栏"""
    logout_clicked = pyqtSignal()

    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("topBar")
        self.setMinimumHeight(50)
        self._setup_ui()

    def _setup_ui(self):
        layout = QHBoxLayout(self)
        layout.setContentsMargins(20, 0, 20, 0)

        # 左侧系统标题
        self.title_label = QLabel("储能电站后台管理系统")
        self.title_label.setObjectName("systemTitle")
        self.title_label.setFont(QFont("Microsoft YaHei", 14, QFont.Bold))
        layout.addWidget(self.title_label)

        layout.addStretch()

        # 右侧用户信息
        self.user_label = QLabel()
        self.user_label.setObjectName("userLabel")
        layout.addWidget(self.user_label)

        # 退出按钮
        self.logout_btn = QPushButton("退出")
        self.logout_btn.setObjectName("dangerButton")
        self.logout_btn.setFixedWidth(80)
        self.logout_btn.clicked.connect(self.logout_clicked.emit)
        layout.addWidget(self.logout_btn)

    def set_user_info(self, username: str):
        """设置用户信息"""
        self.user_label.setText(f"当前用户: {username}")


class MenuButton(QPushButton):
    """菜单按钮"""
    def __init__(self, text: str, parent=None):
        super().__init__(text, parent)
        self.setObjectName("menuButton")
        self.setMinimumHeight(40)
        self.setCursor(Qt.PointingHandCursor)


class SubMenuButton(QPushButton):
    """子菜单按钮"""
    def __init__(self, text: str, parent=None):
        super().__init__(text, parent)
        self.setObjectName("subMenuButton")
        self.setMinimumHeight(36)
        self.setCursor(Qt.PointingHandCursor)


class IconButton(QPushButton):
    """图标按钮"""
    def __init__(self, icon: str = "", text: str = "", parent=None):
        super().__init__(text, parent)
        self.setCursor(Qt.PointingHandRadiusCursor)
        if icon:
            self.setIcon(QIcon(icon))
