# -*- coding: utf-8 -*-
"""
数据模型包
"""
from models.user import User, Role, Permission, LoginLog
from models.alarm import (
    Alarm, AlarmRecord, AlarmRule, AlarmTemplate,
    WorkOrder, WorkOrderRecord
)
from models.operation import (
    InspectionPlan, InspectionRecord,
    SparePart, SparePartRecord,
    KnowledgeBase
)
from models.strategy import (
    Strategy, StrategyTimeControl, StrategyRule,
    PriceConfig, SafetyConfig
)
from models.log import OperationLog, DataAccessLog, SystemConfig
from models.device import Station, Device

__all__ = [
    # 用户模块
    'User', 'Role', 'Permission', 'LoginLog',
    # 告警与工单
    'Alarm', 'AlarmRecord', 'AlarmRule', 'AlarmTemplate',
    'WorkOrder', 'WorkOrderRecord',
    # 运维管理
    'InspectionPlan', 'InspectionRecord',
    'SparePart', 'SparePartRecord',
    'KnowledgeBase',
    # 策略中心
    'Strategy', 'StrategyTimeControl', 'StrategyRule',
    'PriceConfig', 'SafetyConfig',
    # 日志与配置
    'OperationLog', 'DataAccessLog', 'SystemConfig',
    # 电站设备
    'Station', 'Device'
]
