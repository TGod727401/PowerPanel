# -*- coding: utf-8 -*-
"""
系统配置文件
"""

import os

# 系统名称
SYSTEM_NAME = "储能电站后台管理系统"
SYSTEM_VERSION = "V1.0"

# 登录配置
LOGIN_MAX_ATTEMPTS = 5  # 最大登录失败次数
LOGIN_LOCKOUT_MINUTES = 30  # 锁定时间（分钟）

# 告警配置
ALARM_LEVELS = {
    1: "提示",
    2: "警告",
    3: "严重",
    4: "紧急"
}

ALARM_STATUS = {
    0: "未确认",
    1: "已确认",
    2: "已处理",
    3: "已关闭"
}

# 工单状态
WORK_ORDER_STATUS = {
    0: "待处理",
    1: "处理中",
    2: "已完成",
    3: "已关闭"
}

# 用户状态
USER_STATUS = {
    0: "正常",
    1: "已封号"
}

# 策略类型
STRATEGY_TYPES = {
    1: "峰谷套利",
    2: "需量最优",
    3: "自定义规则",
    4: "安全保护"
}

# 单位配置
UNIT_SYSTEMS = {
    'power': ['kW', 'MW'],
    'voltage': ['V', 'kV'],
    'temperature': ['℃', '℉']
}

# 日志保留天数
LOG_RETENTION_DAYS = 90

# 分页配置
PAGE_SIZE = 20

# 主题配置
THEME_CONFIG = {
    'dark': {
        'primary': '#1E88E5',
        'background': '#1E1E1E',
        'surface': '#2D2D2D',
        'text': '#FFFFFF',
        'text_secondary': '#B0B0B0',
        'border': '#3D3D3D',
        'success': '#4CAF50',
        'warning': '#FFC107',
        'error': '#F44336'
    }
}

# 菜单配置
MENU_CONFIG = [
    {
        'name': 'dashboard',
        'title': '首页',
        'icon': 'dashboard',
        'parent': None
    },
    {
        'name': 'user_management',
        'title': '用户管理',
        'icon': 'people',
        'parent': None,
        'children': [
            {'name': 'login_log', 'title': '登录日志', 'icon': 'login'},
            {'name': 'role_management', 'title': '角色管理', 'icon': 'role'},
            {'name': 'account_management', 'title': '账号管理', 'icon': 'account'}
        ]
    },
    {
        'name': 'alarm_system',
        'title': '告警与工单',
        'icon': 'alarm',
        'parent': None,
        'children': [
            {'name': 'alarm_overview', 'title': '告警概览', 'icon': 'overview'},
            {'name': 'alarm_management', 'title': '告警管理', 'icon': 'alarm'},
            {'name': 'alarm_statistics', 'title': '告警统计', 'icon': 'statistics'},
            {'name': 'alarm_rule', 'title': '告警规则', 'icon': 'rule'}
        ]
    },
    {
        'name': 'operation_maintenance',
        'title': '运维管理',
        'icon': 'maintenance',
        'parent': None,
        'children': [
            {'name': 'work_order', 'title': '工单系统', 'icon': 'work_order'},
            {'name': 'inspection', 'title': '巡检管理', 'icon': 'inspection'},
            {'name': 'spare_parts', 'title': '备品备件', 'icon': 'spare'},
            {'name': 'knowledge_base', 'title': '知识库', 'icon': 'knowledge'}
        ]
    },
    {
        'name': 'strategy_center',
        'title': '策略中心',
        'icon': 'strategy',
        'parent': None,
        'children': [
            {'name': 'safety_strategy', 'title': '基础安全策略', 'icon': 'safety'},
            {'name': 'peak_valley', 'title': '峰谷套利', 'icon': 'peak'},
            {'name': 'demand_optimize', 'title': '需量最优', 'icon': 'demand'},
            {'name': 'custom_rule', 'title': '自定义规则', 'icon': 'custom'}
        ]
    },
    {
        'name': 'platform_settings',
        'title': '平台设置',
        'icon': 'settings',
        'parent': None,
        'children': [
            {'name': 'parameter_settings', 'title': '参数设置', 'icon': 'parameter'},
            {'name': 'operation_log', 'title': '操作日志', 'icon': 'log'},
            {'name': 'data_log', 'title': '数据访问日志', 'icon': 'data_log'}
        ]
    }
]
