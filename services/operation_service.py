# -*- coding: utf-8 -*-
"""
运维管理与策略中心服务层
"""
from datetime import datetime
from sqlalchemy.orm import Session
from sqlalchemy import func
from models.operation import InspectionPlan, InspectionRecord, SparePart, SparePartRecord, KnowledgeBase
from models.strategy import Strategy, StrategyTimeControl, StrategyRule, PriceConfig, SafetyConfig
from config.database import SessionLocal
from utils.datetime import get_current_time


class InspectionService:
    """巡检服务"""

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

    def get_plans(self, page: int = 1, page_size: int = 20) -> dict:
        """获取巡检计划列表"""
        query = self.db.query(InspectionPlan)
        total = query.count()
        plans = query.order_by(InspectionPlan.create_time.desc()).offset((page - 1) * page_size).limit(page_size).all()
        return {'total': total, 'plans': [self._plan_to_dict(p) for p in plans]}

    def create_plan(self, data: dict) -> dict:
        """创建巡检计划"""
        try:
            plan = InspectionPlan(
                name=data['name'],
                station_id=data['station_id'],
                cycle_type=data['cycle_type'],
                cycle_value=data.get('cycle_value'),
                execute_time=data.get('execute_time'),
                checklist=data.get('checklist'),
                remark=data.get('remark'),
                create_user_id=data['create_user_id']
            )
            self.db.add(plan)
            self.db.commit()
            return {'success': True, 'plan_id': plan.id}
        except Exception as e:
            self.db.rollback()
            return {'success': False, 'message': str(e)}

    def get_records(self, page: int = 1, page_size: int = 20, filters: dict = None) -> dict:
        """获取巡检记录"""
        query = self.db.query(InspectionRecord)
        if filters and filters.get('station_id'):
            query = query.filter(InspectionRecord.station_id == filters['station_id'])
        total = query.count()
        records = query.order_by(InspectionRecord.create_time.desc()).offset((page - 1) * page_size).limit(page_size).all()
        return {'total': total, 'records': [self._record_to_dict(r) for r in records]}

    def create_record(self, data: dict) -> dict:
        """创建巡检记录"""
        try:
            record = InspectionRecord(
                plan_id=data.get('plan_id'),
                station_id=data['station_id'],
                inspector_id=data['inspector_id'],
                result=data['result'],
                content=data.get('content'),
                issues=data.get('issues'),
                attachments=data.get('attachments'),
                remark=data.get('remark')
            )
            self.db.add(record)
            self.db.commit()
            return {'success': True, 'record_id': record.id}
        except Exception as e:
            self.db.rollback()
            return {'success': False, 'message': str(e)}

    def _plan_to_dict(self, plan: InspectionPlan) -> dict:
        return {
            'id': plan.id, 'name': plan.name, 'station_id': plan.station_id,
            'cycle_type': plan.cycle_type, 'enabled': plan.enabled,
            'create_time': plan.create_time.strftime('%Y-%m-%d %H:%M:%S') if plan.create_time else ''
        }

    def _record_to_dict(self, record: InspectionRecord) -> dict:
        return {
            'id': record.id, 'plan_id': record.plan_id, 'station_id': record.station_id,
            'inspector_id': record.inspector_id, 'result': record.result,
            'create_time': record.create_time.strftime('%Y-%m-%d %H:%M:%S') if record.create_time else ''
        }


