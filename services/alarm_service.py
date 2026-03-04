# -*- coding: utf-8 -*-
"""
告警与工单服务层
"""
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import func
from models.alarm import Alarm, AlarmRecord, AlarmRule, WorkOrder, WorkOrderRecord
from config.database import SessionLocal
from utils.datetime import get_current_time


class AlarmService:
    """告警服务"""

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

    def get_alarms(self, page: int = 1, page_size: int = 20, filters: dict = None) -> dict:
        """获取告警列表"""
        query = self.db.query(Alarm)

        if filters:
            if filters.get('status') is not None:
                query = query.filter(Alarm.status == filters['status'])
            if filters.get('alarm_level'):
                query = query.filter(Alarm.alarm_level == filters['alarm_level'])
            if filters.get('station_id'):
                query = query.filter(Alarm.station_id == filters['station_id'])
            if filters.get('start_time'):
                query = query.filter(Alarm.create_time >= filters['start_time'])
            if filters.get('end_time'):
                query = query.filter(Alarm.create_time <= filters['end_time'])

        total = query.count()
        alarms = query.order_by(Alarm.create_time.desc()).offset((page - 1) * page_size).limit(page_size).all()

        return {
            'total': total,
            'alarms': [self._alarm_to_dict(a) for a in alarms]
        }

    def get_alarm_by_id(self, alarm_id: int) -> dict:
        """获取告警详情"""
        alarm = self.db.query(Alarm).filter(Alarm.id == alarm_id).first()
        if alarm:
            return self._alarm_to_dict(alarm)
        return None

    def confirm_alarm(self, alarm_id: int, user_id: int) -> dict:
        """确认告警"""
        try:
            alarm = self.db.query(Alarm).filter(Alarm.id == alarm_id).first()
            if not alarm:
                return {'success': False, 'message': '告警不存在'}

            if alarm.status != 0:
                return {'success': False, 'message': '告警状态不允许确认'}

            alarm.status = 1
            alarm.confirm_time = get_current_time()
            alarm.confirm_user_id = user_id
            self.db.commit()

            # 添加处理记录
            self._add_record(alarm_id, user_id, '确认', '告警已确认')

            return {'success': True}
        except Exception as e:
            self.db.rollback()
            return {'success': False, 'message': str(e)}

    def process_alarm(self, alarm_id: int, user_id: int, content: str) -> dict:
        """处理告警"""
        try:
            alarm = self.db.query(Alarm).filter(Alarm.id == alarm_id).first()
            if not alarm:
                return {'success': False, 'message': '告警不存在'}

            if alarm.status == 3:
                return {'success': False, 'message': '告警已关闭'}

            alarm.status = 2
            alarm.process_time = get_current_time()
            alarm.process_user_id = user_id
            self.db.commit()

            # 添加处理记录
            self._add_record(alarm_id, user_id, '处理', content)

            return {'success': True}
        except Exception as e:
            self.db.rollback()
            return {'success': False, 'message': str(e)}

    def close_alarm(self, alarm_id: int, user_id: int) -> dict:
        """关闭告警"""
        try:
            alarm = self.db.query(Alarm).filter(Alarm.id == alarm_id).first()
            if not alarm:
                return {'success': False, 'message': '告警不存在'}

            alarm.status = 3
            alarm.close_time = get_current_time()
            alarm.close_user_id = user_id
            self.db.commit()

            # 添加处理记录
            self._add_record(alarm_id, user_id, '关闭', '告警已关闭')

            return {'success': True}
        except Exception as e:
            self.db.rollback()
            return {'success': False, 'message': str(e)}

    def get_alarm_statistics(self, days: int = 7) -> dict:
        """获取告警统计"""
        from datetime import timedelta
        start_date = datetime.now() - timedelta(days=days)

        # 按等级统计
        level_stats = self.db.query(
            Alarm.alarm_level,
            func.count(Alarm.id)
        ).filter(Alarm.create_time >= start_date).group_by(Alarm.alarm_level).all()

        # 按状态统计
        status_stats = self.db.query(
            Alarm.status,
            func.count(Alarm.id)
        ).filter(Alarm.create_time >= start_date).group_by(Alarm.status).all()

        # 总告警数
        total = self.db.query(func.count(Alarm.id)).filter(Alarm.create_time >= start_date).scalar()

        return {
            'total': total,
            'level_stats': {level: count for level, count in level_stats},
            'status_stats': {status: count for status, count in status_stats}
        }

    def create_alarm(self, data: dict) -> dict:
        """创建告警"""
        try:
            import uuid
            alarm = Alarm(
                alarm_code=f"ALM-{uuid.uuid4().hex[:8].upper()}",
                station_id=data.get('station_id'),
                device_id=data.get('device_id'),
                alarm_type=data.get('alarm_type'),
                alarm_level=data.get('alarm_level', 2),
                title=data.get('title'),
                content=data.get('content'),
                params_snapshot=data.get('params_snapshot')
            )
            self.db.add(alarm)
            self.db.commit()
            return {'success': True, 'alarm_id': alarm.id}
        except Exception as e:
            self.db.rollback()
            return {'success': False, 'message': str(e)}

    def _add_record(self, alarm_id: int, user_id: int, action: str, content: str):
        """添加告警记录"""
        record = AlarmRecord(
            alarm_id=alarm_id,
            user_id=user_id,
            action=action,
            content=content
        )
        self.db.add(record)
        self.db.commit()

    def _alarm_to_dict(self, alarm: Alarm) -> dict:
        """告警对象转字典"""
        return {
            'id': alarm.id,
            'alarm_code': alarm.alarm_code,
            'station_id': alarm.station_id,
            'device_id': alarm.device_id,
            'alarm_type': alarm.alarm_type,
            'alarm_level': alarm.alarm_level,
            'title': alarm.title,
            'content': alarm.content,
            'status': alarm.status,
            'create_time': alarm.create_time.strftime('%Y-%m-%d %H:%M:%S') if alarm.create_time else ''
        }


