from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, ForeignKey
from sqlalchemy.dialects.mysql import BIGINT, VARCHAR, TIMESTAMP, BINARY, ENUM
from datetime import datetime
from uuid_extensions import uuid7
from ..utils import mysql_timestamp

from . import Base


class Alert(Base):
    "告警Model"
    __tablename__ = 'alerts'


    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True, comment='告警ID')
    uuid: Mapped[bytes] = mapped_column(BINARY(16), unique=True, default=lambda: uuid7().bytes, comment='告警唯一标识')
    user_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('users.id', ondelete='CASCADE'), nullable=False, comment='用户ID(关联 users.id)')
    service_order_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('service_orders.id', ondelete='CASCADE'), nullable=True, comment='订单ID(关联 service_orders.id, optional)')
    alert_type: Mapped[str] = mapped_column(ENUM('System', 'Service', 'Billing', 'Security'), nullable=False, comment='告警类型(System/Service/Billing/Security)')
    message: Mapped[str] = mapped_column(VARCHAR(512), nullable=False, comment='告警信息')
    severity: Mapped[str] = mapped_column(ENUM('Low', 'Medium', 'High', 'Critical'), default='Medium', comment='告警严重程度(Low/Medium/High/Critical)')
    triggered_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=mysql_timestamp(), nullable=False, comment='触发时间')
    resolved_at: Mapped[datetime] = mapped_column(TIMESTAMP, nullable=True, comment='解决时间')

    user = relationship('User', back_populates='alerts')
    service_order = relationship('ServiceOrder', back_populates='alerts')

    def __init__(self, user_id: int, service_order_id: int, alert_type: str, message: str,
                severity: str = 'Medium'):
        self.user_id = user_id
        self.service_order_id = service_order_id
        self.alert_type = alert_type
        self.message = message
        self.severity = severity


    def __repr__(self):
        return (f'<Alert id={self.id} uuid={self.uuid_str(self.uuid)} user_id={self.user_id} '
                f'service_order_id={self.service_order_id} alert_type={self.alert_type} '
                f'severity={self.severity} triggered_at={self.triggered_at} '
                f'resolved_at={self.resolved_at} message="{self.message}">')
