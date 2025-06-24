from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from pydantic import ValidationError
from app.services.service_type_service import ServiceTypeService
from app.schemas.service_type_schema import (
    ServiceTypeCreateRequest,
    ServiceTypeUpdateRequest
)
from app.utils.response import APIResponse
from app.db import get_db_session

bp = Blueprint('service_types', __name__, url_prefix='/api/service_types')

@bp.route('', methods=['POST'])
@jwt_required()
def create_service_type():
    """创建新服务类型"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
    
    service = ServiceTypeService(db)
    
    try:
        data = ServiceTypeCreateRequest.model_validate_json(request.get_data())
    except ValidationError as e:
        return APIResponse.validation_error(e.errors())
    
    return service.create_service_type(data)

@bp.route('/<string:type_uuid>', methods=['GET'])
@jwt_required()
def get_service_type(type_uuid):
    """根据UUID获取服务类型详情"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = ServiceTypeService(db)
    return service.get_service_type_by_uuid(type_uuid)

@bp.route('', methods=['GET'])
@jwt_required()
def get_all_service_types():
    """获取所有服务类型列表"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = ServiceTypeService(db)
    return service.get_all_service_types()

@bp.route('/<string:type_uuid>', methods=['PUT'])
@jwt_required()
def update_service_type(type_uuid):
    """更新服务类型信息"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = ServiceTypeService(db)
    
    try:
        data = ServiceTypeUpdateRequest.model_validate_json(request.get_data())
    except ValidationError as e:
        return APIResponse.validation_error(e.errors())
    
    return service.update_service_type(type_uuid, data)

@bp.route('/<string:type_uuid>', methods=['DELETE'])
@jwt_required()
def delete_service_type(type_uuid):
    """删除服务类型"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = ServiceTypeService(db)
    return service.delete_service_type(type_uuid)
