"""老年陪伴服务系统 - 认证工具"""
import re
from functools import wraps
from werkzeug.security import generate_password_hash, check_password_hash
from flask_jwt_extended import create_access_token, create_refresh_token, verify_jwt_in_request
from .response import APIResponse

def validate_phone_number(phone_number):
    """验证手机号格式"""
    pattern = r'^1[3-9]\d{9}$'
    return bool(re.match(pattern, phone_number))

def validate_password_complexity(password):
    """验证密码复杂度(至少8位，包含大小写字母和数字)"""
    if len(password) < 8:
        return False
    if not re.search(r'[A-Z]', password):
        return False
    if not re.search(r'[a-z]', password):
        return False
    if not re.search(r'[0-9]', password):
        return False
    return True

def hash_password(password):
    """生成密码哈希"""
    return generate_password_hash(password, method='pbkdf2:sha256')

def verify_password(hashed_password, password):
    """验证密码"""
    return check_password_hash(hashed_password, password)

def create_tokens(user_id, additional_claims=None):
    """创建访问令牌和刷新令牌"""
    if additional_claims is None:
        additional_claims = {}
    access_token = create_access_token(
        identity=user_id,
        additional_claims=additional_claims
    )
    refresh_token = create_refresh_token(
        identity=user_id,
        additional_claims=additional_claims
    )
    return {
        'access_token': access_token,
        'refresh_token': refresh_token
    }

def login_required(f):
    """登录验证装饰器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        verify_jwt_in_request()
        return f(*args, **kwargs)
    return decorated_function

def role_required(role_name):
    """角色验证装饰器"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            from flask_jwt_extended import get_jwt_identity
            from app.models.user import User
            from app.models.user_role import UserRole
            
            current_user_id = get_jwt_identity()
            user = User.query.get(current_user_id)
            if not user:
                return APIResponse.unauthorized("用户不存在")
                
            role = UserRole.query.get(user.user_role_id)
            if not role or role.role_name != role_name:
                return APIResponse.unauthorized("权限不足")
                
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def admin_required(f):
    """管理员权限验证装饰器"""
    return role_required('admin')(f)

def companion_required(f):
    """陪伴者权限验证装饰器"""
    return role_required('companion')(f)

def elderly_required(f):
    """老人权限验证装饰器"""
    return role_required('elderly')(f)

# 导出装饰器
__all__ = [
    'hash_password',
    'verify_password',
    'create_tokens',
    'login_required',
    'role_required',
    'admin_required',
    'companion_required',
    'elderly_required'
]
