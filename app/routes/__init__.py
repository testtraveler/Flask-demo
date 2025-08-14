from flask import Blueprint, render_template

# 主蓝图
bp = Blueprint('main', __name__)

@bp.route('/')
def index():
    """系统首页路由"""
    return render_template('index.html')

# 导入所有子路由蓝图
from .auth_route import bp as auth_bp
from .user_route import bp as user_bp
from .service_type_route import bp as service_type_bp
from .service_order_route import bp as service_order_bp
from .user_role_route import bp as user_role_bp
from .order_status_route import bp as order_status_bp
from .certification_route import bp as certification_bp
from .pet_route import bp as pet_bp
from .companion_route import bp as companion_bp
from .location_route import bp as location_bp
from .device_registry_route import bp as device_registry_bp
from .health_metric_route import bp as health_metric_bp
from .feedback_route import bp as feedback_bp
from .alert_route import bp as alert_bp
from .companion_skill_route import bp as companion_skill_bp

def register_routes(app):
    """注册所有路由到应用"""
    app.register_blueprint(bp)
    app.register_blueprint(auth_bp)
    app.register_blueprint(user_bp)
    app.register_blueprint(service_type_bp)
    app.register_blueprint(service_order_bp)
    app.register_blueprint(user_role_bp)
    app.register_blueprint(order_status_bp)
    app.register_blueprint(certification_bp)
    app.register_blueprint(pet_bp)
    app.register_blueprint(companion_bp)
    app.register_blueprint(location_bp)
    app.register_blueprint(device_registry_bp)
    app.register_blueprint(health_metric_bp)
    app.register_blueprint(feedback_bp)
    app.register_blueprint(alert_bp)
    app.register_blueprint(companion_skill_bp)
    # 注册REST API蓝图
    from app.api import api_bp
    app.register_blueprint(api_bp)
