from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, ForeignKey
from sqlalchemy.dialects.mysql import DECIMAL, VARCHAR, BIGINT, BINARY
from uuid_extensions import uuid7

from . import Base


class Companion(Base):
    "陪伴者Model"
    __tablename__ = 'companions'


    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('users.id', ondelete='CASCADE'), unique=True, primary_key=True, comment='用户ID(关联users.id)')
    uuid: Mapped[bytes] = mapped_column(BINARY(16), unique=True, default=lambda: uuid7().bytes, comment='陪伴者UUID')
    certification_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('certifications.id', ondelete='CASCADE'), unique=True, nullable=False, comment='认证ID(关联certifications.id)')
    service_count: Mapped[int] = mapped_column(Integer, default=0, comment='服务次数')
    avg_rating: Mapped[float] = mapped_column(DECIMAL(3, 2), default=0.00, comment='平均评分')

    user = relationship('User', back_populates='companions')
    certification = relationship('Certification', back_populates='companions')
    skills = relationship('CompanionSkill', back_populates='companion')
    service_orders = relationship('ServiceOrder', back_populates='companion')
    feedbacks = relationship('Feedback', back_populates='companion', lazy='dynamic')

    def __init__(self, user_id: int, certification_id: str):
        self.id = user_id
        self.certification_id = certification_id

    def __repr__(self):
        return (f'<Companion id={self.user_id} uuid={self.uuid_str(self.uuid)}'
                f'certification_id={self.certification_id} service_count={self.service_count}'
                f'avg_rating={self.avg_rating}>')
