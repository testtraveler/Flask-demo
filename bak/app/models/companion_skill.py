"""老年陪伴服务系统 - 陪伴者技能模型"""
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy import Column, Integer, ForeignKey, String
from sqlalchemy.orm import relationship
from . import BaseModel

class CompanionSkill(BaseModel):
    """陪伴者技能模型，对应companion_skills表"""
    __tablename__ = 'companion_skills'

    companion_id = Column(String(36), ForeignKey('companions.user_id'), primary_key=True, comment='陪伴者ID')
    service_type_id = Column(BIGINT(unsigned=True), ForeignKey('service_types.id'), primary_key=True, comment='服务类型ID')
    proficiency_level = Column(Integer, default=1, comment='技能熟练度(1-5级)')

    # 关系定义
    companion = relationship('Companion', back_populates='skills')
    service_type = relationship('ServiceType', back_populates='companion_skills')

    def __repr__(self):
        return f'<CompanionSkill {self.companion_id}-{self.service_type_id}>'

    @classmethod
    def get_by_companion(cls, companion_id):
        """获取陪伴者的所有技能"""
        return cls.query.filter_by(companion_id=companion_id).all()

    @classmethod
    def get_by_service_type(cls, service_type_id):
        """获取具备某服务类型的所有陪伴者"""
        return cls.query.filter_by(service_type_id=service_type_id).all()

    @classmethod
    def get_skill(cls, companion_id, service_type_id):
        """获取特定陪伴者的特定技能"""
        return cls.query.filter_by(companion_id=companion_id, service_type_id=service_type_id).first()
