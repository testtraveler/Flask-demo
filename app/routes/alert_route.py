from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from pydantic import ValidationError
from app.services.alert_service import AlertService
from app.schemas.alert_schema import (
    AlertCreateRequest,
    AlertUpdateRequest
)
from app.utils.response import APIResponse
from app.db import get_db_session

bp = Blueprint('alerts', __name__, url_prefix='/api/alerts')

@bp.route('', methods=['POST'])
@jwt_required()
def create_alert():
    """创建新警报记录"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
    
    service = AlertService(db)
    
    try:
        data = AlertCreateRequest.model_validate_json(request.get_data())
    except ValidationError as e:
        return APIResponse.validation_error(e.errors())
    
    return service.create_alert(data)

@bp.route('/<string:alert_uuid>', methods=['GET'])
@jwt_required()
def get_alert(alert_uuid):
    """根据UUID获取警报详情"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = AlertService(db)
    return service.get_alert_by_uuid(alert_uuid)

@bp.route('', methods=['GET'])
@jwt_required()
def get_all_alerts():
    """获取所有警报记录"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = AlertService(db)
    return service.get_all_alerts()

@bp.route('/<string:alert_uuid>', methods=['PUT'])
@jwt_required()
def update_alert(alert_uuid):
    """更新警报信息"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = AlertService(db)
    
    try:
        data = AlertUpdateRequest.model_validate_json(request.get_data())
    except ValidationError as e:
        return APIResponse.validation_error(e.errors())
    
    return service.update_alert(alert_uuid, data)

@bp.route('/<string:alert_uuid>', methods=['DELETE'])
@jwt_required()
def delete_alert(alert_uuid):
    """删除警报记录"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = AlertService(db)
    return service.delete_alert(alert_uuid)
