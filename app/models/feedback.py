from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, ForeignKey, CheckConstraint
from sqlalchemy.dialects.mysql import BIGINT, TEXT, TIMESTAMP, BINARY
from datetime import datetime
from uuid_extensions import uuid7
from ..utils import mysql_timestamp

from . import Base


class Feedback(Base):
    "服务反馈Model"
    __tablename__ = 'feedbacks'

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    uuid: Mapped[bytes] = mapped_column(BINARY(16), unique=True, default=lambda: uuid7().bytes)
    order_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('service_orders.id', onupdate='CASCADE', ondelete='CASCADE'), unique=True, nullable=False)
    companion_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('companions.id', onupdate='CASCADE', ondelete='CASCADE'), nullable=False)
    rating: Mapped[int] = mapped_column(Integer, CheckConstraint('rating BETWEEN 1 AND 5'))
    comment: Mapped[str] = mapped_column(TEXT)
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=mysql_timestamp())

    order = relationship('ServiceOrder', back_populates='feedback')
    companion = relationship('Companion', foreign_keys=[companion_id], back_populates='feedbacks')

    def __init__(self, order_id: int, rating: int, comment: str):
        self.order_id = order_id
        self.rating = rating
        self.comment = comment

    def __repr__(self):
        return f'<Feedback {self.rating}>'
    
