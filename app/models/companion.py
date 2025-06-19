from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy import Integer, ForeignKey
from sqlalchemy.dialects.mysql import DECIMAL, VARCHAR, BIGINT, BINARY
from uuid_extensions import uuid7

from . import Base


class Companion(Base):
    "陪伴者Model"
    __tablename__ = 'companions'


    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('users.id', ondelete='CASCADE'), unique=True, primary_key=True)
    uuid: Mapped[bytes] = mapped_column(BINARY(16), unique=True, default=lambda: uuid7().bytes)
    certification_id: Mapped[int] = mapped_column(BIGINT(unsigned=True), ForeignKey('certifications.id', ondelete='CASCADE'), unique=True, nullable=False)
    service_count: Mapped[int] = mapped_column(Integer, default=0)
    avg_rating: Mapped[float] = mapped_column(DECIMAL(3, 2), default=0.00)

    user = relationship('User', back_populates='companions')
    certification = relationship('Certification', back_populates='companions')
    skills = relationship('CompanionSkill', back_populates='companion')
    orders = relationship('ServiceOrder', foreign_keys='ServiceOrder.companion_id', back_populates='companion')
    feedbacks = relationship('Feedback', back_populates='companion', lazy='dynamic')

    def __init__(self, user_id: int, certification_id: str):
        self.id = user_id
        self.certification_id = certification_id

    def __repr__(self):
        return f'<Companion {self.user_id}>'
