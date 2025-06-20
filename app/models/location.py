from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey
from sqlalchemy.dialects.mysql import BIGINT, DECIMAL, VARCHAR, TIMESTAMP, BINARY
from datetime import datetime
from uuid_extensions import uuid7
from ..utils import mysql_timestamp

from . import Base


class Location(Base):
    "实时位置Model"
    __tablename__ = 'locations'

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True, comment='实时位置ID')
    uuid: Mapped[bytes] = mapped_column(BINARY(16), unique=True, default=lambda: uuid7().bytes, comment='实时位置UUID')
    user_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('users.id', ondelete='CASCADE'), unique=True, nullable=False, comment='用户ID(关联users.id)')
    order_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('service_orders.id', ondelete='CASCADE'), unique=True, nullable=True, comment='服务订单ID(关联service_orders.id)')
    latitude: Mapped[float] = mapped_column(DECIMAL(9, 6), nullable=False, comment='纬度')
    longitude: Mapped[float] = mapped_column(DECIMAL(9, 6), nullable=False, comment='经度')
    recorded_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=mysql_timestamp(), comment='记录时间')

    user = relationship('User', back_populates='locations')
    service_order = relationship('ServiceOrder', back_populates='location')

    def __init__(self, user_id: int, order_id: int, latitude: float, longitude: float):
        self.user_id = user_id
        self.order_id = order_id
        self.latitude = latitude
        self.longitude = longitude

    def __repr__(self):
        return (f'<Location {self.id} uuid={self.uuid_str}'
                f' user_id={self.user_id} order_id={self.order_id}'
                f' latitude={self.latitude} longitude={self.longitude}'
                f' recorded_at={self.recorded_at}>')
