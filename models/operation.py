# -*- coding: utf-8 -*-
"""
运维管理模块数据模型
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from config.database import Base


class InspectionPlan(Base):
    """巡检计划表"""
    __tablename__ = 'inspection_plan'

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, comment='计划名称')
    station_id = Column(Integer, ForeignKey('station.id'), nullable=False, comment='电站ID')
    cycle_type = Column(String(20), nullable=False, comment='周期类型：每日/每周/每月/季度/年度')
    cycle_value = Column(Integer, nullable=True, comment='周期值')
    execute_time = Column(String(50), nullable=True, comment='执行时间')
    checklist = Column(Text, nullable=True, comment='巡检清单JSON')
    remark = Column(Text, nullable=True, comment='备注')
    enabled = Column(Boolean, default=True, comment='是否启用')
    create_user_id = Column(Integer, ForeignKey('sys_user.id'), nullable=False, comment='创建人ID')
    create_time = Column(DateTime, default=datetime.now, comment='创建时间')
    update_time = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    # 关系
    station = relationship('Station', back_populates='inspection_plans')
    create_user = relationship('User')
    records = relationship('InspectionRecord', back_populates='plan')


class InspectionRecord(Base):
    """巡检记录表"""
    __tablename__ = 'inspection_record'

    id = Column(Integer, primary_key=True, autoincrement=True)
    plan_id = Column(Integer, ForeignKey('inspection_plan.id'), nullable=True, comment='计划ID')
    station_id = Column(Integer, ForeignKey('station.id'), nullable=False, comment='电站ID')
    inspector_id = Column(Integer, ForeignKey('sys_user.id'), nullable=False, comment='巡检人ID')
    result = Column(String(20), nullable=False, comment='结果：正常/异常')
    content = Column(Text, nullable=True, comment='巡检内容')
    issues = Column(Text, nullable=True, comment='发现问题')
    attachments = Column(Text, nullable=True, comment='附件JSON')
    remark = Column(Text, nullable=True, comment='备注')
    create_time = Column(DateTime, default=datetime.now, comment='巡检时间')

    # 关系
    plan = relationship('InspectionPlan', back_populates='records')
    station = relationship('Station', back_populates='inspection_records')
    inspector = relationship('User')


class SparePart(Base):
    """备品备件表"""
    __tablename__ = 'spare_part'

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False, comment='备件名称')
    model = Column(String(100), nullable=True, comment='型号')
    specification = Column(String(100), nullable=True, comment='规格')
    unit = Column(String(20), nullable=True, comment='单位')
    quantity = Column(Integer, default=0, comment='库存数量')
    min_quantity = Column(Integer, default=0, comment='最小库存')
    location = Column(String(100), nullable=True, comment='存放位置')
    price = Column(Integer, nullable=True, comment='单价(分)')
    supplier = Column(String(100), nullable=True, comment='供应商')
    remark = Column(Text, nullable=True, comment='备注')
    create_time = Column(DateTime, default=datetime.now, comment='创建时间')
    update_time = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    # 关系
    records = relationship('SparePartRecord', back_populates='spare_part')


class SparePartRecord(Base):
    """备品备件记录表"""
    __tablename__ = 'spare_part_record'

    id = Column(Integer, primary_key=True, autoincrement=True)
    spare_part_id = Column(Integer, ForeignKey('spare_part.id'), nullable=False, comment='备件ID')
    type = Column(String(20), nullable=False, comment='类型：入库/领用/采购')
    quantity = Column(Integer, nullable=False, comment='数量')
    price = Column(Integer, nullable=True, comment='单价(分)')
    total_price = Column(Integer, nullable=True, comment='总价(分)')
    operator_id = Column(Integer, ForeignKey('sys_user.id'), nullable=False, comment='操作人ID')
    recipient_id = Column(Integer, ForeignKey('sys_user.id'), nullable=True, comment='领用人ID')
    remark = Column(Text, nullable=True, comment='备注')
    create_time = Column(DateTime, default=datetime.now, comment='创建时间')

    # 关系
    spare_part = relationship('SparePart', back_populates='records')
    operator = relationship('User', foreign_keys=[operator_id])
    recipient = relationship('User', foreign_keys=[recipient_id])


class KnowledgeBase(Base):
    """知识库表"""
    __tablename__ = 'knowledge_base'

    id = Column(Integer, primary_key=True, autoincrement=True)
    title = Column(String(200), nullable=False, comment='标题')
    category = Column(String(50), nullable=False, comment='分类：常见问题/设备手册/解决方案')
    content = Column(Text, nullable=False, comment='内容')
    attachments = Column(Text, nullable=True, comment='附件JSON')
    author_id = Column(Integer, ForeignKey('sys_user.id'), nullable=False, comment='作者ID')
    view_count = Column(Integer, default=0, comment='浏览次数')
    create_time = Column(DateTime, default=datetime.now, comment='创建时间')
    update_time = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    # 关系
    author = relationship('User')
