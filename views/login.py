# -*- coding: utf-8 -*-
"""
登录窗口视图
"""
from PyQt5.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QLabel,
                             QLineEdit, QPushButton, QCheckBox, QMessageBox,
                             QWidget, QFormLayout)
from PyQt5.QtCore import Qt, QTimer
from PyQt5.QtGui import QFont, QPixmap
from config.settings import SYSTEM_NAME, SYSTEM_VERSION
from utils.crypto import verify_password


class LoginWindow(QDialog):
    """登录窗口"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.login_attempts = 0
        self.max_attempts = 5
        self.is_locked = False
        self.lockout_time = 0
        self._init_ui()

    def _init_ui(self):
        """初始化UI"""
        self.setWindowTitle(f"{SYSTEM_NAME} - 登录")
        self.setFixedSize(450, 400)
        self.setWindowFlags(Qt.Dialog | Qt.WindowCloseButtonHint)

        # 主布局
        main_widget = QWidget()
        self.setCentralWidget(main_widget)
        layout = QVBoxLayout(main_widget)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(20)

        # 标题
        title_label = QLabel(SYSTEM_NAME)
        title_label.setFont(QFont("Microsoft YaHei", 20, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("color: #1E88E5;")
        layout.addWidget(title_label)

        # 版本号
        version_label = QLabel(f"版本 {SYSTEM_VERSION}")
        version_label.setFont(QFont("Microsoft YaHei", 10))
        version_label.setAlignment(Qt.AlignCenter)
        version_label.setStyleSheet("color: #666666;")
        layout.addWidget(version_label)

        layout.addSpacing(20)

        # 表单布局
        form_layout = QFormLayout()
        form_layout.setSpacing(15)

        # 账号输入
        self.username_edit = QLineEdit()
        self.username_edit.setPlaceholderText("请输入账号")
        self.username_edit.setMinimumHeight(40)
        self.username_edit.returnPressed.connect(self.handle_login)
        form_layout.addRow("账号:", self.username_edit)

        # 密码输入
        self.password_edit = QLineEdit()
        self.password_edit.setPlaceholderText("请输入密码")
        self.password_edit.setEchoMode(QLineEdit.Password)
        self.password_edit.setMinimumHeight(40)
        self.password_edit.returnPressed.connect(self.handle_login)
        form_layout.addRow("密码:", self.password_edit)

        layout.addLayout(form_layout)

        # 记住密码
        self.remember_checkbox = QCheckBox("记住密码")
        self.remember_checkbox.setStyleSheet("color: #B0B0B0;")
        layout.addWidget(self.remember_checkbox)

        layout.addSpacing(10)

        # 登录按钮
        self.login_btn = QPushButton("登 录")
        self.login_btn.setMinimumHeight(45)
        self.login_btn.setFont(QFont("Microsoft YaHei", 12))
        self.login_btn.clicked.connect(self.handle_login)
        layout.addWidget(self.login_btn)

        # 提示信息
        self.tip_label = QLabel()
        self.tip_label.setAlignment(Qt.AlignCenter)
        self.tip_label.setStyleSheet("color: #F44336; font-size: 12px;")
        self.tip_label.setVisible(False)
        layout.addWidget(self.tip_label)

        layout.addStretch()

        # 版权信息
        copyright_label = QLabel("© 2024 储能电站管理系统")
        copyright_label.setFont(QFont("Microsoft YaHei", 9))
        copyright_label.setAlignment(Qt.AlignCenter)
        copyright_label.setStyleSheet("color: #666666;")
        layout.addWidget(copyright_label)

    def handle_login(self):
        """处理登录"""
        if self.is_locked:
            self.show_locked_message()
            return

        username = self.username_edit.text().strip()
        password = self.password_edit.text()

        if not username:
            self.show_error("请输入账号")
            return

        if not password:
            self.show_error("请输入密码")
            return

        # 验证登录（这里需要调用服务层）
        from services.user_service import UserService
        user_service = UserService()
        result = user_service.login(username, password)

        if result['success']:
            self.login_attempts = 0
            self.accept()
        else:
            self.login_attempts += 1
            if self.login_attempts >= self.max_attempts:
                self.lock_account()
            else:
                remaining = self.max_attempts - self.login_attempts
                self.show_error(f"账号或密码错误，剩余尝试次数: {remaining}")

    def lock_account(self):
        """锁定账户"""
        self.is_locked = True
        self.lockout_time = 30
        self.show_locked_message()

        # 启动倒计时
        self.timer = QTimer()
        self.timer.timeout.connect(self.update_lockout)
        self.timer.start(1000)

    def update_lockout(self):
        """更新锁定时间"""
        self.lockout_time -= 1
        if self.lockout_time <= 0:
            self.timer.stop()
            self.is_locked = False
            self.login_attempts = 0
            self.tip_label.setVisible(False)
            self.login_btn.setEnabled(True)
        else:
            self.show_locked_message()

    def show_locked_message(self):
        """显示锁定消息"""
        self.show_error(f"账号已锁定，请 {self.lockout_time} 秒后重试")
        self.login_btn.setEnabled(False)

    def show_error(self, message: str):
        """显示错误信息"""
        self.tip_label.setText(message)
        self.tip_label.setVisible(True)

    def get_user_info(self) -> dict:
        """获取用户信息"""
        return {
            'username': self.username_edit.text().strip()
        }


class LoginWindowSimple(QDialog):
    """简化版登录窗口（无需数据库）"""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.user_info = None
        self._init_ui()

    def _init_ui(self):
        """初始化UI"""
        self.setWindowTitle(f"{SYSTEM_NAME} - 登录")
        self.setFixedSize(400, 350)
        self.setWindowFlags(Qt.Dialog | Qt.WindowCloseButtonHint)

        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(20)

        # 标题
        title_label = QLabel(SYSTEM_NAME)
        title_label.setFont(QFont("Microsoft YaHei", 18, QFont.Bold))
        title_label.setAlignment(Qt.AlignCenter)
        title_label.setStyleSheet("color: #1E88E5;")
        layout.addWidget(title_label)

        # 版本号
        version_label = QLabel(f"版本 {SYSTEM_VERSION}")
        version_label.setFont(QFont("Microsoft YaHei", 9))
        version_label.setAlignment(Qt.AlignCenter)
        version_label.setStyleSheet("color: #666666;")
        layout.addWidget(version_label)

        layout.addSpacing(30)

        # 账号
        self.username_edit = QLineEdit()
        self.username_edit.setPlaceholderText("请输入账号")
        self.username_edit.setMinimumHeight(40)
        layout.addWidget(self.username_edit)

        # 密码
        self.password_edit = QLineEdit()
        self.password_edit.setPlaceholderText("请输入密码")
        self.password_edit.setEchoMode(QLineEdit.Password)
        self.password_edit.setMinimumHeight(40)
        self.password_edit.returnPressed.connect(self.handle_login)
        layout.addWidget(self.password_edit)

        # 登录按钮
        self.login_btn = QPushButton("登 录")
        self.login_btn.setMinimumHeight(45)
        self.login_btn.setFont(QFont("Microsoft YaHei", 12))
        self.login_btn.clicked.connect(self.handle_login)
        layout.addWidget(self.login_btn)

        # 提示
        self.tip_label = QLabel("默认账号: admin, 密码: admin")
        self.tip_label.setAlignment(Qt.AlignCenter)
        self.tip_label.setStyleSheet("color: #1E88E5; font-size: 11px;")
        layout.addWidget(self.tip_label)

        layout.addStretch()

    def handle_login(self):
        """处理登录"""
        # 检查数据库是否可用
        from config.database import db_available
        
        if not db_available:
            # 数据库不可用，使用离线模式
            username = self.username_edit.text().strip()
            password = self.password_edit.text()
            
            # 离线模式验证 - 演示用
            if username == "admin" and password == "admin":
                self.user_info = {
                    'id': 1,
                    'username': 'admin',
                    'real_name': '管理员',
                    'role_id': 1,
                    'role_name': '超级管理员',
                    'offline_mode': True
                }
                self.accept()
            else:
                QMessageBox.warning(self, "登录失败", "离线模式下账号或密码错误！")
            return
        
        username = self.username_edit.text().strip()
        password = self.password_edit.text()

        # 简单验证 - 演示用
        if username == "admin" and password == "admin":
            self.user_info = {
                'id': 1,
                'username': 'admin',
                'real_name': '管理员',
                'role_id': 1,
                'role_name': '超级管理员'
            }
            self.accept()
        else:
            QMessageBox.warning(self, "登录失败", "账号或密码错误！")

    def get_user_info(self) -> dict:
        """获取用户信息"""
        return self.user_info
