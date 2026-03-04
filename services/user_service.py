# -*- coding: utf-8 -*-
"""
用户服务层
"""
from datetime import datetime
from sqlalchemy.orm import Session
from models.user import User, Role, Permission, LoginLog
from models.log import OperationLog
from config.database import SessionLocal
from utils.crypto import hash_password, verify_password
from utils.datetime import get_current_time


class UserService:
    """用户服务"""

    def __init__(self):
        self.db = None
        try:
            from config.database import SessionLocal, db_available
            if db_available:
                self.db = SessionLocal()
        except Exception:
            pass

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.db.close()

    def login(self, username: str, password: str) -> dict:
        """登录验证"""
        try:
            user = self.db.query(User).filter(User.username == username).first()

            if not user:
                self._record_login_log(username, None, 1, "用户不存在")
                return {'success': False, 'message': '用户不存在'}

            if user.status == 1:
                self._record_login_log(username, user.id, 1, "账号已被封禁")
                return {'success': False, 'message': '账号已被封禁'}

            # 验证密码
            if not verify_password(password, user.password, getattr(user, 'password_salt', '')):
                self._record_login_log(username, user.id, 1, "密码错误")
                return {'success': False, 'message': '密码错误'}

            # 更新最后登录时间
            user.last_login_time = get_current_time()
            self.db.commit()

            # 记录登录日志
            self._record_login_log(username, user.id, 0, "登录成功")

            return {
                'success': True,
                'user': {
                    'id': user.id,
                    'username': user.username,
                    'real_name': user.real_name,
                    'role_id': user.role_id,
                    'phone': user.phone
                }
            }
        except Exception as e:
            self.db.rollback()
            return {'success': False, 'message': str(e)}

    def _record_login_log(self, username: str, user_id: int, status: int, message: str):
        """记录登录日志"""
        log = LoginLog(
            user_id=user_id,
            username=username,
            status=status,
            message=message,
            login_time=get_current_time()
        )
        self.db.add(log)
        self.db.commit()

    def get_user_by_id(self, user_id: int) -> User:
        """根据ID获取用户"""
        return self.db.query(User).filter(User.id == user_id).first()

    def get_all_users(self, page: int = 1, page_size: int = 20) -> dict:
        """获取所有用户"""
        query = self.db.query(User)
        total = query.count()
        users = query.offset((page - 1) * page_size).limit(page_size).all()

        return {
            'total': total,
            'users': [self._user_to_dict(u) for u in users]
        }

    def create_user(self, data: dict) -> dict:
        """创建用户"""
        try:
            # 检查账号是否已存在
            existing = self.db.query(User).filter(User.username == data['username']).first()
            if existing:
                return {'success': False, 'message': '账号已存在'}

            # 加密密码
            password_hash, salt = hash_password(data['password'])

            user = User(
                username=data['username'],
                password=password_hash,
                password_salt=salt,
                real_name=data.get('real_name', ''),
                phone=data.get('phone', ''),
                role_id=data.get('role_id'),
                remark=data.get('remark', '')
            )
            self.db.add(user)
            self.db.commit()

            # 记录操作日志
            self._record_operation_log(
                user_id=data.get('current_user_id', 1),
                module='用户管理',
                action='新增',
                params_after=str(data)
            )

            return {'success': True, 'user_id': user.id}
        except Exception as e:
            self.db.rollback()
            return {'success': False, 'message': str(e)}

    def update_user(self, user_id: int, data: dict) -> dict:
        """更新用户"""
        try:
            user = self.db.query(User).filter(User.id == user_id).first()
            if not user:
                return {'success': False, 'message': '用户不存在'}

            # 记录修改前的数据
            old_data = self._user_to_dict(user)

            # 更新字段
            if 'real_name' in data:
                user.real_name = data['real_name']
            if 'phone' in data:
                user.phone = data['phone']
            if 'role_id' in data:
                user.role_id = data['role_id']
            if 'remark' in data:
                user.remark = data['remark']
            if 'password' in data:
                password_hash, salt = hash_password(data['password'])
                user.password = password_hash
                user.password_salt = salt

            self.db.commit()

            # 记录操作日志
            self._record_operation_log(
                user_id=data.get('current_user_id', 1),
                module='用户管理',
                action='修改',
                params_before=str(old_data),
                params_after=str(data)
            )

            return {'success': True}
        except Exception as e:
            self.db.rollback()
            return {'success': False, 'message': str(e)}

    def delete_user(self, user_id: int, current_user_id: int = 1) -> dict:
        """删除用户"""
        try:
            user = self.db.query(User).filter(User.id == user_id).first()
            if not user:
                return {'success': False, 'message': '用户不存在'}

            old_data = self._user_to_dict(user)
            self.db.delete(user)
            self.db.commit()

            # 记录操作日志
            self._record_operation_log(
                user_id=current_user_id,
                module='用户管理',
                action='删除',
                params_before=str(old_data)
            )

            return {'success': True}
        except Exception as e:
            self.db.rollback()
            return {'success': False, 'message': str(e)}

    def change_user_status(self, user_id: int, status: int, current_user_id: int = 1) -> dict:
        """修改用户状态"""
        try:
            user = self.db.query(User).filter(User.id == user_id).first()
            if not user:
                return {'success': False, 'message': '用户不存在'}

            user.status = status
            self.db.commit()

            # 记录操作日志
            self._record_operation_log(
                user_id=current_user_id,
                module='用户管理',
                action='修改状态',
                params_after=f"用户ID:{user_id}, 状态:{status}"
            )

            return {'success': True}
        except Exception as e:
            self.db.rollback()
            return {'success': False, 'message': str(e)}

    def _user_to_dict(self, user: User) -> dict:
        """用户对象转字典"""
        return {
            'id': user.id,
            'username': user.username,
            'real_name': user.real_name,
            'phone': user.phone,
            'role_id': user.role_id,
            'status': user.status,
            'remark': user.remark,
            'create_time': user.create_time.strftime('%Y-%m-%d %H:%M:%S') if user.create_time else '',
            'last_login_time': user.last_login_time.strftime('%Y-%m-%d %H:%M:%S') if user.last_login_time else ''
        }

    def _record_operation_log(self, user_id: int, module: str, action: str,
                              params_before: str = None, params_after: str = None):
        """记录操作日志"""
        user = self.db.query(User).filter(User.id == user_id).first()
        log = OperationLog(
            user_id=user_id,
            username=user.username if user else '',
            module=module,
            action=action,
            params_before=params_before,
            params_after=params_after,
            result='成功'
        )
        self.db.add(log)
        self.db.commit()


