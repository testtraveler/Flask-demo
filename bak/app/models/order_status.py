"""老年陪伴服务系统 - 订单状态模型"""
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy import Column, String
from sqlalchemy.orm import relationship
from . import BaseModel

class OrderStatus(BaseModel):
    """订单状态模型，对应order_statuses表"""
    __tablename__ = 'order_statuses'

    id = Column(BIGINT(unsigned=True), primary_key=True, autoincrement=True, comment='状态ID')
    status = Column(String(20), unique=True, nullable=False, comment='状态值(pending/matched/in_progress/completed)')

    # 关系定义
    orders = relationship('ServiceOrder', back_populates='status')

    def __repr__(self):
        return f'<OrderStatus {self.status}>'

    @classmethod
    def get_by_id(cls, status_id):
        """通过ID获取订单状态"""
        return cls.query.get(status_id)

    @classmethod
    def get_by_status(cls, status):
        """通过状态值获取订单状态"""
        return cls.query.filter_by(status=status).first()

    @classmethod
    def get_all(cls):
        """获取所有订单状态"""
        return cls.query.all()