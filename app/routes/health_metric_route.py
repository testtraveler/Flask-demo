from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from pydantic import ValidationError
from app.services.health_metric_service import HealthMetricService
from app.schemas.health_metric_schema import (
    HealthMetricCreateRequest,
    HealthMetricUpdateRequest
)
from app.utils.response import APIResponse
from app.db import get_db_session

bp = Blueprint('health_metrics', __name__, url_prefix='/api/health_metrics')

@bp.route('', methods=['POST'])
@jwt_required()
def create_health_metric():
    """创建新健康指标记录"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
    
    service = HealthMetricService(db)
    
    try:
        data = HealthMetricCreateRequest.model_validate_json(request.get_data())
    except ValidationError as e:
        return APIResponse.validation_error(e.errors())
    
    return service.create_health_metric(data)

@bp.route('/<string:metric_uuid>', methods=['GET'])
@jwt_required()
def get_health_metric(metric_uuid):
    """根据UUID获取健康指标详情"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = HealthMetricService(db)
    return service.get_health_metric_by_uuid(metric_uuid)

@bp.route('', methods=['GET'])
@jwt_required()
def get_all_health_metrics():
    """获取所有健康指标记录"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = HealthMetricService(db)
    return service.get_all_health_metrics()

@bp.route('/<string:metric_uuid>', methods=['PUT'])
@jwt_required()
def update_health_metric(metric_uuid):
    """更新健康指标信息"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = HealthMetricService(db)
    
    try:
        data = HealthMetricUpdateRequest.model_validate_json(request.get_data())
    except ValidationError as e:
        return APIResponse.validation_error(e.errors())
    
    return service.update_health_metric(metric_uuid, data)

@bp.route('/<string:metric_uuid>', methods=['DELETE'])
@jwt_required()
def delete_health_metric(metric_uuid):
    """删除健康指标记录"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = HealthMetricService(db)
    return service.delete_health_metric(metric_uuid)
