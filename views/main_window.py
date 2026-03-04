# -*- coding: utf-8 -*-
"""
主窗口视图
"""
from PyQt5.QtWidgets import (QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
                             QStackedWidget, QLabel, QSplitter, QFrame)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont
from views.components import TitleBar, MenuButton, SubMenuButton
from views.pages import DashboardPage
from config.settings import MENU_CONFIG, SYSTEM_NAME


class MainWindow(QMainWindow):
    """主窗口"""
    def __init__(self, user_info: dict = None):
        super().__init__()
        self.user_info = user_info or {}
        self.current_menu = None
        self.menu_buttons = {}
        self._init_ui()
        self._setup_timer()

    def _init_ui(self):
        """初始化UI"""
        self.setWindowTitle(SYSTEM_NAME)
        self.setMinimumSize(1200, 800)
        self.setWindowState(Qt.WindowMaximized)

        # 中心部件
        central_widget = QWidget()
        self.setCentralWidget(central_widget)

        # 主布局 - 垂直
        main_layout = QVBoxLayout(central_widget)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)

        # 顶部栏
        self.title_bar = TitleBar()
        self.title_bar.logout_clicked.connect(self.logout)
        main_layout.addWidget(self.title_bar)

        # 主体区域 - 使用分割器
        splitter = QSplitter(Qt.Horizontal)
        splitter.setHandleWidth(1)

        # 左侧菜单
        left_menu = self._create_left_menu()
        splitter.addWidget(left_menu)
        splitter.setStretchFactor(0, 0)
        splitter.setSizes([250])

        # 右侧内容区
        self.content_stack = QStackedWidget()
        self.content_stack.setObjectName("contentWidget")
        
        # 添加仪表盘页面
        self.dashboard_page = DashboardPage()
        self.content_stack.addWidget(self.dashboard_page)
        
        # 占位页面
        placeholder = self._create_placeholder()
        self.content_stack.addWidget(placeholder)
        
        # 默认显示仪表盘
        self.content_stack.setCurrentWidget(self.dashboard_page)
        
        splitter.addWidget(self.content_stack)
        splitter.setStretchFactor(1, 1)

        main_layout.addWidget(splitter)

        # 设置用户信息
        if self.user_info:
            username = self.user_info.get('username', '')
            self.title_bar.set_user_info(username)

    def _create_left_menu(self) -> QWidget:
        """创建左侧菜单"""
        menu_widget = QWidget()
        menu_widget.setObjectName("leftMenu")
        menu_widget.setMinimumWidth(200)
        menu_widget.setMaximumWidth(300)

        layout = QVBoxLayout(menu_widget)
        layout.setContentsMargins(0, 10, 0, 10)
        layout.setSpacing(2)

        # 遍历菜单配置
        for menu_item in MENU_CONFIG:
            if 'children' in menu_item:
                # 有子菜单的父菜单
                parent_btn = MenuButton(f"  {menu_item['title']}")
                parent_btn.setProperty("menu_name", menu_item['name'])
                parent_btn.clicked.connect(lambda checked, m=menu_item['name']: self._toggle_submenu(m))
                layout.addWidget(parent_btn)
                self.menu_buttons[menu_item['name']] = parent_btn

                # 子菜单容器
                submenu_widget = QWidget()
                submenu_widget.setObjectName(f"submenu_{menu_item['name']}")
                submenu_widget.setVisible(False)

                sub_layout = QVBoxLayout(submenu_widget)
                sub_layout.setContentsMargins(0, 0, 0, 0)
                sub_layout.setSpacing(0)

                for child in menu_item['children']:
                    child_btn = SubMenuButton(f"    {child['title']}")
                    child_btn.setProperty("menu_name", child['name'])
                    child_btn.clicked.connect(lambda checked, m=child['name']: self._switch_page(m))
                    sub_layout.addWidget(child_btn)
                    self.menu_buttons[child['name']] = child_btn

                layout.addWidget(submenu_widget)
            else:
                # 无子菜单的菜单项
                btn = MenuButton(f"  {menu_item['title']}")
                btn.setProperty("menu_name", menu_item['name'])
                btn.clicked.connect(lambda checked, m=menu_item['name']: self._switch_page(m))
                layout.addWidget(btn)
                self.menu_buttons[menu_item['name']] = btn

        layout.addStretch()

        return menu_widget

    def _create_placeholder(self) -> QWidget:
        """创建占位页面"""
        widget = QWidget()
        layout = QVBoxLayout(widget)
        layout.setAlignment(Qt.AlignCenter)

        label = QLabel("欢迎使用储能电站后台管理系统")
        label.setFont(QFont("Microsoft YaHei", 18, QFont.Bold))
        label.setStyleSheet("color: #B0B0B0;")
        layout.addWidget(label)

        sub_label = QLabel("请从左侧菜单选择功能模块")
        sub_label.setFont(QFont("Microsoft YaHei", 12))
        sub_label.setStyleSheet("color: #666666;")
        layout.addWidget(sub_label)

        return widget

    def _toggle_submenu(self, menu_name: str):
        """切换子菜单显示"""
        submenu_widget = self.findChild(QWidget, f"submenu_{menu_name}")
        if submenu_widget:
            is_visible = submenu_widget.isVisible()
            submenu_widget.setVisible(not is_visible)

    def _switch_page(self, menu_name: str):
        """切换页面"""
        self.current_menu = menu_name
        print(f"切换到菜单: {menu_name}")
        
        # 页面映射
        page_mapping = {
            'dashboard': self.dashboard_page,
        }
        
        if menu_name in page_mapping:
            self.content_stack.setCurrentWidget(page_mapping[menu_name])
        else:
            # 其他页面显示占位符
            placeholder = self.content_stack.widget(1)
            self.content_stack.setCurrentWidget(placeholder)

        # 更新按钮选中状态
        for name, btn in self.menu_buttons.items():
            if name == menu_name:
                btn.setProperty("selected", True)
                btn.style().unpolish(btn)
                btn.style().polish(btn)
            else:
                btn.setProperty("selected", False)
                btn.style().unpolish(btn)
                btn.style().polish(btn)

    def _setup_timer(self):
        """设置定时器"""
        self.timer = QTimer()
        self.timer.timeout.connect(self._update_time)
        self.timer.start(1000)

    def _update_time(self):
        """更新时间显示"""
        from datetime import datetime
        current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        # 可以添加时间显示到标题栏

    def logout(self):
        """退出登录"""
        from PyQt5.QtWidgets import QMessageBox
        reply = QMessageBox.question(
            self, '确认退出',
            '确定要退出系统吗？',
            QMessageBox.Yes | QMessageBox.No,
            QMessageBox.No
        )
        if reply == QMessageBox.Yes:
            self.close()

    def add_content_page(self, page_name: str, widget: QWidget):
        """添加内容页面"""
        self.content_stack.addWidget(widget)

    def switch_content_page(self, index: int):
        """切换内容页面"""
        self.content_stack.setCurrentIndex(index)
