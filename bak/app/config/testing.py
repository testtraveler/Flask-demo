from .config import Config

class TestingConfig(Config):
    """测试环境配置"""
    TESTING = True
    DEBUG = True
    
    # 使用内存数据库进行测试
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    
    # 禁用CSRF保护
    WTF_CSRF_ENABLED = False
    
    # 加速测试
    JWT_ACCESS_TOKEN_EXPIRES = False
    
    # 简化日志
    LOG_LEVEL = 'CRITICAL'
