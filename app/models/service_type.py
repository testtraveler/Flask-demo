from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.mysql import BIGINT, TEXT, BINARY, VARCHAR
from uuid_extensions import uuid7
from typing import Optional
from . import Base


class ServiceType(Base):
    "服务类型Model"
    __tablename__ = 'service_types'

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True, comment='服务类型ID')
    uuid: Mapped[bytes] = mapped_column(BINARY(16), unique=True, default=lambda: uuid7().bytes, comment='服务类型UUID')
    name: Mapped[str] = mapped_column(VARCHAR(255), unique=True, nullable=False, comment='服务类型名称')
    description: Mapped[str] = mapped_column(TEXT, nullable=True, comment='服务类型描述')

    service_orders = relationship('ServiceOrder', back_populates='service_type')
    companion_skills = relationship('CompanionSkill', back_populates='service_type')

    def __init__(self, name: str, description: Optional[str] = None):
        self.name = name
        self.description = description

    def __repr__(self):
        return (f'<ServiceType {self.name} uuid={self.uuid_str}'
                f' description={self.description}>')
    