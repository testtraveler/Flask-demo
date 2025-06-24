from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from pydantic import ValidationError
from app.services.device_registry_service import DeviceRegistryService
from app.schemas.device_registry_schema import (
    DeviceRegistryCreateRequest,
    DeviceRegistryUpdateRequest
)
from app.utils.response import APIResponse
from app.db import get_db_session

bp = Blueprint('devices', __name__, url_prefix='/api/devices')

@bp.route('', methods=['POST'])
@jwt_required()
def create_device():
    """注册新设备"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
    
    service = DeviceRegistryService(db)
    
    try:
        data = DeviceRegistryCreateRequest.model_validate_json(request.get_data())
    except ValidationError as e:
        return APIResponse.validation_error(e.errors())
    
    return service.create_device(data)

@bp.route('/<string:device_uuid>', methods=['GET'])
@jwt_required()
def get_device(device_uuid):
    """根据UUID获取设备详情"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = DeviceRegistryService(db)
    return service.get_device_by_uuid(device_uuid)

@bp.route('', methods=['GET'])
@jwt_required()
def get_all_devices():
    """获取所有注册设备"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = DeviceRegistryService(db)
    return service.get_all_devices()

@bp.route('/<string:device_uuid>', methods=['PUT'])
@jwt_required()
def update_device(device_uuid):
    """更新设备信息"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = DeviceRegistryService(db)
    
    try:
        data = DeviceRegistryUpdateRequest.model_validate_json(request.get_data())
    except ValidationError as e:
        return APIResponse.validation_error(e.errors())
    
    return service.update_device(device_uuid, data)

@bp.route('/<string:device_uuid>', methods=['DELETE'])
@jwt_required()
def delete_device(device_uuid):
    """删除设备"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = DeviceRegistryService(db)
    return service.delete_device(device_uuid)
