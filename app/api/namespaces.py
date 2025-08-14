"""API命名空间定义"""
from flask_restx import Namespace

# 用户角色管理API
user_role_ns = Namespace(
    'user_roles',
    path='/user_roles',
    description='用户角色管理相关API'
)

# 用户管理API
user_ns = Namespace(
    'users',
    path='/users',
    description='用户管理相关API'
)

# 服务类型API
service_type_ns = Namespace(
    'service_types',
    path='/service_types',
    description='服务类型管理相关API'
)

# 订单状态API
order_status_ns = Namespace(
    'order_statuses',
    path='/order_statuses',
    description='订单状态管理相关API'
)

# 认证管理API
certification_ns = Namespace(
    'certifications',
    path='/certifications',
    description='认证管理相关API'
)

# 宠物管理API
pet_ns = Namespace(
    'pets',
    path='/pets',
    description='宠物管理相关API'
)

# 陪伴者管理API
companion_ns = Namespace(
    'companions',
    path='/companions',
    description='陪伴者管理相关API'
)

# 服务订单API
service_order_ns = Namespace(
    'service_orders',
    path='/service_orders',
    description='服务订单管理相关API'
)

# 位置信息API
location_ns = Namespace(
    'locations',
    path='/locations',
    description='位置信息管理相关API'
)

# 设备注册API
device_registry_ns = Namespace(
    'devices',
    path='/devices',
    description='设备注册管理相关API'
)

# 健康指标API
health_metric_ns = Namespace(
    'health_metrics',
    path='/health_metrics',
    description='健康指标管理相关API'
)

# 反馈管理API
feedback_ns = Namespace(
    'feedbacks',
    path='/feedbacks',
    description='反馈管理相关API'
)

# 告警管理API
alert_ns = Namespace(
    'alerts',
    path='/alerts',
    description='告警管理相关API'
)

# 陪伴者技能API
companion_skill_ns = Namespace(
    'companion_skills',
    path='/companion_skills',
    description='陪伴者技能管理相关API'
)

# 认证鉴权API
auth_ns = Namespace(
    'auth',
    path='/auth',
    description='认证鉴权相关API'
)