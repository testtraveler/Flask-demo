from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, ForeignKey
from sqlalchemy.dialects.mysql import BIGINT, BINARY
from uuid_extensions import uuid7

from . import Base


class CompanionSkill(Base):
    "陪伴者技能Model"
    __tablename__ = 'companion_skills'

    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('companions.id', onupdate='CASCADE', ondelete='CASCADE'), primary_key=True)
    uuid: Mapped[bytes] = mapped_column(BINARY(16), unique=True, default=lambda: uuid7().bytes)
    service_type_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('service_types.id', onupdate='CASCADE', ondelete='CASCADE'), primary_key=True)
    proficiency_level: Mapped[int] = mapped_column(Integer, default=1)

    companion = relationship('Companion', back_populates='skills')
    service_type = relationship('ServiceType', back_populates='companion_skills')

    def __init__(self, companion_id: int, service_type_id: int, proficiency_level: int = 1):
        self.companion_id = companion_id
        self.service_type_id = service_type_id
        self.proficiency_level = proficiency_level

    def __repr__(self):
        return f'<CompanionSkill {self.companion_id} - {self.service_type_id}>'

