"""老年陪伴服务系统 - 路由模块导出"""
from . import auth
from . import user
from . import order
from . import companion
from . import health
from . import alert

# 导出所有路由模块
__all__ = [
    'auth',
    'user',
    'order',
    'companion',
    'health',
    'alert'
]

# 保持向后兼容的蓝图导出
auth_routes = auth.auth_bp
user_routes = user.user_bp
order_routes = order.order_bp
companion_routes = companion.companion_bp
health_routes = health.health_bp
alert_routes = alert.alert_bp
