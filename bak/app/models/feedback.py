"""老年陪伴服务系统 - 反馈模型"""
from app.db import db
from sqlalchemy import Column, String, Integer, Text, TIMESTAMP, ForeignKey
from sqlalchemy.orm import relationship
from . import BaseModel

class Feedback(BaseModel):
    """反馈模型，对应feedbacks表"""
    __tablename__ = 'feedbacks'

    id = Column(db.BigInteger, primary_key=True, autoincrement=True, comment='反馈ID')
    order_id = Column(String(36), ForeignKey('service_orders.id'), unique=True, nullable=False, comment='订单ID')
    rating = Column(Integer, nullable=False, comment='满意度评分(1-5分)', info={'check_constraint': 'rating BETWEEN 1 AND 5'})
    comment = Column(Text, comment='文字评价')
    created_at = Column(TIMESTAMP, default=BaseModel.get_utcnow(), comment='评价时间')

    # 关系定义
    order = relationship('ServiceOrder', back_populates='feedback')
    user = relationship('User', back_populates='feedbacks', secondary='service_orders')
    companion = relationship('Companion', back_populates='feedbacks', secondary='service_orders')

    def __repr__(self):
        return f'<Feedback {self.id} ({self.rating}/5)>'

    @classmethod
    def get_by_id(cls, feedback_id):
        """通过ID获取反馈"""
        return cls.query.get(feedback_id)

    @classmethod
    def get_by_order(cls, order_id):
        """获取订单的反馈"""
        return cls.query.filter_by(order_id=order_id).first()

    @classmethod
    def get_by_user(cls, user_id):
        """获取用户的所有反馈"""
        from .order import ServiceOrder
        return cls.query.join(ServiceOrder).filter(ServiceOrder.customer_id == user_id).all()

    @classmethod
    def get_by_companion(cls, companion_id):
        """获取陪伴者的所有反馈"""
        from .order import ServiceOrder
        return cls.query.join(ServiceOrder).filter(ServiceOrder.companion_id == companion_id).all()
