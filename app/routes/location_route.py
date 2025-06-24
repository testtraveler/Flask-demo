from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from pydantic import ValidationError
from app.services.location_service import LocationService
from app.schemas.location_schema import (
    LocationCreateRequest,
    LocationUpdateRequest
)
from app.utils.response import APIResponse
from app.db import get_db_session

bp = Blueprint('locations', __name__, url_prefix='/api/locations')

@bp.route('', methods=['POST'])
@jwt_required()
def create_location():
    """创建新位置记录"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
    
    service = LocationService(db)
    
    try:
        data = LocationCreateRequest.model_validate_json(request.get_data())
    except ValidationError as e:
        return APIResponse.validation_error(e.errors())
    
    return service.create_location(data)

@bp.route('/<string:location_uuid>', methods=['GET'])
@jwt_required()
def get_location(location_uuid):
    """根据UUID获取位置详情"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = LocationService(db)
    return service.get_location_by_uuid(location_uuid)

@bp.route('', methods=['GET'])
@jwt_required()
def get_all_locations():
    """获取所有位置记录"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = LocationService(db)
    return service.get_all_locations()

@bp.route('/<string:location_uuid>', methods=['PUT'])
@jwt_required()
def update_location(location_uuid):
    """更新位置信息"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = LocationService(db)
    
    try:
        data = LocationUpdateRequest.model_validate_json(request.get_data())
    except ValidationError as e:
        return APIResponse.validation_error(e.errors())
    
    return service.update_location(location_uuid, data)

@bp.route('/<string:location_uuid>', methods=['DELETE'])
@jwt_required()
def delete_location(location_uuid):
    """删除位置记录"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = LocationService(db)
    return service.delete_location(location_uuid)
