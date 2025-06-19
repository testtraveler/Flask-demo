"""老年陪伴服务系统 - 用户角色模型"""
from app.db import db
from sqlalchemy.dialects.mysql import BIGINT
from sqlalchemy import Column, String
from sqlalchemy.orm import relationship
from . import BaseModel

class UserRole(BaseModel):
    """用户角色模型，对应user_roles表"""
    __tablename__ = 'user_roles'

    id = Column(BIGINT(unsigned=True), primary_key=True, autoincrement=True, comment='角色ID')
    role_name = Column(String(20), unique=True, nullable=False, comment='角色名(老人/家属/陪伴者)')

    # 关系定义
    users = relationship('User', back_populates='role')

    def __repr__(self):
        return f'<UserRole {self.role_name}>'

    @classmethod
    def get_by_name(cls, role_name):
        """通过角色名获取角色"""
        return cls.query.filter_by(role_name=role_name).first()

    @classmethod
    def get_by_id(cls, role_id):
        """通过ID获取角色"""
        return cls.query.get(role_id)


