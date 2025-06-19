"""老年陪伴服务系统 - 陪伴者模型"""
from app.db import db
from sqlalchemy import Column, String, Integer, DECIMAL
from sqlalchemy.orm import relationship
from . import BaseModel

class Companion(BaseModel):
    """陪伴者模型，对应companions表"""
    __tablename__ = 'companions'

    user_id = Column(String(36), db.ForeignKey('users.id'), primary_key=True, comment='陪伴者用户ID')
    certification_id = Column(String(50), unique=True, comment='资质证书编号')
    service_count = Column(Integer, default=0, comment='累计服务次数')
    avg_rating = Column(DECIMAL(3, 2), default=0.00, comment='平均评分(0-5分)')

    # 关系定义
    user = relationship('User', back_populates='companion_profile')
    skills = relationship('CompanionSkill', back_populates='companion')
    orders = relationship('ServiceOrder', back_populates='companion')
    feedbacks = relationship('Feedback', back_populates='companion')

    def __repr__(self):
        return f'<Companion {self.user_id}>'

    @classmethod
    def get_by_user_id(cls, user_id):
        """通过用户ID获取陪伴者"""
        return cls.query.get(user_id)

    def add_service_count(self, count=1):
        """增加服务次数"""
        self.service_count += count
        db.session.commit()
