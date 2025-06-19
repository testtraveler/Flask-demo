from .config import Config
import os

class DevelopmentConfig(Config):
    """开发环境配置"""
    DEBUG = True
    FLASK_ENV = 'development'
    
    # 开发数据库配置（使用.env中的配置）
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URI')
    
    # 调试工具
    DEBUG_TB_ENABLED = True
    DEBUG_TB_INTERCEPT_REDIRECTS = False
    
    # 日志配置
    LOG_LEVEL = 'DEBUG'
    LOG_TO_CONSOLE = True
