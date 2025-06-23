from .config import Config

class TestingConfig(Config):
    """测试环境配置"""
    TESTING = True
    DEBUG = True
    
    # 测试数据库配置
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    SQLALCHEMY_POOL_SIZE = 1
    SQLALCHEMY_MAX_OVERFLOW = 0
    SQLALCHEMY_ECHO = False
    
    # 安全配置
    JWT_SECRET_KEY = 'super-secret-test-key'
    JWT_TOKEN_LOCATION = ['headers']
    JWT_ACCESS_TOKEN_EXPIRES = False
    WTF_CSRF_ENABLED = False
    SECRET_KEY = 'testing-secret-key'
    
    # 性能优化
    JWT_ACCESS_TOKEN_EXPIRES = False
    PRESERVE_CONTEXT_ON_EXCEPTION = False
    
    # 日志配置
    LOG_LEVEL = 'CRITICAL'
    LOG_TO_FILE = False
    LOG_TO_CONSOLE = False
    SQLALCHEMY_LOG_LEVEL = 'ERROR'
