"""老年陪伴服务系统 - 位置模型"""
from sqlalchemy import Column, String, DECIMAL, TIMESTAMP, ForeignKey
from sqlalchemy.orm import relationship
from . import BaseModel
from app.db import db

class Location(BaseModel):
    """位置模型，对应locations表"""
    __tablename__ = 'locations'

    id = Column(db.BigInteger, primary_key=True, autoincrement=True, comment='位置记录ID')
    user_id = Column(String(36), ForeignKey('users.id'), nullable=False, comment='用户ID')
    order_id = Column(String(36), ForeignKey('service_orders.id'), comment='订单ID')
    latitude = Column(DECIMAL(9, 6), nullable=False, comment='纬度坐标')
    longitude = Column(DECIMAL(9, 6), nullable=False, comment='经度坐标')
    recorded_at = Column(TIMESTAMP, default=BaseModel.get_utcnow(), comment='记录时间')

    # 关系定义
    user = relationship('User', back_populates='locations')
    order = relationship('ServiceOrder', back_populates='locations')

    def __repr__(self):
        return f'<Location ({self.latitude}, {self.longitude})>'

    @classmethod
    def get_by_id(cls, location_id):
        """通过ID获取位置记录"""
        return cls.query.get(location_id)

    @classmethod
    def get_by_user(cls, user_id):
        """获取用户的所有位置记录"""
        return cls.query.filter_by(user_id=user_id).all()

    @classmethod
    def get_by_order(cls, order_id):
        """获取订单相关的所有位置记录"""
        return cls.query.filter_by(order_id=order_id).all()