class SparePartService:
    """备品备件服务"""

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

    def get_parts(self, page: int = 1, page_size: int = 20) -> dict:
        """获取备品备件列表"""
        query = self.db.query(SparePart)
        total = query.count()
        parts = query.order_by(SparePart.create_time.desc()).offset((page - 1) * page_size).limit(page_size).all()
        return {'total': total, 'parts': [self._part_to_dict(p) for p in parts]}

    def create_part(self, data: dict) -> dict:
        """创建备品备件"""
        try:
            part = SparePart(
                name=data['name'], model=data.get('model'),
                specification=data.get('specification'), unit=data.get('unit'),
                quantity=data.get('quantity', 0), min_quantity=data.get('min_quantity', 0),
                location=data.get('location'), price=data.get('price'),
                supplier=data.get('supplier'), remark=data.get('remark')
            )
            self.db.add(part)
            self.db.commit()
            return {'success': True, 'part_id': part.id}
        except Exception as e:
            self.db.rollback()
            return {'success': False, 'message': str(e)}

    def update_quantity(self, part_id: int, quantity: int, type: str, operator_id: int) -> dict:
        """更新备件数量"""
        try:
            part = self.db.query(SparePart).filter(SparePart.id == part_id).first()
            if not part:
                return {'success': False, 'message': '备件不存在'}

            old_qty = part.quantity
            part.quantity += quantity

            # 记录
            record = SparePartRecord(
                spare_part_id=part_id, type=type, quantity=quantity,
                operator_id=operator_id, total_price=quantity * part.price if part.price else 0
            )
            self.db.add(record)
            self.db.commit()
            return {'success': True}
        except Exception as e:
            self.db.rollback()
            return {'success': False, 'message': str(e)}

    def _part_to_dict(self, part: SparePart) -> dict:
        return {
            'id': part.id, 'name': part.name, 'model': part.model,
            'specification': part.specification, 'unit': part.unit,
            'quantity': part.quantity, 'min_quantity': part.min_quantity,
            'location': part.location, 'price': part.price
        }


class KnowledgeBaseService:
    """知识库服务"""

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

    def get_articles(self, page: int = 1, page_size: int = 20, category: str = None) -> dict:
        """获取知识库文章"""
        query = self.db.query(KnowledgeBase)
        if category:
            query = query.filter(KnowledgeBase.category == category)
        total = query.count()
        articles = query.order_by(KnowledgeBase.create_time.desc()).offset((page - 1) * page_size).limit(page_size).all()
        return {'total': total, 'articles': [self._article_to_dict(a) for a in articles]}

    def create_article(self, data: dict) -> dict:
        """创建知识库文章"""
        try:
            article = KnowledgeBase(
                title=data['title'], category=data['category'],
                content=data['content'], attachments=data.get('attachments'),
                author_id=data['author_id']
            )
            self.db.add(article)
            self.db.commit()
            return {'success': True, 'article_id': article.id}
        except Exception as e:
            self.db.rollback()
            return {'success': False, 'message': str(e)}

    def _article_to_dict(self, article: KnowledgeBase) -> dict:
        return {
            'id': article.id, 'title': article.title, 'category': article.category,
            'view_count': article.view_count,
            'create_time': article.create_time.strftime('%Y-%m-%d %H:%M:%S') if article.create_time else ''
        }


class StrategyService:
    """策略服务"""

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

    def get_strategies(self, page: int = 1, page_size: int = 20, filters: dict = None) -> dict:
        """获取策略列表"""
        query = self.db.query(Strategy)
        if filters:
            if filters.get('type'):
                query = query.filter(Strategy.type == filters['type'])
            if filters.get('station_id'):
                query = query.filter(Strategy.station_id == filters['station_id'])
        total = query.count()
        strategies = query.order_by(Strategy.priority.desc()).offset((page - 1) * page_size).limit(page_size).all()
        return {'total': total, 'strategies': [self._strategy_to_dict(s) for s in strategies]}

    def create_strategy(self, data: dict) -> dict:
        """创建策略"""
        try:
            strategy = Strategy(
                name=data['name'], type=data['type'],
                station_id=data.get('station_id'), priority=data.get('priority', 5),
                enabled=data.get('enabled', True), allow_override=data.get('allow_override', True),
                remark=data.get('remark'), create_user_id=data['create_user_id']
            )
            self.db.add(strategy)
            self.db.commit()
            return {'success': True, 'strategy_id': strategy.id}
        except Exception as e:
            self.db.rollback()
            return {'success': False, 'message': str(e)}

    def update_strategy(self, strategy_id: int, data: dict) -> dict:
        """更新策略"""
        try:
            strategy = self.db.query(Strategy).filter(Strategy.id == strategy_id).first()
            if not strategy:
                return {'success': False, 'message': '策略不存在'}
            for key, value in data.items():
                if hasattr(strategy, key):
                    setattr(strategy, key, value)
            self.db.commit()
            return {'success': True}
        except Exception as e:
            self.db.rollback()
            return {'success': False, 'message': str(e)}

    def delete_strategy(self, strategy_id: int) -> dict:
        """删除策略"""
        try:
            strategy = self.db.query(Strategy).filter(Strategy.id == strategy_id).first()
            if not strategy:
                return {'success': False, 'message': '策略不存在'}
            self.db.delete(strategy)
            self.db.commit()
            return {'success': True}
        except Exception as e:
            self.db.rollback()
            return {'success': False, 'message': str(e)}

    def _strategy_to_dict(self, strategy: Strategy) -> dict:
        return {
            'id': strategy.id, 'name': strategy.name, 'type': strategy.type,
            'station_id': strategy.station_id, 'priority': strategy.priority,
            'enabled': strategy.enabled, 'allow_override': strategy.allow_override,
            'create_time': strategy.create_time.strftime('%Y-%m-%d %H:%M:%S') if strategy.create_time else ''
        }


