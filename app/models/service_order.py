from sqlalchemy.orm import Mapped, mapped_column, relationship, object_session
from sqlalchemy import Integer, ForeignKey, event
from sqlalchemy.dialects.mysql import VARCHAR, TIMESTAMP, BIGINT, BINARY
from sqlalchemy.sql import func
from datetime import datetime, timezone
from uuid_extensions import uuid7

from . import Base


class ServiceOrder(Base):
    "服务订单Model"
    __tablename__ = 'service_orders'

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True, comment='服务订单ID')
    uuid: Mapped[bytes] = mapped_column(BINARY(16), unique=True, default=lambda: uuid7().bytes, comment='服务订单UUID')
    customer_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('users.id', ondelete='CASCADE'), nullable=False, comment='顾客ID(关联users.id)')
    companion_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('companions.id', ondelete='CASCADE'), nullable=False, comment='陪伴者ID(关联companions.id)')
    service_type_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('service_types.id', ondelete='CASCADE'), nullable=False, comment='服务类型ID(关联service_types.id)')
    order_status_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('order_statuses.id', ondelete='CASCADE'), nullable=False, comment='订单状态ID(关联order_statuses.id)')
    scheduled_time: Mapped[datetime] = mapped_column(TIMESTAMP, nullable=False, comment='预约时间')
    duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False, comment='服务时长(分钟)')
    address: Mapped[str] = mapped_column(VARCHAR(255), nullable=False, comment='服务地址')
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.current_timestamp(), comment='创建时间')
    completed_at: Mapped[datetime] = mapped_column(TIMESTAMP, nullable=True, comment='完成时间')

    customer = relationship('User', foreign_keys=[customer_id], back_populates='service_orders')
    companion = relationship('Companion', foreign_keys=[companion_id], back_populates='service_orders')
    service_type = relationship('ServiceType', back_populates='service_orders')
    status = relationship('OrderStatus', back_populates='service_orders')
    location = relationship('Location', back_populates='service_order', uselist=False)
    feedback = relationship('Feedback', back_populates='service_order', uselist=False)
    alerts = relationship('Alert', back_populates='service_order')

    def __init__(self, customer_id: int, companion_id: int, service_type_id: int, order_status_id: int, scheduled_time: datetime,
                 duration_minutes: int, address: str
                 ):
        self.customer_id = customer_id
        self.companion_id = companion_id
        self.service_type_id = service_type_id
        self.order_status_id = order_status_id
        self.scheduled_time = scheduled_time
        self.duration_minutes = duration_minutes
        self.address = address

    def __repr__(self):
        return (f'<ServiceOrder id={self.id} uuid={self.uuid_str}'
                f' customer_id={self.customer_id} companion_id={self.companion_id}'
                f' service_type_id={self.service_type_id} order_status_id={self.order_status_id}'
                f' scheduled_time={self.scheduled_time} duration_minutes={self.duration_minutes}'
                f' address="{self.address}" created_at={self.created_at}>')

@event.listens_for(ServiceOrder.order_status_id, 'set')
def set_completed_at_when_completed(target, value, oldvalue, initiator):
    # Get the session if it exists
    session = object_session(target)
    if session is None:
        return
    
    from .order_status import OrderStatus
    # Get the new status object
    new_status = session.get(OrderStatus, value)
    
    # If the new status is 'completed' and completed_at is not already set
    if new_status and new_status.status == 'completed' and target.completed_at is None:
        target.completed_at = func.current_timestamp()
        
@event.listens_for(ServiceOrder, 'before_insert')
def validate_scheduled_time(mapper, connection, target):
    # 获取数据库当前时间
    current_time = connection.scalar(func.current_timestamp())
    
    # 确保都是时区敏感的UTC时间
    if target.scheduled_time.tzinfo is None:
        target.scheduled_time = target.scheduled_time.replace(tzinfo=timezone.utc)
    
    if current_time.tzinfo is None:
        current_time = current_time.replace(tzinfo=timezone.utc)
    
    # 比较
    if target.scheduled_time <= current_time:
        raise ValueError("预定时间必须晚于当前时间")