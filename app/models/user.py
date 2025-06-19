from sqlalchemy.dialects.mysql import BIGINT, CHAR, VARCHAR, BOOLEAN, TIMESTAMP, BINARY
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates
from sqlalchemy.exc import DataError
from sqlalchemy import ForeignKey
from datetime import datetime
from uuid_extensions import uuid7
from ..utils import mysql_timestamp
from ..utils.validation import validate_phone_number

from . import Base


class User(Base):
    "用户核心表Model"
    __tablename__ = 'users'
    
    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    uuid: Mapped[bytes] = mapped_column(BINARY(16), unique=True, default=lambda: uuid7().bytes)
    user_role_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('user_roles.id', ondelete='CASCADE', onupdate='CASCADE'), nullable=False)
    phone_number: Mapped[str] = mapped_column(VARCHAR(15), unique=True, nullable=False)
    password_hash: Mapped[str] = mapped_column(CHAR(64), nullable=False)
    full_name: Mapped[str] = mapped_column(VARCHAR(100), nullable=False)
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=mysql_timestamp())
    updated_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=mysql_timestamp(), onupdate=mysql_timestamp())
    is_verified: Mapped[bool] = mapped_column(BOOLEAN, default=False)

    role = relationship('UserRole', back_populates='users')
    companions = relationship('Companion', uselist=False, back_populates='user')
    pets = relationship('Pet', back_populates='owner')
    devices = relationship('DeviceRegistry', back_populates='user')
    orders = relationship('ServiceOrder', back_populates='customer')
    locations = relationship('Location', back_populates='user')
    health_metrics = relationship('HealthMetric', back_populates='user')
    alerts = relationship('Alert', back_populates='user')

    def __init__(self, user_role_id: int, phone_number: str, password_hash: str, full_name: str,
                 ):
        self.user_role_id = user_role_id
        self.phone_number = phone_number
        self.password_hash = password_hash
        self.full_name = full_name
        
    @validates('phone_number')
    def validate_phone_number(self, key, phone_number):
        """使用utils/validation.py中的验证逻辑"""
        if not validate_phone_number(phone_number):
            raise DataError(f"Invalid phone number format: {phone_number}")
        return phone_number

    def __repr__(self):
        return f'<User {self.full_name}>'
