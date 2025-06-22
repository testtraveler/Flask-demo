from sqlalchemy.dialects.mysql import BIGINT, CHAR, VARCHAR, BOOLEAN, TIMESTAMP, BINARY
from sqlalchemy.orm import Mapped, mapped_column, relationship, validates
from sqlalchemy.exc import DataError
from sqlalchemy.sql import func
from sqlalchemy import ForeignKey
from datetime import datetime
from uuid_extensions import uuid7
from ..utils.validation import validate_phone_number

from . import Base


class User(Base):
    "用户Model"
    __tablename__ = 'users'
    
    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True, comment='用户ID')
    uuid: Mapped[bytes] = mapped_column(BINARY(16), unique=True, default=lambda: uuid7().bytes, comment='用户UUID')
    user_role_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('user_roles.id', ondelete='CASCADE'), nullable=False, comment='用户角色ID(关联user_roles.id)')
    password_hash: Mapped[str] = mapped_column(CHAR(64), nullable=False, comment='密码哈希值')
    password_salt: Mapped[str] = mapped_column(CHAR(64), nullable=False, comment='密码盐值')
    phone_number: Mapped[str] = mapped_column(VARCHAR(15), unique=True, nullable=True, comment='手机号')
    email: Mapped[str] = mapped_column(VARCHAR(100), unique=True, nullable=True, comment='邮箱')
    full_name: Mapped[str] = mapped_column(VARCHAR(100), nullable=False, comment='用户全名')
    created_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.current_timestamp(), comment='创建时间')
    updated_at: Mapped[datetime] = mapped_column(TIMESTAMP, server_default=func.current_timestamp(), onupdate=func.current_timestamp(), comment='更新时间')
    is_verified: Mapped[bool] = mapped_column(BOOLEAN, default=False, comment='是否已验证邮箱')

    role = relationship('UserRole', back_populates='users')
    companions = relationship('Companion', uselist=False, back_populates='user')
    pets = relationship('Pet', back_populates='owners')
    devices = relationship('DeviceRegistry', back_populates='user')
    service_orders = relationship('ServiceOrder', back_populates='customer')
    locations = relationship('Location', back_populates='user')
    health_metrics = relationship('HealthMetric', back_populates='user')
    alerts = relationship('Alert', back_populates='user')
    feedbacks = relationship('Feedback', back_populates='user')

    def __init__(self, user_role_id: int, phone_number: str, email: str, password_hash: str, password_salt: str, full_name: str,
                 ):
        self.user_role_id = user_role_id
        self.phone_number = phone_number
        self.email = email
        self.password_hash = password_hash
        self.password_salt = password_salt
        self.full_name = full_name
        
    @validates('phone_number')
    def validate_phone_number(self, key, phone_number):
        """使用utils/validation.py中的验证逻辑"""
        if phone_number is not None and not validate_phone_number(phone_number):
            raise DataError(f"Invalid phone number format: {phone_number}")
        return phone_number

    def __repr__(self):
        return (f'<User {self.id} uuid={self.uuid_str}'
                f' password_hash={self.password_hash} password_salt={self.password_salt}'
                f' role_id={self.user_role_id} full_name={self.full_name}'
                f' email={self.email} phone_number={self.phone_number}'
                f' is_verified={self.is_verified} created_at={self.created_at}'
                f' updated_at={self.updated_at}>')