class PriceConfigService:
    """电价配置服务"""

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

    def get_configs(self, page: int = 1, page_size: int = 20) -> dict:
        """获取电价配置"""
        query = self.db.query(PriceConfig)
        total = query.count()
        configs = query.order_by(PriceConfig.create_time.desc()).offset((page - 1) * page_size).limit(page_size).all()
        return {'total': total, 'configs': [self._config_to_dict(c) for c in configs]}

    def create_config(self, data: dict) -> dict:
        """创建电价配置"""
        try:
            config = PriceConfig(
                name=data['name'], station_id=data.get('station_id'),
                peak_price=data.get('peak_price'), normal_price=data.get('normal_price'),
                valley_price=data.get('valley_price'), time_segments=data.get('time_segments'),
                remark=data.get('remark'), create_user_id=data['create_user_id']
            )
            self.db.add(config)
            self.db.commit()
            return {'success': True, 'config_id': config.id}
        except Exception as e:
            self.db.rollback()
            return {'success': False, 'message': str(e)}

    def _config_to_dict(self, config: PriceConfig) -> dict:
        return {
            'id': config.id, 'name': config.name, 'station_id': config.station_id,
            'peak_price': config.peak_price, 'normal_price': config.normal_price,
            'valley_price': config.valley_price,
            'create_time': config.create_time.strftime('%Y-%m-%d %H:%M:%S') if config.create_time else ''
        }


class SafetyConfigService:
    """安全策略配置服务"""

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

    def get_configs(self, station_id: int = None) -> list:
        """获取安全配置"""
        query = self.db.query(SafetyConfig)
        if station_id:
            query = query.filter(SafetyConfig.station_id == station_id)
        configs = query.all()
        return [self._config_to_dict(c) for c in configs]

    def create_config(self, data: dict) -> dict:
        """创建安全配置"""
        try:
            config = SafetyConfig(
                station_id=data.get('station_id'), name=data['name'],
                config_type=data['config_type'], threshold=data.get('threshold'),
                action=data.get('action'), enabled=data.get('enabled', True),
                create_user_id=data['create_user_id']
            )
            self.db.add(config)
            self.db.commit()
            return {'success': True, 'config_id': config.id}
        except Exception as e:
            self.db.rollback()
            return {'success': False, 'message': str(e)}

    def update_config(self, config_id: int, data: dict) -> dict:
        """更新安全配置"""
        try:
            config = self.db.query(SafetyConfig).filter(SafetyConfig.id == config_id).first()
            if not config:
                return {'success': False, 'message': '配置不存在'}
            for key, value in data.items():
                if hasattr(config, key):
                    setattr(config, key, value)
            self.db.commit()
            return {'success': True}
        except Exception as e:
            self.db.rollback()
            return {'success': False, 'message': str(e)}

    def _config_to_dict(self, config: SafetyConfig) -> dict:
        return {
            'id': config.id, 'name': config.name, 'config_type': config.config_type,
            'threshold': config.threshold, 'action': config.action, 'enabled': config.enabled
        }
