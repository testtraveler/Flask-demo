from flask import Blueprint, request 
from flask_jwt_extended import jwt_required 
from pydantic import ValidationError 
from app.services.user_service import UserService 
from app.schemas.user_schema import ( UserCreateRequest, UserUpdateRequest, UserPasswordResetRequest ) 
from app.utils.response import APIResponse 
from app.db import get_db_session 

bp = Blueprint('users', __name__, url_prefix='/api/users') 
@bp.route('', methods=['POST']) 
@jwt_required() 
def create_user(): 
    """创建新用户""" 
    db = get_db_session() 
    if db is None: 
        return APIResponse.server_error("数据库连接失败") 
    service = UserService(db) 
    try: 
        data = UserCreateRequest.model_validate_json(request.get_data()) 
    except ValidationError as e: 
        return APIResponse.validation_error(e.errors()) 
    return service.create_user(data) 

@bp.route('/<string:user_uuid>', methods=['GET']) 
@jwt_required() 
def get_user(user_uuid): 
    """根据UUID获取用户详情""" 
    db = get_db_session() 
    if db is None: 
        return APIResponse.server_error("数据库连接失败") 
    service = UserService(db) 
    return service.get_user_by_uuid(user_uuid) 

@bp.route('', methods=['GET']) 
@jwt_required() 
def get_all_users(): 
    """获取所有用户列表""" 
    db = get_db_session() 
    if db is None: 
        return APIResponse.server_error("数据库连接失败") 
    service = UserService(db) 
    return service.get_all_users() 

@bp.route('/<string:user_uuid>', methods=['PUT']) 
@jwt_required() 
def update_user(user_uuid): 
    """更新用户信息""" 
    db = get_db_session() 
    if db is None: 
        return APIResponse.server_error("数据库连接失败") 
    service = UserService(db) 
    try: 
        data = UserUpdateRequest.model_validate_json(request.get_data()) 
    except ValidationError as e: 
        return APIResponse.validation_error(e.errors()) 
    return service.update_user(user_uuid, data) 

@bp.route('/<string:user_uuid>', methods=['DELETE']) 
@jwt_required() 
def delete_user(user_uuid): 
    """删除用户""" 
    db = get_db_session() 
    if db is None: 
        return APIResponse.server_error("数据库连接失败") 
    service = UserService(db) 
    return service.delete_user(user_uuid) 

@bp.route('/<string:user_uuid>/password', methods=['PUT']) 
@jwt_required() 
def reset_password(user_uuid): 
    """重置用户密码""" 
    db = get_db_session() 
    if db is None: 
        return APIResponse.server_error("数据库连接失败") 
    service = UserService(db) 
    try: 
        data = UserPasswordResetRequest.model_validate_json(request.get_data()) 
    except ValidationError as e: 
        return APIResponse.validation_error(e.errors()) 
    return service.reset_password(user_uuid, data)