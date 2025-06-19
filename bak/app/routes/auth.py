"""老年陪伴服务系统 - 认证路由"""
from flask import Blueprint, request
from flask.logging import default_handler
import logging
from ..models import User, UserRole
from ..utils.response import APIResponse
from ..utils.auth import (
    verify_password, 
    create_tokens,
    validate_phone_number,
    validate_password_complexity
)

auth_bp = Blueprint('auth', __name__, url_prefix='/auth')

# 配置日志
logger = logging.getLogger(__name__)
logger.addHandler(default_handler)
logger.setLevel(logging.INFO)

@auth_bp.post('/login')
def login():
    """用户登录接口"""
    try:
        data = request.get_json()
        from app.controllers.auth_controller import login_user
        return login_user(data.get('phone_number'), data.get('password'))
    except Exception as e:
        logger.error(f'登录接口异常: {str(e)}', exc_info=True)
        return APIResponse.server_error('登录处理失败')

@auth_bp.post('/register')
def register():
    """用户注册"""
    try:
        data = request.get_json()
        phone_number = data.get('phone_number')
        password = data.get('password')
        full_name = data.get('full_name')
        role_id = data.get('role_id', 1)  # 默认为普通用户
        
        if not all([phone_number, password, full_name]):
            return APIResponse.bad_request('请填写完整信息')
            
        if not validate_phone_number(phone_number):
            return APIResponse.bad_request('手机号格式不正确')
            
        if not validate_password_complexity(password):
            return APIResponse.bad_request('密码必须至少8位，包含大小写字母和数字')
            
        if User.query.filter_by(phone_number=phone_number).first():
            return APIResponse.conflict('手机号已注册')
            
        # 验证角色ID是否存在
        if not UserRole.query.get(role_id):
            return APIResponse.bad_request('无效的角色ID')
            
        user = User.create(
            phone_number=phone_number,
            password=password,
            full_name=full_name,
            role_id=role_id
        )
        
        tokens = create_tokens(user.id, {'role': user.role.role_name})
        
        logger.info(f'用户注册成功: {user.id}')
        return APIResponse.created({
            'access_token': tokens['access_token'],
            'refresh_token': tokens['refresh_token'],
            'user_id': user.id,
            'role': user.role.role_name
        })
    except Exception as e:
        logger.error(f'注册失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('注册失败')
