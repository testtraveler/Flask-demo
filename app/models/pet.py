from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey
from sqlalchemy.dialects.mysql import VARCHAR, TEXT, BIGINT, BINARY
from uuid_extensions import uuid7

from . import Base


class Pet(Base):
    "宠物Model"
    __tablename__ = 'pets'

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True, comment='宠物ID')
    uuid: Mapped[bytes] = mapped_column(BINARY(16), unique=True, default=lambda: uuid7().bytes, comment='宠物UUID')
    owner_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('users.id', ondelete='CASCADE'), unique=True, nullable=False, comment='宠物所有者ID(关联users.id)')
    name: Mapped[str] = mapped_column(VARCHAR(50), nullable=False, comment='宠物名称')
    pet_type: Mapped[str] = mapped_column(VARCHAR(20), nullable=False, comment='宠物类型')
    special_notes: Mapped[str] = mapped_column(TEXT, comment='特殊说明')

    owner = relationship('User', back_populates='pets')

    def __init__(self, owner_id: int, name: str, pet_type: str, special_notes: str):
        self.owner_id = owner_id
        self.name = name
        self.pet_type = pet_type
        self.special_notes = special_notes

    def __repr__(self):
        return (f'<Pet {self.id} uuid={self.uuid_str(self.uuid)}'
                f' owner_id={self.owner_id} name={self.name}'
                f' pet_type={self.pet_type} special_notes={self.special_notes}')
    