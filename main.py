# -*- coding: utf-8 -*-
"""
储能电站后台管理系统
主程序入口
"""
import sys
from PyQt5.QtWidgets import QApplication
from PyQt5.QtCore import Qt
from views.login import LoginWindowSimple
from views.main_window import MainWindow
from config.settings import SYSTEM_NAME


def main():
    """主函数"""
    # 创建应用
    app = QApplication(sys.argv)
    app.setApplicationName(SYSTEM_NAME)
    app.setAttribute(Qt.AA_EnableHighDpiScaling, True)

    # 加载样式
    try:
        with open('resources/style.qss', 'r', encoding='utf-8') as f:
            stylesheet = f.read()
            app.setStyleSheet(stylesheet)
    except FileNotFoundError:
        print("警告: 样式文件未找到，使用默认样式")

    # 显示登录窗口
    login_window = LoginWindowSimple()
    if login_window.exec_() == LoginWindowSimple.Accepted:
        user_info = login_window.get_user_info()
        
        # 显示主窗口
        main_window = MainWindow(user_info)
        main_window.show()
        
        sys.exit(app.exec_())
    else:
        sys.exit(0)


if __name__ == '__main__':
    main()
