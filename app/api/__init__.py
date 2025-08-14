"""老年陪伴服务系统 - REST API模块"""
from flask import Blueprint
from flask_restx import Api
from flask_jwt_extended import jwt_required

# 创建API蓝图
api_bp = Blueprint('api', __name__, url_prefix='/api')

# 初始化Flask-RESTx
api = Api(
    api_bp,
    version='1.0',
    title='老年陪伴服务系统API',
    description='为老年陪伴服务系统提供RESTful API接口',
    doc='/docs',  # Swagger文档路径
    authorizations={
        'Bearer Auth': {
            'type': 'apiKey',
            'in': 'header',
            'name': 'Authorization',
            'description': '输入JWT token，格式: Bearer {token}'
        }
    },
    security='Bearer Auth'
)

# 导入命名空间
from . import namespaces

# 注册所有命名空间
def register_namespaces():
    """注册所有API命名空间"""
    from .namespaces import (
        user_role_ns,
        user_ns,
        service_type_ns,
        order_status_ns,
        certification_ns,
        pet_ns,
        companion_ns,
        service_order_ns,
        location_ns,
        device_registry_ns,
        health_metric_ns,
        feedback_ns,
        alert_ns,
        companion_skill_ns,
        auth_ns
    )
    
    api.add_namespace(user_role_ns)
    api.add_namespace(user_ns)
    api.add_namespace(service_type_ns)
    api.add_namespace(order_status_ns)
    api.add_namespace(certification_ns)
    api.add_namespace(pet_ns)
    api.add_namespace(companion_ns)
    api.add_namespace(service_order_ns)
    api.add_namespace(location_ns)
    api.add_namespace(device_registry_ns)
    api.add_namespace(health_metric_ns)
    api.add_namespace(feedback_ns)
    api.add_namespace(alert_ns)
    api.add_namespace(companion_skill_ns)
    api.add_namespace(auth_ns)

# 初始化时注册命名空间
register_namespaces()

# 导入资源类以确保路由被发现
from .resources import (
    user_role_resource, 
    user_resource, 
    service_type_resource, 
    order_status_resource, 
    certification_resource, 
    pet_resource, 
    companion_resource, 
    service_order_resource, 
    location_resource, 
    device_registry_resource, 
    health_metric_resource, 
    feedback_resource, 
    alert_resource, 
    companion_skill_resource, 
    auth_resource
)

# 导入自定义错误处理器