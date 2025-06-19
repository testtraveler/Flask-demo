"""老年陪伴服务系统 - 用户控制器"""
import logging
from ..models import User, Pet, UserRole
from ..utils.response import APIResponse
from .. import db

logger = logging.getLogger(__name__)

def get_user(user_id):
    """获取用户详情
    
    Args:
        user_id: 要查询的用户ID
        
    Returns:
        APIResponse: 包含用户详情或错误信息的响应
    """
    from flask_jwt_extended import get_jwt_identity, get_jwt
    current_user_id = get_jwt_identity()
    claims = get_jwt()
    current_user_role = claims.get('role')
    try:
        # 权限验证
        if current_user_role != 'admin' and user_id != current_user_id:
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

def update_user(user_id, update_data):
    """更新用户信息(仅管理员)
    
    Args:
        user_id: 要更新的用户ID
        update_data: 包含更新字段的字典
        
    Returns:
        APIResponse: 包含更新结果或错误信息的响应
    """
    try:
        # 验证用户ID格式
        if len(user_id) != 36:  # UUID长度
            return APIResponse.bad_request('无效的用户ID')
            
        user = User.query.get(user_id)
        if not user:
            return APIResponse.not_found('用户不存在')
            
        if not update_data or not any(key in update_data for key in ['full_name', 'role_id']):
            return APIResponse.bad_request('无有效更新数据')
            
        # 更新基本信息
        if 'full_name' in update_data and update_data['full_name']:
            user.full_name = update_data['full_name']
            
        # 更新角色
        if 'role_id' in update_data:
            if not UserRole.query.get(update_data['role_id']):
                return APIResponse.bad_request('无效的角色ID')
            user.role_id = update_data['role_id']
            
        db.session.commit()
        
        logger.info(f'更新用户信息: {user_id}')
        return APIResponse.success({
            'id': user.id,
            'updated_fields': [k for k in update_data.keys() if k in ['full_name', 'role_id']]
        })
    except Exception as e:
        logger.error(f'更新用户信息失败: {str(e)}', exc_info=True)
        db.session.rollback()
        return APIResponse.server_error('更新用户信息失败')
