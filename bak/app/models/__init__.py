"""老年陪伴服务系统 - 模型包初始化"""
from datetime import datetime, timezone
from sqlalchemy import Column, TIMESTAMP, Boolean
from app.db import db

class BaseModel(db.Model):
    """抽象基模型，包含公共字段和方法"""
    __abstract__ = True
    
    updated_at = Column(TIMESTAMP, default=lambda: datetime.now(timezone.utc), 
                      onupdate=lambda: datetime.now(timezone.utc), nullable=False)
    is_deleted = Column(Boolean, default=False, nullable=False)
    
    @classmethod
    def get_utcnow(cls):
        """获取当前时间（UTC）"""
        return datetime.now(timezone.utc)
    
    @classmethod
    def create(cls, **kwargs):
        """创建新实例"""
        instance = cls(**kwargs)
        db.session.add(instance)
        try:
            db.session.commit()
        except Exception as e:
            db.session.rollback()
        return instance
        
    def update(self, **kwargs):
        """更新实例"""
        for key, value in kwargs.items():
            setattr(self, key, value)
        try:
            db.session.commit()
        except Exception as e:
            db.session.rollback()
        
    def soft_delete(self):
        """软删除实例"""
        self.is_deleted = True
        try:
            db.session.commit()
        except Exception as e:
            db.session.rollback()
        
    @classmethod
    def query_active(cls):
        """查询未删除的记录"""
        return cls.query.filter_by(is_deleted=False)

# 导入所有模型
from .user import User
from .role import UserRole
from .companion import Companion
from .pet import Pet
from .device import Device
from .order import ServiceOrder
from .location import Location
from .health import HealthMetric
from .alert import Alert
from .feedback import Feedback
from .service_type import ServiceType
from .order_status import OrderStatus
from .companion_skill import CompanionSkill

# 导出所有模型
__all__ = [
    'User',
    'UserRole',
    'Companion',
    'Pet',
    'Device',
    'ServiceOrder',
    'Location',
    'HealthMetric',
    'Alert',
    'Feedback',
    'ServiceType',
    'OrderStatus',
    'CompanionSkill'
]
