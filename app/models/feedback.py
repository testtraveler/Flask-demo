from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, CheckConstraint, event
from sqlalchemy.dialects.mysql import BIGINT, TEXT, TIMESTAMP, BINARY, SMALLINT
from sqlalchemy.sql import func
from datetime import datetime, timezone
from uuid_extensions import uuid7

from . import Base


class Feedback(Base):
    "服务反馈Model"
    __tablename__ = 'feedbacks'

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True, comment='反馈ID')
    uuid: Mapped[bytes] = mapped_column(BINARY(16), unique=True, default=lambda: uuid7().bytes, comment='反馈UUID')
    user_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('users.id', ondelete='CASCADE'), nullable=False, comment='用户ID(关联users.id)')
    companion_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('companions.id', ondelete='CASCADE'), nullable=False, comment='陪伴者ID(关联companions.id)')
    order_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('service_orders.id', ondelete='CASCADE'), unique=True, nullable=False, comment='服务订单ID(关联service_orders.id)')
    rating: Mapped[int] = mapped_column(SMALLINT, CheckConstraint('rating BETWEEN 1 AND 5'), nullable=False, comment='评分(1-5)')
    comment: Mapped[str] = mapped_column(TEXT, nullable=False, comment='评论内容')
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.current_timestamp(), comment='创建时间')

    user = relationship('User', back_populates='feedbacks')
    companions = relationship('Companion', back_populates='feedbacks')
    service_order = relationship('ServiceOrder', back_populates='feedback')

    def __init__(self, user_id: int, companion_id: int, order_id: int, rating: int, comment: str):
        self.user_id = user_id
        self.companion_id = companion_id
        self.order_id = order_id
        self.rating = rating
        self.comment = comment

    def __repr__(self):
        return (f'<Feedback {self.id} uuid={self.uuid_str}'
                f' user_id={self.user_id} companion_id={self.companion_id}'
                f' order_id={self.order_id} rating={self.rating}'
                f' created_at={self.created_at} comment={self.comment}>')
    
# @event.listens_for(Feedback, 'before_insert')
# def validate_scheduled_time(mapper, connection, target):
#     # 获取数据库当前时间
#     current_time = connection.scalar(func.current_timestamp())
    
#     # 确保都是时区敏感的UTC时间
#     if target.scheduled_time.tzinfo is None:
#         target.scheduled_time = target.scheduled_time.replace(tzinfo=timezone.utc)
    
#     if current_time.tzinfo is None:
#         current_time = current_time.replace(tzinfo=timezone.utc)
    
#     # 比较
#     if target.scheduled_time <= current_time:
#         raise ValueError("预定时间必须晚于当前时间")