from sqlalchemy.orm import Mapped, mapped_column, relationship, validates
from sqlalchemy.exc import DataError
from sqlalchemy import TIMESTAMP, ForeignKey, event
from sqlalchemy.sql import func
from sqlalchemy.dialects.mysql import VARCHAR, BOOLEAN, BIGINT, BINARY
from datetime import datetime
from uuid_extensions import uuid7
from ..utils.validation import validate_mac_address

from . import Base


class DeviceRegistry(Base):
    "设备注册Model"
    __tablename__ = 'device_registry'

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True, comment='设备ID')
    uuid: Mapped[bytes] = mapped_column(BINARY(16), unique=True, default=lambda: uuid7().bytes, comment='设备UUID')
    user_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('users.id', ondelete='CASCADE'), unique=True, nullable=False, comment='用户ID(关联users.id)')
    device_type: Mapped[str] = mapped_column(VARCHAR(20), nullable=False, comment='设备类型')
    mac_address: Mapped[str] = mapped_column(VARCHAR(17), unique=True, nullable=False, comment='MAC地址')
    is_active: Mapped[bool] = mapped_column(BOOLEAN, default=True, nullable=False, comment='是否激活')
    registered_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.current_timestamp(), comment='注册时间')
    last_active: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.current_timestamp(), comment='最后活跃时间')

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
        return (f'<Device {self.id} uuid={self.uuid_str}'
                f'user_id={self.user_id} device_type={self.device_type}'
                f'mac_address={self.mac_address} is_active={self.is_active}'
                f'registered_at={self.registered_at} last_active={self.last_active}>')
    
@event.listens_for(DeviceRegistry.is_active, 'set')
def update_last_active(target, value, oldvalue, initiator):
    """Update last_active when is_active changes from True to False"""
    if oldvalue is True and value is False:
        target.last_active = func.current_timestamp()