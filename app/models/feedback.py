from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey, CheckConstraint
from sqlalchemy.dialects.mysql import BIGINT, TEXT, TIMESTAMP, BINARY, SMALLINT
from sqlalchemy.sql import func
from datetime import datetime
from uuid_extensions import uuid7

from . import Base


class Feedback(Base):
    "服务反馈Model"
    __tablename__ = 'feedbacks'

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True, comment='反馈ID')
    uuid: Mapped[bytes] = mapped_column(BINARY(16), unique=True, default=lambda: uuid7().bytes, comment='反馈UUID')
    order_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('service_orders.id', ondelete='CASCADE'), unique=True, nullable=False, comment='服务订单ID(关联service_orders.id)')
    companion_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('companions.id', ondelete='CASCADE'), unique=True, nullable=False, comment='陪伴者ID(关联companions.id)')
    rating: Mapped[int] = mapped_column(SMALLINT, CheckConstraint('rating BETWEEN 1 AND 5'), nullable=False, comment='评分(1-5)')
    comment: Mapped[str] = mapped_column(TEXT, nullable=False, comment='评论内容')
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.current_timestamp(), comment='创建时间')

    service_order = relationship('ServiceOrder', back_populates='feedback')
    companion = relationship('Companion', back_populates='feedbacks')

    def __init__(self, order_id: int, rating: int, comment: str):
        self.order_id = order_id
        self.rating = rating
        self.comment = comment

    def __repr__(self):
        return (f'<Feedback {self.id} uuid={self.uuid_str}'
                f' order_id={self.order_id} companion_id={self.companion_id}'
                f' rating={self.rating} comment={self.comment}'
                f' created_at={self.created_at}>')
    
