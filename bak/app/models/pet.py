"""老年陪伴服务系统 - 宠物模型"""
from app.db import db
from sqlalchemy import Column, String, Text
from sqlalchemy.orm import relationship
from . import BaseModel

class Pet(BaseModel):
    """宠物模型，对应pets表"""
    __tablename__ = 'pets'

    id = Column(String(36), primary_key=True, comment='宠物唯一标识（UUID）')
    owner_id = Column(String(36), db.ForeignKey('users.id'), nullable=False, comment='主人用户ID')
    name = Column(String(50), nullable=False, comment='宠物昵称')
    pet_type = Column(String(20), nullable=False, comment='宠物类型(猫/狗等)')
    special_notes = Column(Text, comment='特殊注意事项')

    # 关系定义
    owner = relationship('User', back_populates='pets')

    def __repr__(self):
        return f'<Pet {self.name} ({self.pet_type})>'


    @classmethod
    def get_by_id(cls, pet_id):
        """通过ID获取宠物"""
        return cls.query.get(pet_id)

    @classmethod
    def get_by_owner(cls, owner_id):
        """获取用户的所有宠物"""
        return cls.query.filter_by(owner_id=owner_id).all()
