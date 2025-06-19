"""老年陪伴服务系统 - 应用工厂"""
import os
from datetime import datetime
from flask import Flask, request, jsonify
from flask_migrate import Migrate
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from flask_restx import Api
from .config import config_map, Config
# from .routes.auth import auth_bp
# from .routes.user import user_bp
# from .routes.order import order_bp
# from .routes.companion import companion_bp
# from .routes.health import health_bp
# from .controllers import auth_controller, order_controller, health_controller
# from .utils.response import APIResponse
from .db import db  # 从db.py导入db实例

# 初始化扩展
migrate = Migrate()
jwt = JWTManager()

def create_app(config_name=None):
    """应用工厂函数，创建并配置Flask应用实例"""
    # 1. 创建Flask应用实例
    app = Flask(__name__, instance_relative_config=True)
    
    # 2. 加载配置
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'default')
    app.config.from_object(config_map[config_name])
    
    # 初始化Flask-RESTX API并附加到app对象
    app.api = Api(app, 
                 version='1.0',
                 title='老年陪伴服务系统API',
                 description='老年陪伴服务系统的RESTful API文档')
    
    # 3. 初始化扩展
    initialize_extensions(app)
    
    # 4. 注册蓝图
    register_blueprints(app)
    
    # # 5. 配置Swagger API文档
    # from .api.docs import configure_swagger
    # configure_swagger(app.api)
    
    # 6. 注册错误处理
    register_error_handlers(app)
    
    # 7. 初始化数据库（如果需要）
    with app.app_context():
        db.create_all()  # 仅在首次初始化时使用，推荐通过flask db upgrade管理
    
    # 8. 注册应用上下文处理器
    register_context_processors(app)
    
    return app

def initialize_extensions(app):
    """初始化Flask扩展"""
    db.init_app(app)
    migrate.init_app(app, db)
    jwt.init_app(app)
    CORS(app, resources={r"/*": {"origins": "*"}})  # 开发环境全开放，生产环境应限制来源
    
    # 配置JWT认证
    @jwt.user_identity_loader
    def user_identity_lookup(user):
        return user.id
    
    @jwt.user_lookup_loader
    def user_lookup_callback(_jwt_header, jwt_data):
        from .models.user import User
        identity = jwt_data["sub"]
        return User.query.filter_by(id=identity).first()

def register_blueprints(app):
    """注册项目蓝图"""
    # app.register_blueprint(auth_bp, url_prefix='/api/auth')
    # app.register_blueprint(user_bp, url_prefix='/api/users')
    # app.register_blueprint(order_bp, url_prefix='/api/orders')
    # app.register_blueprint(companion_bp, url_prefix='/api/companions')
    # app.register_blueprint(health_bp, url_prefix='/api/health')
    
    # 静态资源路由由docs.py统一处理

def register_error_handlers(app):
    """注册全局错误处理"""
    # @app.errorhandler(400)
    # def bad_request(error):
    #     return APIResponse.bad_request(str(error))
    
    # @app.errorhandler(401)
    # def unauthorized(error):
    #     return APIResponse.unauthorized(str(error))
    
    # @app.errorhandler(404)
    # def not_found(error):
    #     return APIResponse.not_found(str(error))
    
    # @app.errorhandler(500)
    # def internal_server_error(error):
    #     app.logger.error(f'服务器内部错误: {str(error)}')
    #     return APIResponse.server_error(str(error))
    
    # @app.errorhandler(Exception)
    # def unhandled_exception(error):
    #     app.logger.error(f'未处理的异常: {str(error)}', exc_info=True)
    #     return APIResponse.server_error('服务器内部错误')

def register_context_processors(app):
    """注册应用上下文处理器"""
    @app.context_processor
    def inject_common_data():
        """向模板注入公共数据"""
        return {
            'app_name': '老年陪伴服务系统',
            'current_year': datetime.now().year
        }
    
    @app.before_request
    def before_request():
        """请求前处理"""
        app.logger.debug(f"请求路径: {request.path}, 方法: {request.method}")

# from .utils.response import APIResponse
