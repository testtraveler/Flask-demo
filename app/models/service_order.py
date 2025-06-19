from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, func, ForeignKey
from sqlalchemy.dialects.mysql import VARCHAR, TIMESTAMP, BIGINT, BINARY
from datetime import datetime
from uuid_extensions import uuid7
from ..utils import mysql_timestamp

from . import Base


class ServiceOrder(Base):
    "业务Model"
    __tablename__ = 'service_orders'

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    uuid: Mapped[bytes] = mapped_column(BINARY(16), unique=True, default=lambda: uuid7().bytes)
    customer_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('users.id', onupdate='CASCADE', ondelete='CASCADE'), nullable=False)
    companion_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('companions.id', onupdate='CASCADE', ondelete='CASCADE'), nullable=True)
    service_type_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('service_types.id', onupdate='CASCADE', ondelete='CASCADE'), nullable=False)
    order_status_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('order_statuses.id', onupdate='CASCADE', ondelete='CASCADE'), nullable=False)
    scheduled_time: Mapped[datetime] = mapped_column(TIMESTAMP, nullable=False)
    duration_minutes: Mapped[int] = mapped_column(Integer, nullable=False)
    address: Mapped[str] = mapped_column(VARCHAR(255), nullable=False)
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=mysql_timestamp())

    customer = relationship('User', foreign_keys=[customer_id], back_populates='orders')
    companion = relationship('Companion', foreign_keys=[companion_id], back_populates='orders')
    service_type = relationship('ServiceType', back_populates='orders')
    status = relationship('OrderStatus', back_populates='orders')
    location = relationship('Location', back_populates='order', uselist=False)
    feedback = relationship('Feedback', back_populates='order', uselist=False)
    alerts = relationship('Alert', back_populates='order')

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
        return f'<Order {self.id}>'
