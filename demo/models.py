# models.py
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy import event

db = SQLAlchemy()

class UserRole(db.Model):
    __tablename__ = 'user_roles'
    id = db.Column(db.BigInteger, primary_key=True)
    role_name = db.Column(db.String(20), unique=True, nullable=False)
    
    # 定义索引但不包含comment
    __table_args__ = (
        db.Index('idx_role_name', 'role_name', unique=True),
    )

    # 定义与User模型的关系
    users = db.relationship('User', backref='role', lazy=True)

class User(db.Model):
    __tablename__ = 'users'
    id = db.Column(db.Integer, primary_key=True)
    user_role_id = db.Column(db.BigInteger, db.ForeignKey('user_roles.id'))

# 事件监听：在表创建后为索引添加注释
@event.listens_for(UserRole.__table__, "after_create")
def add_index_comment(target, connection, **kw):
    # 仅针对MySQL数据库执行
    if connection.dialect.name == 'mysql':
        connection.execute(
            "ALTER TABLE user_roles "
            "ADD CONSTRAINT idx_role_name UNIQUE (role_name) COMMENT '角色名索引'"
        )
