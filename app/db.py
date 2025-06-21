import click
from flask import current_app
from flask.cli import with_appcontext
from sqlalchemy import create_engine
from sqlalchemy.orm import scoped_session, sessionmaker
from app.models import Base
from app.configs import config_map

# 全局数据库对象
engine = None
db_session = None

def init_engine(app):
    """初始化数据库引擎和会话"""
    global engine, db_session
    config = config_map.get(app.config.get('ENV', 'development'))
    
    engine = create_engine(
        config.SQLALCHEMY_DATABASE_URI,
        echo=config.SQLALCHEMY_ECHO,
        pool_size=config.SQLALCHEMY_POOL_SIZE,
        max_overflow=config.SQLALCHEMY_MAX_OVERFLOW
    )
    
    db_session = scoped_session(
        sessionmaker(bind=engine)
    )
    
    return engine, db_session

def get_db_session():
    """获取数据库会话"""
    return db_session

def close_db_session(e=None):
    """关闭数据库会话"""
    if db_session is not None:
        db_session.remove()

@click.command('init-db')
@with_appcontext
def init_db_command():
    """初始化数据库表结构"""
    Base.metadata.create_all(bind=engine)
    click.echo('数据库表结构已初始化')

@click.command('drop-db')
@with_appcontext
def drop_db_command():
    """删除所有数据库表"""
    Base.metadata.drop_all(bind=engine)
    click.echo('所有数据库表已删除')

def register_commands(app):
    """注册数据库相关命令"""
    app.cli.add_command(init_db_command)
    app.cli.add_command(drop_db_command)
    app.teardown_appcontext(close_db_session)

def init_db(app):
    """初始化数据库表"""
    with app.app_context():
        Base.metadata.create_all(bind=engine)

def drop_db(app):
    """删除数据库表"""
    with app.app_context():
        Base.metadata.drop_all(bind=engine)