class AlarmRuleService:
    """告警规则服务"""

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

    def get_rules(self, page: int = 1, page_size: int = 20) -> dict:
        """获取告警规则列表"""
        query = self.db.query(AlarmRule)
        total = query.count()
        rules = query.offset((page - 1) * page_size).limit(page_size).all()

        return {
            'total': total,
            'rules': [self._rule_to_dict(r) for r in rules]
        }

    def create_rule(self, data: dict) -> dict:
        """创建告警规则"""
        try:
            rule = AlarmRule(
                name=data['name'],
                device_type=data.get('device_type'),
                device_id=data.get('device_id'),
                alarm_type=data['alarm_type'],
                alarm_level=data['alarm_level'],
                condition=data.get('condition'),
                sound_enabled=data.get('sound_enabled', True),
                push_enabled=data.get('push_enabled', True),
                device_cutoff=data.get('device_cutoff', False),
                linkage_devices=data.get('linkage_devices')
            )
            self.db.add(rule)
            self.db.commit()
            return {'success': True, 'rule_id': rule.id}
        except Exception as e:
            self.db.rollback()
            return {'success': False, 'message': str(e)}

    def update_rule(self, rule_id: int, data: dict) -> dict:
        """更新告警规则"""
        try:
            rule = self.db.query(AlarmRule).filter(AlarmRule.id == rule_id).first()
            if not rule:
                return {'success': False, 'message': '规则不存在'}

            for key, value in data.items():
                if hasattr(rule, key):
                    setattr(rule, key, value)

            self.db.commit()
            return {'success': True}
        except Exception as e:
            self.db.rollback()
            return {'success': False, 'message': str(e)}

    def delete_rule(self, rule_id: int) -> dict:
        """删除告警规则"""
        try:
            rule = self.db.query(AlarmRule).filter(AlarmRule.id == rule_id).first()
            if not rule:
                return {'success': False, 'message': '规则不存在'}

            self.db.delete(rule)
            self.db.commit()
            return {'success': True}
        except Exception as e:
            self.db.rollback()
            return {'success': False, 'message': str(e)}

    def _rule_to_dict(self, rule: AlarmRule) -> dict:
        """规则对象转字典"""
        return {
            'id': rule.id,
            'name': rule.name,
            'device_type': rule.device_type,
            'device_id': rule.device_id,
            'alarm_type': rule.alarm_type,
            'alarm_level': rule.alarm_level,
            'enabled': rule.enabled,
            'create_time': rule.create_time.strftime('%Y-%m-%d %H:%M:%S') if rule.create_time else ''
        }