class RoleService:
    """角色服务"""

    def __init__(self):
        self.db = None
        try:
            from config.database import SessionLocal, db_available
            if db_available:
                self.db = SessionLocal()
        except Exception:
            pass

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.db:
            self.db.close()

    def get_all_roles(self) -> list:
        """获取所有角色"""
        roles = self.db.query(Role).all()
        return [self._role_to_dict(r) for r in roles]

    def create_role(self, data: dict) -> dict:
        """创建角色"""
        try:
            import json
            role = Role(
                name=data['name'],
                description=data.get('description', ''),
                permissions=json.dumps(data.get('permissions', []))
            )
            self.db.add(role)
            self.db.commit()
            return {'success': True, 'role_id': role.id}
        except Exception as e:
            self.db.rollback()
            return {'success': False, 'message': str(e)}

    def update_role(self, role_id: int, data: dict) -> dict:
        """更新角色"""
        try:
            import json
            role = self.db.query(Role).filter(Role.id == role_id).first()
            if not role:
                return {'success': False, 'message': '角色不存在'}

            if 'name' in data:
                role.name = data['name']
            if 'description' in data:
                role.description = data['description']
            if 'permissions' in data:
                role.permissions = json.dumps(data['permissions'])

            self.db.commit()
            return {'success': True}
        except Exception as e:
            self.db.rollback()
            return {'success': False, 'message': str(e)}

    def delete_role(self, role_id: int) -> dict:
        """删除角色"""
        try:
            role = self.db.query(Role).filter(Role.id == role_id).first()
            if not role:
                return {'success': False, 'message': '角色不存在'}

            self.db.delete(role)
            self.db.commit()
            return {'success': True}
        except Exception as e:
            self.db.rollback()
            return {'success': False, 'message': str(e)}

    def _role_to_dict(self, role: Role) -> dict:
        """角色对象转字典"""
        import json
        return {
            'id': role.id,
            'name': role.name,
            'description': role.description,
            'permissions': json.loads(role.permissions) if role.permissions else [],
            'create_time': role.create_time.strftime('%Y-%m-%d %H:%M:%S') if role.create_time else ''
        }


class LoginLogService:
    """登录日志服务"""

    def __init__(self):
        self.db = None
        try:
            from config.database import SessionLocal, db_available
            if db_available:
                self.db = SessionLocal()
        except Exception:
            pass

    def __enter__(self):
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        if self.db:
            self.db.close()

    def get_logs(self, page: int = 1, page_size: int = 20, username: str = None) -> dict:
        """获取登录日志"""
        query = self.db.query(LoginLog)
        if username:
            query = query.filter(LoginLog.username == username)

        total = query.count()
        logs = query.order_by(LoginLog.login_time.desc()).offset((page - 1) * page_size).limit(page_size).all()

        return {
            'total': total,
            'logs': [self._log_to_dict(l) for l in logs]
        }

    def _log_to_dict(self, log: LoginLog) -> dict:
        """日志对象转字典"""
        return {
            'id': log.id,
            'username': log.username,
            'ip_address': log.ip_address,
            'status': log.status,
            'message': log.message,
            'login_time': log.login_time.strftime('%Y-%m-%d %H:%M:%S') if log.login_time else ''
        }
