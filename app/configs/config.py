import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """基础配置类"""
    # 核心配置
    SECRET_KEY = os.environ.get('SECRET_KEY')
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY')
    
    @classmethod
    def validate_config(cls):
        """验证必要配置"""
        if not cls.SECRET_KEY:
            raise ValueError('SECRET_KEY必须配置')
        if not cls.JWT_SECRET_KEY:
            cls.JWT_SECRET_KEY = cls.SECRET_KEY
            print('警告: 使用SECRET_KEY作为JWT_SECRET_KEY，生产环境建议单独配置')
    
    # JWT配置
    ALGORITHM = 'HS256'  # 加密算法
    JWT_ACCESS_TOKEN_EXPIRES = 3600  # 访问令牌有效期，单位秒
    JWT_REFRESH_TOKEN_EXPIRES = 3600 * 24 * 30  # 刷新令牌有效期，单位秒
    
    
    # 数据库配置
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URI')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ECHO = False
    SQLALCHEMY_POOL_SIZE = 5
    SQLALCHEMY_MAX_OVERFLOW = 10
    SQLALCHEMY_POOL_RECYCLE = 3600
    SQLALCHEMY_POOL_TIMEOUT = 30
    SQLALCHEMY_ENGINE_OPTIONS = {
        'isolation_level': 'READ COMMITTED',  # 事务隔离级别
        'connect_args': {
            'init_command': "SET time_zone='+00:00'",  # 强制 UTC
        }
    }
    
    # 应用配置
    DEBUG = False
    TESTING = False
    FLASK_ENV = 'production'
    
    # 安全配置
    SESSION_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_HTTPONLY = True
    SESSION_COOKIE_SAMESITE = 'Lax'
    
    # 日志配置
    LOG_LEVEL = 'INFO'
    LOG_FORMAT = '%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    LOG_TO_FILE = False
    LOG_FILE_PATH = 'logs/app.log'
    SQLALCHEMY_ECHO = False
    SQLALCHEMY_LOG_LEVEL = 'WARN'  # SQLAlchemy日志级别
    SQLALCHEMY_LOG_FILE = 'logs/sqlalchemy.log'
    
    # 服务配置
    DEFAULT_PAGE_SIZE = 20
    MAX_PAGE_SIZE = 100
