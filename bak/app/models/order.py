"""老年陪伴服务系统 - 服务订单模型"""
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy import Column, String, Integer, TIMESTAMP, ForeignKey
from sqlalchemy.orm import relationship
from . import BaseModel

class ServiceOrder(BaseModel):
    """服务订单模型，对应service_orders表"""
    __tablename__ = 'service_orders'

    id = Column(String(36), primary_key=True, comment='订单唯一标识（UUID）')
    customer_id = Column(String(36), ForeignKey('users.id'), nullable=False, comment='客户用户ID')
    companion_id = Column(String(36), ForeignKey('users.id'), comment='陪伴者用户ID')
    service_type_id = Column(BIGINT(unsigned=True), ForeignKey('service_types.id'), nullable=False, comment='服务类型ID')
    scheduled_time = Column(TIMESTAMP, nullable=False, comment='预约服务时间')
    duration_minutes = Column(Integer, nullable=False, comment='服务时长(分钟)')
    address = Column(String(255), nullable=False, comment='服务地址')
    order_status_id = Column(BIGINT(unsigned=True), ForeignKey('order_statuses.id'), nullable=False, comment='订单状态ID')
    created_at = Column(TIMESTAMP, default=BaseModel.get_utcnow, comment='下单时间')

    # 关系定义
    customer = relationship('User', foreign_keys=[customer_id], back_populates='orders')
    companion = relationship('User', foreign_keys=[companion_id], back_populates='companion_orders')
    service_type = relationship('ServiceType', back_populates='orders')
    status = relationship('OrderStatus', back_populates='orders')
    locations = relationship('Location', back_populates='order')
    alerts = relationship('Alert', back_populates='order')
    feedback = relationship('Feedback', back_populates='order', uselist=False)

    def __repr__(self):
        return f'<ServiceOrder {self.id}>'


    @classmethod
    def get_by_id(cls, order_id):
        """通过ID获取订单"""
        return cls.query.get(order_id)

    @classmethod
    def get_by_customer(cls, customer_id):
        """获取客户的所有订单"""
        return cls.query.filter_by(customer_id=customer_id).all()

    @classmethod
    def get_by_companion(cls, companion_id):
        """获取陪伴者的所有订单"""
        return cls.query.filter_by(companion_id=companion_id).all()