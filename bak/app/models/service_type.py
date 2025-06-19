"""老年陪伴服务系统 - 服务类型模型"""
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy import Column, String, Text
from sqlalchemy.orm import relationship
from . import BaseModel

class ServiceType(BaseModel):
    """服务类型模型，对应service_types表"""
    __tablename__ = 'service_types'

    id = Column(BIGINT(unsigned=True), primary_key=True, autoincrement=True, comment='服务类型ID')
    name = Column(String(50), unique=True, nullable=False, comment='服务名称')
    description = Column(Text, comment='服务详细描述')

    # 关系定义
    orders = relationship('ServiceOrder', back_populates='service_type')
    companion_skills = relationship('CompanionSkill', back_populates='service_type')

    def __repr__(self):
        return f'<ServiceType {self.name}>'

    @classmethod
    def get_by_id(cls, type_id):
        """通过ID获取服务类型"""
        return cls.query.get(type_id)

    @classmethod
    def get_by_name(cls, name):
        """通过名称获取服务类型"""
        return cls.query.filter_by(name=name).first()

    @classmethod
    def get_all(cls):
        """获取所有服务类型"""
        return cls.query.all()

