from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from pydantic import ValidationError
from app.services.user_role_service import UserRoleService
from app.schemas.user_role_schema import (
    UserRoleCreateRequest,
    UserRoleUpdateRequest
)
from app.utils.response import APIResponse
from app.db import get_db_session

bp = Blueprint('user_roles', __name__, url_prefix='/api/user_roles')

@bp.route('', methods=['POST'])
@jwt_required()
def create_role():
    """创建新用户角色"""
    db = get_db_session()  # 使用现有的数据库会话获取函数
    if db is None:
        return APIResponse.server_error("数据库连接失败")
    
    service = UserRoleService(db)
    
    try:
        data = UserRoleCreateRequest.model_validate_json(request.get_data())
    except ValidationError as e:
        return APIResponse.validation_error(e.errors())
    
    return service.create_role(data)

@bp.route('/<string:role_uuid>', methods=['GET'])
@jwt_required()
def get_role(role_uuid):
    """根据UUID获取角色详情"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = UserRoleService(db)
    return service.get_role_by_uuid(role_uuid)

@bp.route('', methods=['GET'])
@jwt_required()
def get_all_roles():
    """获取所有角色列表"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = UserRoleService(db)
    return service.get_all_roles()

@bp.route('/<string:role_uuid>', methods=['PUT'])
@jwt_required()
def update_role(role_uuid):
    """更新角色信息"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = UserRoleService(db)
    
    try:
        data = UserRoleUpdateRequest.model_validate_json(request.get_data())
    except ValidationError as e:
        return APIResponse.validation_error(e.errors())
    
    return service.update_role(role_uuid, data)

@bp.route('/<string:role_uuid>', methods=['DELETE'])
@jwt_required()
def delete_role(role_uuid):
    """删除角色"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = UserRoleService(db)
    return service.delete_role(role_uuid)
