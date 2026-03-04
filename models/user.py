# -*- coding: utf-8 -*-
"""
用户管理模块数据模型
"""
from datetime import datetime
from sqlalchemy import Column, Integer, String, Text, DateTime, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from config.database import Base


class User(Base):
    """用户表"""
    __tablename__ = 'sys_user'

    id = Column(Integer, primary_key=True, autoincrement=True)
    username = Column(String(50), unique=True, nullable=False, comment='账号')
    password = Column(String(255), nullable=False, comment='密码')
    password_salt = Column(String(64), nullable=True, comment='密码盐')
    real_name = Column(String(50), nullable=True, comment='姓名')
    phone = Column(String(20), nullable=True, comment='手机号')
    role_id = Column(Integer, ForeignKey('sys_role.id'), nullable=True, comment='角色ID')
    status = Column(Integer, default=0, comment='状态：0正常 1封号')
    remark = Column(Text, nullable=True, comment='备注')
    create_time = Column(DateTime, default=datetime.now, comment='创建时间')
    update_time = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')
    last_login_time = Column(DateTime, nullable=True, comment='最后登录时间')

    # 关系
    role = relationship('Role', back_populates='users')
    login_logs = relationship('LoginLog', back_populates='user')
    operation_logs = relationship('OperationLog', back_populates='user')


class Role(Base):
    """角色表"""
    __tablename__ = 'sys_role'

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(50), unique=True, nullable=False, comment='角色名称')
    description = Column(String(255), nullable=True, comment='权限描述')
    permissions = Column(Text, nullable=True, comment='权限JSON')
    create_time = Column(DateTime, default=datetime.now, comment='创建时间')
    update_time = Column(DateTime, default=datetime.now, onupdate=datetime.now, comment='更新时间')

    # 关系
    users = relationship('User', back_populates='role')
    permissions_rel = relationship('Permission', back_populates='role')


class Permission(Base):
    """权限表"""
    __tablename__ = 'sys_permission'

    id = Column(Integer, primary_key=True, autoincrement=True)
    role_id = Column(Integer, ForeignKey('sys_role.id'), nullable=False, comment='角色ID')
    menu_code = Column(String(50), nullable=False, comment='菜单编码')
    data_scope = Column(String(255), nullable=True, comment='数据范围JSON')
    create_time = Column(DateTime, default=datetime.now, comment='创建时间')

    # 关系
    role = relationship('Role', back_populates='permissions_rel')


class LoginLog(Base):
    """登录日志表"""
    __tablename__ = 'sys_login_log'

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('sys_user.id'), nullable=True, comment='用户ID')
    username = Column(String(50), nullable=False, comment='账号')
    ip_address = Column(String(50), nullable=True, comment='IP地址')
    location = Column(String(100), nullable=True, comment='登录地点')
    user_agent = Column(String(255), nullable=True, comment='浏览器信息')
    status = Column(Integer, nullable=False, comment='状态：0成功 1失败')
    message = Column(String(255), nullable=True, comment='消息')
    login_time = Column(DateTime, default=datetime.now, comment='登录时间')

    # 关系
    user = relationship('User', back_populates='login_logs')
