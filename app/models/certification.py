from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer
from sqlalchemy.dialects.mysql import VARCHAR, BIGINT, BINARY
from uuid_extensions import uuid7

from . import Base


class Certification(Base):
    "证书Model"
    __tablename__ = 'certifications'

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True, comment='证书ID(自增)')
    uuid: Mapped[bytes] = mapped_column(BINARY(16), unique=True, default=lambda: uuid7().bytes, comment='证书UUID(唯一)')
    name: Mapped[str] = mapped_column(VARCHAR(100), nullable=False, comment='证书名称')
    description: Mapped[str] = mapped_column(VARCHAR(255), nullable=True, comment='证书描述')

    companions = relationship('Companion', back_populates='certification')

    def __init__(self, name: str, description: str = None):
        self.name = name
        self.description = description

    def __repr__(self):
        return (f'<Certification id={self.id} uuid={self.uuid_str(self.uuid)}'
                f' name={self.name} description={self.description}>')
