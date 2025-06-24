from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from pydantic import ValidationError
from app.services.pet_service import PetService
from app.schemas.pet_schema import (
    PetCreateRequest,
    PetUpdateRequest
)
from app.utils.response import APIResponse
from app.db import get_db_session

bp = Blueprint('pets', __name__, url_prefix='/api/pets')

@bp.route('', methods=['POST'])
@jwt_required()
def create_pet():
    """创建新宠物"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
    
    service = PetService(db)
    
    try:
        data = PetCreateRequest.model_validate_json(request.get_data())
    except ValidationError as e:
        return APIResponse.validation_error(e.errors())
    
    return service.create_pet(data)

@bp.route('/<string:pet_uuid>', methods=['GET'])
@jwt_required()
def get_pet(pet_uuid):
    """根据UUID获取宠物详情"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = PetService(db)
    return service.get_pet_by_uuid(pet_uuid)

@bp.route('', methods=['GET'])
@jwt_required()
def get_all_pets():
    """获取所有宠物列表"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = PetService(db)
    return service.get_all_pets()

@bp.route('/<string:pet_uuid>', methods=['PUT'])
@jwt_required()
def update_pet(pet_uuid):
    """更新宠物信息"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = PetService(db)
    
    try:
        data = PetUpdateRequest.model_validate_json(request.get_data())
    except ValidationError as e:
        return APIResponse.validation_error(e.errors())
    
    return service.update_pet(pet_uuid, data)

@bp.route('/<string:pet_uuid>', methods=['DELETE'])
@jwt_required()
def delete_pet(pet_uuid):
    """删除宠物"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = PetService(db)
    return service.delete_pet(pet_uuid)
