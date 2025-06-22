from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, TIMESTAMP, ForeignKey
from sqlalchemy.dialects.mysql import BIGINT, BOOLEAN, BINARY, SMALLINT
from sqlalchemy.sql import func
from datetime import datetime, timezone
from uuid_extensions import uuid7


from . import Base


class HealthMetric(Base):
    "健康监测Model"
    __tablename__ = 'health_metrics'

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True, comment='健康监测ID')
    uuid: Mapped[bytes] = mapped_column(BINARY(16), unique=True, default=lambda: uuid7().bytes, comment='健康监测UUID')
    user_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('users.id', ondelete='CASCADE'), nullable=False, comment='用户ID')
    device_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('device_registry.id', ondelete='CASCADE'), nullable=False, comment='设备ID')
    heart_rate: Mapped[int] = mapped_column(SMALLINT, comment='心率')
    systolic_pressure: Mapped[int] = mapped_column(SMALLINT, comment='收缩压')
    diastolic_pressure: Mapped[int] = mapped_column(SMALLINT, comment='舒张压')

    fall_detected: Mapped[bool] = mapped_column(BOOLEAN, default=False, comment='是否发生跌倒')
    recorded_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.current_timestamp(), comment='记录时间')

    user = relationship('User', back_populates='health_metrics')
    device = relationship('DeviceRegistry', back_populates='health_metrics')

    def __init__(self, user_id: int, device_id: int, heart_rate: int, systolic_pressure: int, diastolic_pressure: int, fall_detected: bool):
        self.user_id = user_id
        self.device_id = device_id
        self.heart_rate = heart_rate
        self.systolic_pressure = systolic_pressure
        self.diastolic_pressure = diastolic_pressure
        self.fall_detected = fall_detected

    def __repr__(self):
        return (f'<HealthMetric {self.user_id} uuid={self.uuid_str}'
                f' user_id={self.user_id} device_id={self.device_id}'
                f' systolic_pressure={self.systolic_pressure} diastolic_pressure={self.diastolic_pressure}'
                f' heart_rate={self.heart_rate} fall_detected={self.fall_detected}'
                f' recorded_at={self.recorded_at}>')
    
