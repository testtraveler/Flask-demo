from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.mysql import BIGINT, VARCHAR, BINARY
from uuid_extensions import uuid7

from . import Base


class UserRole(Base):
    "基础字典表Model"
    __tablename__ = 'user_roles'

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    uuid: Mapped[bytes] = mapped_column(BINARY(16), unique=True, default=lambda: uuid7().bytes)
    role_name: Mapped[str] = mapped_column(VARCHAR(20), unique=True, nullable=False)

    users = relationship('User', back_populates='role')

    def __init__(self, role_name: str):
        self.role_name = role_name

    def __repr__(self):
        return f'<UserRole {self.role_name}>'