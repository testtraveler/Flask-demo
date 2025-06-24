from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from pydantic import ValidationError
from app.services.companion_skill_service import CompanionSkillService
from app.schemas.companion_skill_schema import (
    CompanionSkillCreateRequest,
    CompanionSkillUpdateRequest
)
from app.utils.response import APIResponse
from app.db import get_db_session

bp = Blueprint('companion_skills', __name__, url_prefix='/api/companion_skills')

@bp.route('', methods=['POST'])
@jwt_required()
def create_companion_skill():
    """创建新陪伴者技能"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
    
    service = CompanionSkillService(db)
    
    try:
        data = CompanionSkillCreateRequest.model_validate_json(request.get_data())
    except ValidationError as e:
        return APIResponse.validation_error(e.errors())
    
    return service.create_companion_skill(data)

@bp.route('/<string:skill_uuid>', methods=['GET'])
@jwt_required()
def get_companion_skill(skill_uuid):
    """根据UUID获取技能详情"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = CompanionSkillService(db)
    return service.get_companion_skill_by_uuid(skill_uuid)

@bp.route('', methods=['GET'])
@jwt_required()
def get_all_companion_skills():
    """获取所有陪伴者技能"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = CompanionSkillService(db)
    return service.get_all_companion_skills()

@bp.route('/<string:skill_uuid>', methods=['PUT'])
@jwt_required()
def update_companion_skill(skill_uuid):
    """更新技能信息"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = CompanionSkillService(db)
    
    try:
        data = CompanionSkillUpdateRequest.model_validate_json(request.get_data())
    except ValidationError as e:
        return APIResponse.validation_error(e.errors())
    
    return service.update_companion_skill_by_uuid(skill_uuid, data)

@bp.route('/<string:skill_uuid>', methods=['DELETE'])
@jwt_required()
def delete_companion_skill(skill_uuid):
    """删除技能记录"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = CompanionSkillService(db)
    return service.delete_companion_skill_by_uuid(skill_uuid)
