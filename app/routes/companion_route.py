from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from pydantic import ValidationError
from app.services.companion_service import CompanionService
from app.schemas.companion_schema import (
    CompanionCreateRequest,
    CompanionUpdateRequest
)
from app.utils.response import APIResponse
from app.db import get_db_session

bp = Blueprint('companions', __name__, url_prefix='/api/companions')

@bp.route('', methods=['POST'])
@jwt_required()
def create_companion():
    """创建新陪伴者"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
    
    service = CompanionService(db)
    
    try:
        data = CompanionCreateRequest.model_validate_json(request.get_data())
    except ValidationError as e:
        return APIResponse.validation_error(e.errors())
    
    return service.create_companion(data)

@bp.route('/<string:companion_uuid>', methods=['GET'])
@jwt_required()
def get_companion(companion_uuid):
    """根据UUID获取陪伴者详情"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = CompanionService(db)
    return service.get_companion_by_uuid(companion_uuid)

@bp.route('', methods=['GET'])
@jwt_required()
def get_all_companions():
    """获取所有陪伴者列表"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = CompanionService(db)
    return service.get_all_companions()

@bp.route('/<string:companion_uuid>', methods=['PUT'])
@jwt_required()
def update_companion(companion_uuid):
    """更新陪伴者信息"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = CompanionService(db)
    
    try:
        data = CompanionUpdateRequest.model_validate_json(request.get_data())
    except ValidationError as e:
        return APIResponse.validation_error(e.errors())
    
    return service.update_companion(companion_uuid, data)

@bp.route('/<string:companion_uuid>', methods=['DELETE'])
@jwt_required()
def delete_companion(companion_uuid):
    """删除陪伴者"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = CompanionService(db)
    return service.delete_companion(companion_uuid)
