from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, TIMESTAMP, ForeignKey
from sqlalchemy.dialects.mysql import BIGINT, VARCHAR, BOOLEAN, BINARY
from datetime import datetime, timezone
from uuid_extensions import uuid7
from ..utils import mysql_timestamp

from . import Base


class HealthMetric(Base):
    "健康监测Model"
    __tablename__ = 'health_metrics'

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    uuid: Mapped[bytes] = mapped_column(BINARY(16), unique=True, default=lambda: uuid7().bytes)
    user_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('users.id', onupdate='CASCADE', ondelete='CASCADE'), nullable=False)
    device_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('device_registry.id', onupdate='CASCADE', ondelete='CASCADE'), nullable=False)
    heart_rate: Mapped[int] = mapped_column(Integer)
    blood_pressure: Mapped[str] = mapped_column(VARCHAR(10))
    fall_detected: Mapped[bool] = mapped_column(BOOLEAN, default=False)
    recorded_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=mysql_timestamp())

    user = relationship('User', back_populates='health_metrics')
    device = relationship('DeviceRegistry', back_populates='health_metrics')

    def __init__(self, user_id: int, device_id: int, heart_rate: int, blood_pressure: str,
                 fall_detected: bool):
        self.user_id = user_id
        self.device_id = device_id
        self.heart_rate = heart_rate
        self.blood_pressure = blood_pressure
        self.fall_detected = fall_detected

    def __repr__(self):
        return f'<HealthMetric {self.user_id}>'
    
