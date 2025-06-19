import os
from dotenv import load_dotenv

load_dotenv()

class Config:
    """基础配置类"""
    # 核心配置
    SECRET_KEY = os.environ.get('SECRET_KEY')
    JWT_SECRET_KEY = os.environ.get('JWT_SECRET_KEY', SECRET_KEY)
    
    # 数据库配置（使用mysqlconnector驱动）
    SQLALCHEMY_DATABASE_URI = os.environ.get('DATABASE_URI')
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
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
    
    # 服务配置
    DEFAULT_PAGE_SIZE = 20
    MAX_PAGE_SIZE = 100
