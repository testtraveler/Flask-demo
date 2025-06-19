from sqlalchemy.orm import Mapped, mapped_column, relationship, validates
from sqlalchemy.exc import DataError
from sqlalchemy import TIMESTAMP, ForeignKey
from sqlalchemy.dialects.mysql import VARCHAR, BOOLEAN, BIGINT, BINARY
from datetime import datetime
from uuid_extensions import uuid7
from ..utils import mysql_timestamp
from ..utils.validation import validate_mac_address

from . import Base


class DeviceRegistry(Base):
    "设备注册Model"
    __tablename__ = 'device_registry'

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    uuid: Mapped[bytes] = mapped_column(BINARY(16), unique=True, default=lambda: uuid7().bytes)
    user_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('users.id', onupdate='CASCADE', ondelete='CASCADE'), nullable=False)
    device_type: Mapped[str] = mapped_column(VARCHAR(20), nullable=False)
    mac_address: Mapped[str] = mapped_column(VARCHAR(17), unique=True, nullable=False)
    is_active: Mapped[bool] = mapped_column(BOOLEAN, default=True, nullable=False)
    registered_at: Mapped[datetime] = mapped_column(TIMESTAMP, default=mysql_timestamp(), nullable=False)
    last_active: Mapped[datetime] = mapped_column(TIMESTAMP)

    user = relationship('User', back_populates='devices')
    health_metrics = relationship('HealthMetric', back_populates='device')

    def __init__(self, user_id: int, device_type: str, mac_address: str):
        self.user_id = user_id
        self.device_type = device_type
        self.mac_address = mac_address


    @validates('mac_address')
    def validate_mac_address(self, key, mac_address: str):
        if not validate_mac_address(mac_address):
            raise DataError(f'Invalid MAC address format: {mac_address}')
        return mac_address

    def __repr__(self):
        return f'<Device {self.device_type}>'
    