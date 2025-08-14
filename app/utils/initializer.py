"""数据库初始化模块"""
from app.models.user_role import UserRole
from app.db import db_session

def init_default_roles():
    """初始化默认角色"""
    default_roles = ['admin', 'customer', 'companion', 'family']
    for role_name in default_roles:
        if not db_session.query(UserRole).filter_by(role_name=role_name).first():
            db_session.add(UserRole(role_name=role_name))
    db_session.commit()
