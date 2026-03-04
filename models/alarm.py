# -*- coding: utf-8 -*-
"""
告警与工单模块数据模型
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey, Float
from sqlalchemy.orm import relationship
from config.database import Base


class Alarm(Base):
    """告警表"""
    __tablename__ = 'alarm'

    id = Column(Integer, primary_key=True, autoincrement=True)
    alarm_code = Column(String(50), unique=True, nullable=False, comment='告警编码')
    station_id = Column(Integer, ForeignKey('station.id'), nullable=True, comment='电站ID')
    device_id = Column(Integer, ForeignKey('device.id'), nullable=True, comment='设备ID')
    alarm_type = Column(String(50), nullable=False, comment='告警类型')
    alarm_level = Column(Integer, nullable=False, comment='告警等级：1提示 2警告 3严重 4紧急')
    title = Column(String(200), nullable=False, comment='告警标题')
    content = Column(Text, nullable=True, comment='告警内容')
    params_snapshot = Column(Text, nullable=True, comment='参数快照JSON')
    status = Column(Integer, default=0, comment='状态：0未确认 1已确认 2已处理 3已关闭')
    confirm_time = Column(DateTime, nullable=True, comment='确认时间')
    confirm_user_id = Column(Integer, ForeignKey('sys_user.id'), nullable=True, comment='确认人ID')
    process_time = Column(DateTime, nullable=True, comment='处理时间')
    process_user_id = Column(Integer, ForeignKey('sys_user.id'), nullable=True, comment='处理人ID')
    close_time = Column(DateTime, nullable=True, comment='关闭时间')
    close_user_id = Column(Integer, ForeignKey('sys_user.id'), nullable=True, comment='关闭人ID')
    create_time = Column(DateTime, default=datetime.now, comment='创建时间')

    # 关系
    station = relationship('Station', back_populates='alarms')
    device = relationship('Device', back_populates='alarms')
    confirm_user = relationship('User', foreign_keys=[confirm_user_id])
    process_user = relationship('User', foreign_keys=[process_user_id])
    close_user = relationship('User', foreign_keys=[close_user_id])
    records = relationship('AlarmRecord', back_populates='alarm')


class AlarmRecord(Base):
    """告警处理记录表"""
    __tablename__ = 'alarm_record'

    id = Column(Integer, primary_key=True, autoincrement=True)
    alarm_id = Column(Integer, ForeignKey('alarm.id'), nullable=False, comment='告警ID')
    user_id = Column(Integer, ForeignKey('sys_user.id'), nullable=False, comment='操作人ID')
    action = Column(String(50), nullable=False, comment='操作：确认/处理/关闭')
    content = Column(Text, nullable=True, comment='处理内容')
    create_time = Column(DateTime, default=datetime.now, comment='创建时间')

    # 关系
    alarm = relationship('Alarm', back_populates='records')
    user = relationship('User')


class AlarmRule(Base):
    """告警规则表"""
    __tablename__ = 'alarm_rule'

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, comment='规则名称')
    device_type = Column(String(50), nullable=True, comment='设备类型')
    device_id = Column(Integer, ForeignKey('device.id'), nullable=True, comment='设备ID')
    alarm_type = Column(String(50), nullable=False, comment='告警类型')
    alarm_level = Column(Integer, nullable=False, comment='告警等级')
    condition = Column(Text, nullable=True, comment='触发条件JSON')
    sound_enabled = Column(Boolean, default=True, comment='声音提醒')
    push_enabled = Column(Boolean, default=True, comment='系统推送')
    device_cutoff = Column(Boolean, default=False, comment='切断设备')
    linkage_devices = Column(Text, nullable=True, comment='联动设备JSON')
    template_id = Column(Integer, ForeignKey('alarm_template.id'), nullable=True, comment='模板ID')
    enabled = Column(Boolean, default=True, comment='是否启用')
    create_time = Column(DateTime, default=datetime.now, comment='创建时间')
    update_time = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    # 关系
    device = relationship('Device', back_populates='alarm_rules')


class AlarmTemplate(Base):
    """告警规则模板表"""
    __tablename__ = 'alarm_template'

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, comment='模板名称')
    description = Column(Text, nullable=True, comment='描述')
    content = Column(Text, nullable=False, comment='模板内容JSON')
    create_time = Column(DateTime, default=datetime.now, comment='创建时间')
    update_time = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')


class WorkOrder(Base):
    """工单表"""
    __tablename__ = 'work_order'

    id = Column(Integer, primary_key=True, autoincrement=True)
    order_no = Column(String(50), unique=True, nullable=False, comment='工单编号')
    title = Column(String(200), nullable=False, comment='工单标题')
    content = Column(Text, nullable=True, comment='工单内容')
    type = Column(String(50), nullable=False, comment='工单类型：巡检/维修/保养/其他')
    priority = Column(Integer, default=2, comment='优先级：1低 2中 3高 4紧急')
    status = Column(Integer, default=0, comment='状态：0待处理 1处理中 2已完成 3已关闭')
    source = Column(String(50), nullable=True, comment='来源：手动/告警自动创建')
    alarm_id = Column(Integer, ForeignKey('alarm.id'), nullable=True, comment='关联告警ID')
    station_id = Column(Integer, ForeignKey('station.id'), nullable=True, comment='电站ID')
    device_id = Column(Integer, ForeignKey('device.id'), nullable=True, comment='设备ID')
    assigned_user_id = Column(Integer, ForeignKey('sys_user.id'), nullable=True, comment='指派人ID')
    handle_user_id = Column(Integer, ForeignKey('sys_user.id'), nullable=True, comment='处理人ID')
    attachments = Column(Text, nullable=True, comment='附件JSON')
    create_user_id = Column(Integer, ForeignKey('sys_user.id'), nullable=False, comment='创建人ID')
    assign_time = Column(DateTime, nullable=True, comment='分配时间')
    handle_start_time = Column(DateTime, nullable=True, comment='处理开始时间')
    handle_end_time = Column(DateTime, nullable=True, comment='处理完成时间')
    close_time = Column(DateTime, nullable=True, comment='关闭时间')
    create_time = Column(DateTime, default=datetime.now, comment='创建时间')
    update_time = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    # 关系
    alarm = relationship('Alarm')
    station = relationship('Station', back_populates='work_orders')
    device = relationship('Device', back_populates='work_orders')
    assigned_user = relationship('User', foreign_keys=[assigned_user_id])
    handle_user = relationship('User', foreign_keys=[handle_user_id])
    create_user = relationship('User', foreign_keys=[create_user_id])
    records = relationship('WorkOrderRecord', back_populates='work_order')


class WorkOrderRecord(Base):
    """工单处理记录表"""
    __tablename__ = 'work_order_record'

    id = Column(Integer, primary_key=True, autoincrement=True)
    work_order_id = Column(Integer, ForeignKey('work_order.id'), nullable=False, comment='工单ID')
    user_id = Column(Integer, ForeignKey('sys_user.id'), nullable=False, comment='操作人ID')
    action = Column(String(50), nullable=False, comment='操作：创建/分配/处理/关闭')
    content = Column(Text, nullable=True, comment='处理内容')
    attachment = Column(String(255), nullable=True, comment='附件')
    create_time = Column(DateTime, default=datetime.now, comment='创建时间')

    # 关系
    work_order = relationship('WorkOrder', back_populates='records')
    user = relationship('User')
