# -*- coding: utf-8 -*-
"""
日志与平台设置模块数据模型
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from config.database import Base


class OperationLog(Base):
    """操作日志表"""
    __tablename__ = 'log_operation'

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('sys_user.id'), nullable=False, comment='操作人ID')
    username = Column(String(50), nullable=False, comment='操作人账号')
    module = Column(String(50), nullable=False, comment='模块')
    action = Column(String(50), nullable=False, comment='操作：增/删/改')
    method = Column(String(100), nullable=True, comment='方法')
    params_before = Column(Text, nullable=True, comment='操作前数据')
    params_after = Column(Text, nullable=True, comment='操作后数据')
    ip_address = Column(String(50), nullable=True, comment='IP地址')
    result = Column(String(20), nullable=True, comment='结果：成功/失败')
    message = Column(Text, nullable=True, comment='消息')
    create_time = Column(DateTime, default=datetime.now, comment='创建时间')

    # 关系
    user = relationship('User', back_populates='operation_logs')


class DataAccessLog(Base):
    """数据访问日志表"""
    __tablename__ = 'log_access'

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('sys_user.id'), nullable=False, comment='访问人ID')
    username = Column(String(50), nullable=False, comment='访问人账号')
    module = Column(String(50), nullable=False, comment='模块')
    table_name = Column(String(50), nullable=True, comment='表名')
    record_id = Column(Integer, nullable=True, comment='记录ID')
    action = Column(String(50), nullable=False, comment='操作：查看/导出/打印')
    ip_address = Column(String(50), nullable=True, comment='IP地址')
    create_time = Column(DateTime, default=datetime.now, comment='创建时间')

    # 关系
    user = relationship('User')


class SystemConfig(Base):
    """系统配置表"""
    __tablename__ = 'system_config'

    id = Column(Integer, primary_key=True, autoincrement=True)
    config_key = Column(String(100), unique=True, nullable=False, comment='配置键')
    config_value = Column(Text, nullable=True, comment='配置值')
    config_type = Column(String(50), nullable=True, comment='配置类型')
    remark = Column(String(255), nullable=True, comment='备注')
    create_time = Column(DateTime, default=datetime.now, comment='创建时间')
    update_time = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')
