# config.py
import os
from dotenv import load_dotenv

# 加载.env文件（确保与app.py同级）
load_dotenv()

class Config:
    # Flask 基础配置
    FLASK_APP = os.getenv('FLASK_APP', 'app.py')
    FLASK_ENV = os.getenv('FLASK_ENV', 'production')
    DEBUG = FLASK_ENV == 'development'  # 开发环境自动开启调试模式
    
    # 数据库配置
    DATABASE_URI = os.getenv('DATABASE_URI')
    SQLALCHEMY_DATABASE_URI = DATABASE_URI or 'sqlite:///elderly_care.db'  # 缺省使用SQLite
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # 安全配置
    SECRET_KEY = os.getenv('SECRET_KEY', 'default-secret-key')  # 生产环境必须通过环境变量设置
    SESSION_COOKIE_SECURE = FLASK_ENV == 'production'  # 生产环境强制HTTPS传输Cookie
    
    # 其他通用配置
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 限制文件上传大小（如有需要）

# 可扩展其他环境配置（如生产环境、测试环境）
class ProductionConfig(Config):
    DEBUG = False

class DevelopmentConfig(Config):
    DEBUG = True
    # 开发环境额外配置（如SQLAlchemy查询日志）
    SQLALCHEMY_ECHO = True  # 打印SQL语句（调试用）

class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///test.db'  # 测试数据库单独配置
