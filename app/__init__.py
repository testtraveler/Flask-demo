from flask import Flask
from app.config import config_map
import os


def create_app(config_name = None):
    """应用工厂函数，创建并配置Flask应用实例"""
    # 1. 创建Flask应用实例
    app = Flask(__name__, instance_relative_config=True)
    
    # 2. 加载配置
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'default')
    app.config.from_object(config_map[config_name])
    
    # 3. 注册蓝图
    register_blueprints(app)
    
    return app

def register_blueprints(app):
    """注册项目蓝图"""
    pass