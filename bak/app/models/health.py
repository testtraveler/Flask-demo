"""老年陪伴服务系统 - 健康数据模型"""
from app.db import db
from sqlalchemy import Column, String, Integer, Boolean, TIMESTAMP, ForeignKey
from sqlalchemy.orm import relationship
from . import BaseModel

class HealthMetric(BaseModel):
    """健康数据模型，对应health_metrics表"""
    __tablename__ = 'health_metrics'

    id = Column(db.BigInteger, primary_key=True, autoincrement=True, comment='健康记录ID')
    user_id = Column(String(36), ForeignKey('users.id'), nullable=False, comment='用户ID')
    device_id = Column(String(36), ForeignKey('device_registry.id'), nullable=False, comment='设备ID')
    heart_rate = Column(Integer, comment='心率(bpm)')
    blood_pressure = Column(String(10), comment='血压(格式:120/80)')
    fall_detected = Column(Boolean, default=False, comment='跌倒检测标记')
    recorded_at = Column(TIMESTAMP, default=BaseModel.get_utcnow(), comment='记录时间')

    # 关系定义
    user = relationship('User', back_populates='health_metrics')
    device = relationship('Device', back_populates='health_metrics')

    def __repr__(self):
        return f'<HealthMetric {self.id}>'

    @classmethod
    def get_by_id(cls, metric_id):
        """通过ID获取健康记录"""
        return cls.query.get(metric_id)

    @classmethod
    def get_by_user(cls, user_id):
        """获取用户的所有健康记录"""
        return cls.query.filter_by(user_id=user_id).all()

    @classmethod
    def get_by_device(cls, device_id):
        """获取设备的所有健康记录"""
        return cls.query.filter_by(device_id=device_id).all()