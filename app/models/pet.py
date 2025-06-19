from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey
from sqlalchemy.dialects.mysql import VARCHAR, TEXT, BIGINT, BINARY
from uuid_extensions import uuid7

from . import Base


class Pet(Base):
    "宠物Model"
    __tablename__ = 'pets'

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True)
    uuid: Mapped[bytes] = mapped_column(BINARY(16), unique=True, default=lambda: uuid7().bytes)
    owner_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('users.id', ondelete='CASCADE', onupdate='CASCADE'), nullable=False)
    name: Mapped[str] = mapped_column(VARCHAR(50), nullable=False)
    pet_type: Mapped[str] = mapped_column(VARCHAR(20), nullable=False)
    special_notes: Mapped[str] = mapped_column(TEXT)

    owner = relationship('User', back_populates='pets')

    def __init__(self, owner_id: int, name: str, pet_type: str, special_notes: str):
        self.owner_id = owner_id
        self.name = name
        self.pet_type = pet_type
        self.special_notes = special_notes

    def __repr__(self):
        return f'<Pet {self.name}>'
    