"""老年陪伴服务系统 - 认证控制器"""
import logging
from flask import session
from ..models.user import User
from ..models.role import UserRole
from ..utils.auth import hash_password, verify_password, create_tokens
from ..utils.response import APIResponse

logger = logging.getLogger(__name__)

def register_user(phone_number, password, full_name, role_id=1):
    """用户注册核心逻辑"""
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
        password_hash=hash_password(password),
        full_name=full_name,
        user_role_id=role_id
    )

    tokens = create_tokens(user.id, {'role': user.role.role_name})
    
    logger.info(f'用户注册成功: {user.id}')
    return APIResponse.created({
        'access_token': tokens['access_token'],
        'refresh_token': tokens['refresh_token'],
        'user': {
            'id': user.id,
            'phone_number': user.phone_number,
            'full_name': user.full_name,
            'role': user.role.role_name
        }
    })

def login_user(phone_number, password):
    """用户登录核心逻辑"""
    if not phone_number or not password:
        logger.warning('登录请求缺少手机号或密码')
        return APIResponse.bad_request('手机号和密码不能为空')

    if not validate_phone_number(phone_number):
        return APIResponse.bad_request('手机号格式不正确')

    user = User.query.filter_by(phone_number=phone_number).first()
    if not user or not verify_password(user.password_hash, password):
        logger.warning(f'登录失败: 手机号{phone_number}验证失败')
        return APIResponse.unauthorized('手机号或密码错误')

    tokens = create_tokens(user.id, {'role': user.role.role_name})

    logger.info(f'用户登录成功: {user.id}, 角色: {user.role.role_name}')
    return APIResponse.success({
        'access_token': tokens['access_token'],
        'refresh_token': tokens['refresh_token'],
        'user': {
            'id': user.id,
            'phone_number': user.phone_number,
            'full_name': user.full_name,
            'role': user.role.role_name
        }
    })

def logout_user():
    """用户登出"""
    # JWT无需服务器端登出操作
    return APIResponse.success(message='请客户端清除JWT令牌')

def get_current_user(user_id):
    """获取用户信息"""
    try:
        if not user_id:
            logger.warning('获取用户信息: 缺少用户ID')
            return APIResponse.bad_request('缺少用户ID')

        user = User.query.get(user_id)
        if not user:
            logger.warning(f'获取用户信息: 用户{user_id}不存在')
            return APIResponse.not_found('用户不存在')

        logger.info(f'获取用户信息成功: {user_id}')

        return APIResponse.success({
            'id': user.id,
            'phone_number': user.phone_number,
            'full_name': user.full_name,
            'role': user.role.role_name,
            'created_at': user.created_at.isoformat()
        })
    except Exception as e:
        logger.error(f'获取用户信息失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('获取用户信息失败')