class WorkOrderService:
    """工单服务"""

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

    def get_work_orders(self, page: int = 1, page_size: int = 20, filters: dict = None) -> dict:
        """获取工单列表"""
        query = self.db.query(WorkOrder)

        if filters:
            if filters.get('status') is not None:
                query = query.filter(WorkOrder.status == filters['status'])
            if filters.get('type'):
                query = query.filter(WorkOrder.type == filters['type'])
            if filters.get('station_id'):
                query = query.filter(WorkOrder.station_id == filters['station_id'])

        total = query.count()
        orders = query.order_by(WorkOrder.create_time.desc()).offset((page - 1) * page_size).limit(page_size).all()

        return {
            'total': total,
            'orders': [self._order_to_dict(o) for o in orders]
        }

    def create_work_order(self, data: dict) -> dict:
        """创建工单"""
        try:
            import uuid
            order = WorkOrder(
                order_no=f"WO-{datetime.now().strftime('%Y%m%d')}-{uuid.uuid4().hex[:4].upper()}",
                title=data['title'],
                content=data.get('content'),
                type=data.get('type', '其他'),
                priority=data.get('priority', 2),
                source=data.get('source', '手动'),
                alarm_id=data.get('alarm_id'),
                station_id=data.get('station_id'),
                device_id=data.get('device_id'),
                assigned_user_id=data.get('assigned_user_id'),
                create_user_id=data['create_user_id']
            )
            self.db.add(order)
            self.db.commit()

            # 添加创建记录
            self._add_record(order.id, data['create_user_id'], '创建', '创建工单')

            return {'success': True, 'order_id': order.id}
        except Exception as e:
            self.db.rollback()
            return {'success': False, 'message': str(e)}

    def assign_work_order(self, order_id: int, user_id: int, assigned_user_id: int) -> dict:
        """分配工单"""
        try:
            order = self.db.query(WorkOrder).filter(WorkOrder.id == order_id).first()
            if not order:
                return {'success': False, 'message': '工单不存在'}

            order.assigned_user_id = assigned_user_id
            order.assign_time = get_current_time()
            self.db.commit()

            # 添加分配记录
            self._add_record(order_id, user_id, '分配', f'分配给用户ID:{assigned_user_id}')

            return {'success': True}
        except Exception as e:
            self.db.rollback()
            return {'success': False, 'message': str(e)}

    def handle_work_order(self, order_id: int, user_id: int, content: str) -> dict:
        """处理工单"""
        try:
            order = self.db.query(WorkOrder).filter(WorkOrder.id == order_id).first()
            if not order:
                return {'success': False, 'message': '工单不存在'}

            if order.status == 0:
                order.status = 1
                order.handle_start_time = get_current_time()

            order.handle_user_id = user_id
            self.db.commit()

            # 添加处理记录
            self._add_record(order_id, user_id, '处理', content)

            return {'success': True}
        except Exception as e:
            self.db.rollback()
            return {'success': False, 'message': str(e)}

    def complete_work_order(self, order_id: int, user_id: int) -> dict:
        """完成工单"""
        try:
            order = self.db.query(WorkOrder).filter(WorkOrder.id == order_id).first()
            if not order:
                return {'success': False, 'message': '工单不存在'}

            order.status = 2
            order.handle_end_time = get_current_time()
            self.db.commit()

            # 添加完成记录
            self._add_record(order_id, user_id, '完成', '工单已完成')

            return {'success': True}
        except Exception as e:
            self.db.rollback()
            return {'success': False, 'message': str(e)}

    def close_work_order(self, order_id: int, user_id: int) -> dict:
        """关闭工单"""
        try:
            order = self.db.query(WorkOrder).filter(WorkOrder.id == order_id).first()
            if not order:
                return {'success': False, 'message': '工单不存在'}

            order.status = 3
            order.close_time = get_current_time()
            self.db.commit()

            # 添加关闭记录
            self._add_record(order_id, user_id, '关闭', '工单已关闭')

            return {'success': True}
        except Exception as e:
            self.db.rollback()
            return {'success': False, 'message': str(e)}

    def _add_record(self, order_id: int, user_id: int, action: str, content: str):
        """添加工单记录"""
        record = WorkOrderRecord(
            work_order_id=order_id,
            user_id=user_id,
            action=action,
            content=content
        )
        self.db.add(record)
        self.db.commit()

    def _order_to_dict(self, order: WorkOrder) -> dict:
        """工单对象转字典"""
        return {
            'id': order.id,
            'order_no': order.order_no,
            'title': order.title,
            'type': order.type,
            'priority': order.priority,
            'status': order.status,
            'source': order.source,
            'create_time': order.create_time.strftime('%Y-%m-%d %H:%M:%S') if order.create_time else ''
        }
