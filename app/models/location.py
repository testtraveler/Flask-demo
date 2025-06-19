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

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    uuid: Mapped[bytes] = mapped_column(BINARY(16), unique=True, default=lambda: uuid7().bytes)
    user_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('users.id', onupdate='CASCADE', ondelete='CASCADE'), nullable=False)
    order_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('service_orders.id', onupdate='CASCADE', ondelete='CASCADE'), nullable=True)
    latitude: Mapped[float] = mapped_column(DECIMAL(9, 6), nullable=False)
    longitude: Mapped[float] = mapped_column(DECIMAL(9, 6), nullable=False)
    recorded_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=mysql_timestamp())

    user = relationship('User', back_populates='locations')
    order = relationship('ServiceOrder', back_populates='location')

    def __init__(self, user_id: int, order_id: int, latitude: float, longitude: float):
        self.user_id = user_id
        self.order_id = order_id
        self.latitude = latitude
        self.longitude = longitude

    def __repr__(self):
        return f'<Location {self.latitude}, {self.longitude}>'
