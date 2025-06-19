"""老年陪伴服务系统 - 用户模型"""
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy import Column, String, Boolean, ForeignKey
from sqlalchemy.orm import relationship
from . import BaseModel

class User(BaseModel):
    """用户模型，对应users表"""
    __tablename__ = 'users'

    id = Column(String(36), primary_key=True, comment='用户唯一标识（UUID）')
    phone_number = Column(String(15), unique=True, nullable=False, comment='手机号（登录账号）')
    password_hash = Column(String(64), nullable=False, comment='密码哈希(SHA256)')
    full_name = Column(String(100), nullable=False, comment='用户全名')
    user_role_id = Column(BIGINT(unsigned=True), ForeignKey('user_roles.id'), nullable=False, comment='关联角色ID')
    is_verified = Column(Boolean, default=False, comment='实名认证状态')

    # 关系定义
    role = relationship('UserRole', back_populates='users')
    companion_profile = relationship('Companion', back_populates='user', uselist=False)
    pets = relationship('Pet', back_populates='owner')
    devices = relationship('Device', back_populates='user')
    orders = relationship('ServiceOrder', foreign_keys='ServiceOrder.customer_id', back_populates='customer')
    companion_orders = relationship('ServiceOrder', foreign_keys='ServiceOrder.companion_id', back_populates='companion')
    locations = relationship('Location', back_populates='user')
    health_metrics = relationship('HealthMetric', back_populates='user')
    alerts = relationship('Alert', back_populates='user')
    feedbacks = relationship('Feedback', back_populates='user')

    def __repr__(self):
        return f'<User {self.phone_number}>'

    @classmethod
    def get_by_phone(cls, phone_number):
        """通过手机号获取用户"""
        return cls.query_active().filter_by(phone_number=phone_number).first()

    @classmethod
    def get_by_id(cls, user_id):
        """通过ID获取用户"""
        return cls.query_active().get(user_id)
