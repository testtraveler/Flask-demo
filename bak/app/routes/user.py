"""老年陪伴服务系统 - 用户路由"""
from flask import Blueprint, request
from flask.logging import default_handler
import logging
from flask_jwt_extended import get_jwt_identity, get_jwt
from ..models import User, Pet, UserRole
from ..utils.response import APIResponse
from ..utils.auth import login_required, role_required

user_bp = Blueprint('user', __name__, url_prefix='/users')

# 配置日志
logger = logging.getLogger(__name__)
logger.addHandler(default_handler)
logger.setLevel(logging.INFO)

@user_bp.get('/<string:user_id>')
@login_required
def get_user(user_id):
    """获取用户详情"""
    try:
        current_user_id = get_jwt_identity()
        claims = get_jwt()
        role = claims.get('role')
        
        # 权限验证
        if role != 'admin' and user_id != current_user_id:
            return APIResponse.forbidden('无权查看该用户信息')
            
        # 验证用户ID格式
        if len(user_id) != 36:  # UUID长度
            return APIResponse.bad_request('无效的用户ID')
            
        user = User.query.get(user_id)
        if not user:
            return APIResponse.not_found('用户不存在')
            
        logger.info(f'获取用户详情: {user_id}')
        return APIResponse.success({
            'id': user.id,
            'phone_number': user.phone_number,
            'full_name': user.full_name,
            'role': user.role.role_name,
            'pets': [{
                'id': pet.id,
                'name': pet.name,
                'type': pet.pet_type
            } for pet in user.pets]
        })
    except Exception as e:
        logger.error(f'获取用户详情失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('获取用户详情失败')

@user_bp.put('/<string:user_id>')
@login_required
@role_required('admin')
def update_user(user_id):
    """更新用户信息(仅管理员)"""
    try:
        # 验证用户ID格式
        if len(user_id) != 36:  # UUID长度
            return APIResponse.bad_request('无效的用户ID')
            
        user = User.query.get(user_id)
        if not user:
            return APIResponse.not_found('用户不存在')
            
        data = request.get_json()
        if not data or not any(key in data for key in ['full_name', 'role_id']):
            return APIResponse.bad_request('无有效更新数据')
            
        # 更新基本信息
        if 'full_name' in data and data['full_name']:
            user.full_name = data['full_name']
            
        # 更新角色
        if 'role_id' in data:
            if not UserRole.query.get(data['role_id']):
                return APIResponse.bad_request('无效的角色ID')
            user.role_id = data['role_id']
            
        db.session.commit()
        
        logger.info(f'更新用户信息: {user_id}')
        return APIResponse.success({
            'id': user.id,
            'updated_fields': [k for k in data.keys() if k in ['full_name', 'role_id']]
        })
    except Exception as e:
        logger.error(f'更新用户信息失败: {str(e)}', exc_info=True)
        return APIResponse.server_error('更新用户信息失败')
