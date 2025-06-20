from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import ForeignKey
from sqlalchemy.dialects.mysql import BIGINT, BINARY, ENUM
from uuid_extensions import uuid7

from . import Base


class CompanionSkill(Base):
    "陪伴者技能Model"
    __tablename__ = 'companion_skills'

    uuid: Mapped[bytes] = mapped_column(BINARY(16), unique=True, default=lambda: uuid7().bytes, comment='技能UUID(唯一)')
    companion_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('companions.id', ondelete='CASCADE'), primary_key=True, comment='技能ID(关联companions.id)')
    service_type_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('service_types.id', ondelete='CASCADE'), primary_key=True, comment='服务类型ID(关联service_types.id)')
    proficiency_level: Mapped[str] = mapped_column(ENUM('Inexperienced','Competent', 'Skilled', 'Advanced', 'Expert'), default='Inexperienced', nullable=False, comment='熟练度(Inexperienced, Competent, Skilled, Advanced, Expert)')

    companion = relationship('Companion', back_populates='skills')
    service_type = relationship('ServiceType', back_populates='companion_skills')

    def __init__(self, companion_id: int, service_type_id: int, proficiency_level: str = 'Inexperienced'):
        self.companion_id = companion_id
        self.service_type_id = service_type_id
        self.proficiency_level = proficiency_level

    def __repr__(self):
        return (f'<CompanionSkill uuid={self.uuid_str(self.uuid)}'
                f' companion_id={self.companion_id} service_type_id={self.service_type_id}'
                f' proficiency_level={self.proficiency_level}>')

