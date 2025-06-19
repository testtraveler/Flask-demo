"""老年陪伴服务系统 - 设备模型"""
from app.db import db
from sqlalchemy import Column, String, TIMESTAMP
from sqlalchemy.orm import relationship
from . import BaseModel

class Device(BaseModel):
    """设备模型，对应device_registry表"""
    __tablename__ = 'device_registry'

    id = Column(String(36), primary_key=True, comment='设备唯一标识（UUID）')
    user_id = Column(String(36), db.ForeignKey('users.id'), nullable=False, comment='用户ID')
    device_type = Column(String(20), nullable=False, comment='设备类型(watch/phone/bracelet)')
    mac_address = Column(String(17), unique=True, nullable=False, comment='物理地址（MAC地址）')
    last_active = Column(TIMESTAMP, comment='最后活跃时间')

    # 关系定义
    user = relationship('User', back_populates='devices')
    health_metrics = relationship('HealthMetric', back_populates='device')

    def __repr__(self):
        return f'<Device {self.device_type} ({self.mac_address})>'

    @classmethod
    def get_by_id(cls, device_id):
        """通过ID获取设备"""
        return cls.query.get(device_id)

    @classmethod
    def get_by_user(cls, user_id):
        """获取用户的所有设备"""
        return cls.query.filter_by(user_id=user_id).all()

    @classmethod
    def get_by_mac(cls, mac_address):
        """通过MAC地址获取设备"""
        return cls.query.filter_by(mac_address=mac_address).first()
