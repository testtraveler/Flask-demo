from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from pydantic import ValidationError
from app.services.certification_service import CertificationService
from app.schemas.certification_schema import (
    CertificationCreateRequest,
    CertificationUpdateRequest
)
from app.utils.response import APIResponse
from app.db import get_db_session

bp = Blueprint('certifications', __name__, url_prefix='/api/certifications')

@bp.route('', methods=['POST'])
@jwt_required()
def create_certification():
    """创建新证书"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
    
    service = CertificationService(db)
    
    try:
        data = CertificationCreateRequest.model_validate_json(request.get_data())
    except ValidationError as e:
        return APIResponse.validation_error(e.errors())
    
    return service.create_certification(data)

@bp.route('/<string:cert_uuid>', methods=['GET'])
@jwt_required()
def get_certification(cert_uuid):
    """根据UUID获取证书详情"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = CertificationService(db)
    return service.get_certification_by_uuid(cert_uuid)

@bp.route('', methods=['GET'])
@jwt_required()
def get_all_certifications():
    """获取所有证书列表"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = CertificationService(db)
    return service.get_all_certifications()

@bp.route('/<string:cert_uuid>', methods=['PUT'])
@jwt_required()
def update_certification(cert_uuid):
    """更新证书信息"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = CertificationService(db)
    
    try:
        data = CertificationUpdateRequest.model_validate_json(request.get_data())
    except ValidationError as e:
        return APIResponse.validation_error(e.errors())
    
    return service.update_certification(cert_uuid, data)

@bp.route('/<string:cert_uuid>', methods=['DELETE'])
@jwt_required()
def delete_certification(cert_uuid):
    """删除证书"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = CertificationService(db)
    return service.delete_certification(cert_uuid)
