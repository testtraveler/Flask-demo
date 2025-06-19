from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, ForeignKey
from sqlalchemy.dialects.mysql import BIGINT, VARCHAR, TIMESTAMP, BINARY
from datetime import datetime
from uuid_extensions import uuid7
from ..utils import mysql_timestamp

from . import Base


class Alert(Base):
    "告警Model"
    __tablename__ = 'alerts'


    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    uuid: Mapped[bytes] = mapped_column(BINARY(16), unique=True, default=lambda: uuid7().bytes)
    user_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('users.id', onupdate='CASCADE', ondelete='CASCADE'), nullable=False)
    order_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('service_orders.id', onupdate='CASCADE', ondelete='CASCADE'), nullable=True)
    alert_type: Mapped[str] = mapped_column(VARCHAR(20), nullable=False)
    message: Mapped[str] = mapped_column(VARCHAR(255), nullable=False)
    severity: Mapped[int] = mapped_column(Integer, default=1)
    triggered_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=mysql_timestamp())
    resolved_at: Mapped[datetime] = mapped_column(TIMESTAMP)

    user = relationship('User', back_populates='alerts')
    order = relationship('ServiceOrder', back_populates='alerts')

    def __init__(self, user_id: int, order_id: int, alert_type: str, message: str,
                 severity: int = 1):
        self.user_id = user_id
        self.order_id = order_id
        self.alert_type = alert_type
        self.message = message
        self.severity = severity

    def __repr__(self):
        return f'<Alert {self.alert_type}>'
