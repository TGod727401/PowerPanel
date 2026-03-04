# -*- coding: utf-8 -*-
"""
策略中心模块数据模型
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, Float
from sqlalchemy.orm import relationship
from config.database import Base


class Strategy(Base):
    """策略表"""
    __tablename__ = 'strategy'

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, comment='策略名称')
    type = Column(Integer, nullable=False, comment='类型：1峰谷套利 2需量最优 3自定义规则 4安全保护')
    station_id = Column(Integer, ForeignKey('station.id'), nullable=True, comment='所属项目/电站ID')
    priority = Column(Integer, default=5, comment='优先级1-10')
    enabled = Column(Boolean, default=True, comment='是否启用')
    allow_override = Column(Boolean, default=True, comment='是否允许人工覆盖')
    remark = Column(Text, nullable=True, comment='备注')
    create_user_id = Column(Integer, ForeignKey('sys_user.id'), nullable=False, comment='创建人ID')
    create_time = Column(DateTime, default=datetime.now, comment='创建时间')
    update_time = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    # 关系
    station = relationship('Station', back_populates='strategies')
    create_user = relationship('User')
    rules = relationship('StrategyRule', back_populates='strategy')
    time_controls = relationship('StrategyTimeControl', back_populates='strategy')


class StrategyTimeControl(Base):
    """策略时间控制表"""
    __tablename__ = 'strategy_time_control'

    id = Column(Integer, primary_key=True, autoincrement=True)
    strategy_id = Column(Integer, ForeignKey('strategy.id'), nullable=False, comment='策略ID')
    name = Column(String(100), nullable=False, comment='时间段名称')
    start_time = Column(String(10), nullable=False, comment='开始时间 HH:MM')
    end_time = Column(String(10), nullable=False, comment='结束时间 HH:MM')
    weekdays = Column(String(50), nullable=True, comment='星期几：1,2,3,4,5,6,0')
    is_forbidden = Column(Boolean, default=False, comment='是否禁止运行')
    enabled = Column(Boolean, default=True, comment='是否启用')
    create_time = Column(DateTime, default=datetime.now, comment='创建时间')

    # 关系
    strategy = relationship('Strategy', back_populates='time_controls')


class StrategyRule(Base):
    """策略规则表"""
    __tablename__ = 'strategy_rule'

    id = Column(Integer, primary_key=True, autoincrement=True)
    strategy_id = Column(Integer, ForeignKey('strategy.id'), nullable=False, comment='策略ID')
    rule_type = Column(String(50), nullable=False, comment='规则类型：charge/discharge/demand/safety')
    name = Column(String(100), nullable=False, comment='规则名称')
    condition = Column(Text, nullable=True, comment='触发条件JSON')
    action = Column(Text, nullable=True, comment='执行动作JSON')
    enabled = Column(Boolean, default=True, comment='是否启用')
    priority = Column(Integer, default=5, comment='优先级')
    create_time = Column(DateTime, default=datetime.now, comment='创建时间')
    update_time = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    # 关系
    strategy = relationship('Strategy', back_populates='rules')


class PriceConfig(Base):
    """电价配置表"""
    __tablename__ = 'price_config'

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, comment='模板名称')
    station_id = Column(Integer, ForeignKey('station.id'), nullable=True, comment='电站ID')
    peak_price = Column(Integer, nullable=True, comment='尖峰电价(分/kWh)')
    normal_price = Column(Integer, nullable=True, comment='平段电价(分/kWh)')
    valley_price = Column(Integer, nullable=True, comment='谷段电价(分/kWh)')
    time_segments = Column(Text, nullable=True, comment='时间段配置JSON')
    remark = Column(Text, nullable=True, comment='备注')
    create_user_id = Column(Integer, ForeignKey('sys_user.id'), nullable=False, comment='创建人ID')
    create_time = Column(DateTime, default=datetime.now, comment='创建时间')
    update_time = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    # 关系
    station = relationship('Station', back_populates='price_configs')
    create_user = relationship('User')


class SafetyConfig(Base):
    """安全策略配置表"""
    __tablename__ = 'safety_config'

    id = Column(Integer, primary_key=True, autoincrement=True)
    station_id = Column(Integer, ForeignKey('station.id'), nullable=True, comment='电站ID')
    name = Column(String(100), nullable=False, comment='配置名称')
    config_type = Column(String(50), nullable=False, comment='配置类型')
    threshold = Column(Float, nullable=True, comment='阈值')
    action = Column(String(50), nullable=True, comment='动作')
    enabled = Column(Boolean, default=True, comment='是否启用')
    create_user_id = Column(Integer, ForeignKey('sys_user.id'), nullable=False, comment='创建人ID')
    create_time = Column(DateTime, default=datetime.now, comment='创建时间')
    update_time = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    # 关系
    station = relationship('Station', back_populates='safety_configs')
    create_user = relationship('User')
