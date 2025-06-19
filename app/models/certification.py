from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer
from sqlalchemy.dialects.mysql import VARCHAR, BIGINT, BINARY
from uuid_extensions import uuid7

from . import Base


class Certification(Base):
    "认证Model"
    __tablename__ = 'certifications'

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    uuid: Mapped[bytes] = mapped_column(BINARY(16), unique=True, default=lambda: uuid7().bytes)
    name: Mapped[str] = mapped_column(VARCHAR(100), nullable=False)
    description: Mapped[str] = mapped_column(VARCHAR(255))

    companions = relationship('Companion', back_populates='certification', foreign_keys='Companion.certification_id')

    def __init__(self, name: str, description: str = None):
        self.name = name
        self.description = description

    def __repr__(self):
        return f'<Certification {self.name}>'
