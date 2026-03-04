# -*- coding: utf-8 -*-
"""
电站与设备数据模型
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Float, ForeignKey
from sqlalchemy.orm import relationship
from config.database import Base


class Station(Base):
    """电站表"""
    __tablename__ = 'station'

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, comment='电站名称')
    code = Column(String(50), unique=True, nullable=False, comment='电站编码')
    address = Column(String(200), nullable=True, comment='地址')
    capacity = Column(Float, nullable=True, comment='装机容量(kWh)')
    power = Column(Float, nullable=True, comment='额定功率(kW)')
    status = Column(Integer, default=1, comment='状态：0建设 1运行 2停运')
    remark = Column(Text, nullable=True, comment='备注')
    create_time = Column(DateTime, default=datetime.now, comment='创建时间')
    update_time = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    # 关系
    devices = relationship('Device', back_populates='station')
    alarms = relationship('Alarm', back_populates='station')
    work_orders = relationship('WorkOrder', back_populates='station')
    inspection_plans = relationship('InspectionPlan', back_populates='station')
    inspection_records = relationship('InspectionRecord', back_populates='station')
    strategies = relationship('Strategy', back_populates='station')
    price_configs = relationship('PriceConfig', back_populates='station')
    safety_configs = relationship('SafetyConfig', back_populates='station')


class Device(Base):
    """设备表"""
    __tablename__ = 'device'

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, comment='设备名称')
    code = Column(String(50), unique=True, nullable=False, comment='设备编码')
    type = Column(String(50), nullable=False, comment='设备类型：电池/PCS/温控/消防/配电')
    model = Column(String(100), nullable=True, comment='型号')
    manufacturer = Column(String(100), nullable=True, comment='制造商')
    station_id = Column(Integer, ForeignKey('station.id'), nullable=False, comment='所属电站ID')
    status = Column(Integer, default=1, comment='状态：0离线 1在线 2故障')
    install_date = Column(DateTime, nullable=True, comment='安装日期')
    remark = Column(Text, nullable=True, comment='备注')
    create_time = Column(DateTime, default=datetime.now, comment='创建时间')
    update_time = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    # 关系
    station = relationship('Station', back_populates='devices')
    alarms = relationship('Alarm', back_populates='device')
    work_orders = relationship('WorkOrder', back_populates='device')
    alarm_rules = relationship('AlarmRule', back_populates='device')
