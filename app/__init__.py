from flask import Flask
from flask_jwt_extended import JWTManager
from app.configs import config_map
from app.routes import register_routes
from app.db import init_engine, register_commands
import os
import logging
from logging.handlers import RotatingFileHandler


def create_app(config_name = None):
    """应用工厂函数，创建并配置Flask应用实例"""
    # 1. 创建Flask应用实例
    app = Flask(__name__, instance_relative_config=True)
    
    # 2. 加载配置
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'default')
    app.config.from_object(config_map[config_name])
    
    # 2.5 验证配置
    try:
        config_map[config_name].validate_config()
    except ValueError as e:
        logging.error(f'配置验证失败: {e}')
        raise
    
    # 3. 初始化扩展
    initialize_extensions(app)
    
    # 4. 初始化日志系统
    configure_logging(app)
    
    # 5. 初始化数据库
    init_engine(app)
    
    # 6. 注册数据库命令
    register_commands(app)
    
    from app.db import init_db, drop_db
    drop_db(app)
    init_db(app)
    
    # 7. 初始化默认数据
    with app.app_context():
        from app.utils.initializer import init_default_roles
        try:
            init_default_roles()
        except Exception as e:
            app.logger.error(f'初始化默认角色失败: {e}')
    
    # 8. 注册路由蓝图
    register_routes(app)
    
    return app

def configure_logging(app):
    """配置应用日志"""
    # 设置日志级别
    logging.basicConfig(
        level=app.config['LOG_LEVEL'],
        format=app.config['LOG_FORMAT']
    )
    
    # 配置SQLAlchemy日志
    sqlalchemy_logger = logging.getLogger('sqlalchemy.engine')
    sqlalchemy_logger.setLevel(app.config['SQLALCHEMY_LOG_LEVEL'])
    
    # 文件日志
    if app.config['LOG_TO_FILE']:
        file_handler = RotatingFileHandler(
            app.config['LOG_FILE_PATH'],
            maxBytes=1024 * 1024 * 10,  # 10MB
            backupCount=10
        )
        file_handler.setFormatter(logging.Formatter(app.config['LOG_FORMAT']))
        logging.getLogger().addHandler(file_handler)


    

    
def initialize_extensions(app):
    """初始化所有扩展"""
    
    # 初始化JWT
    jwt = JWTManager(app)