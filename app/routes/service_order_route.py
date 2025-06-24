from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from pydantic import ValidationError
from app.services.service_order_service import ServiceOrderService
from app.schemas.service_order_schema import (
    ServiceOrderCreateRequest,
    ServiceOrderUpdateRequest
)
from app.utils.response import APIResponse
from app.db import get_db_session

bp = Blueprint('service_orders', __name__, url_prefix='/api/service_orders')

@bp.route('', methods=['POST'])
@jwt_required()
def create_service_order():
    """创建新服务订单"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
    
    service = ServiceOrderService(db)
    
    try:
        data = ServiceOrderCreateRequest.model_validate_json(request.get_data())
    except ValidationError as e:
        return APIResponse.validation_error(e.errors())
    
    return service.create_service_order(data)

@bp.route('/<string:service_order_uuid>', methods=['GET'])
@jwt_required()
def get_service_order(service_order_uuid):
    """根据UUID获取订单详情"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = ServiceOrderService(db)
    return service.get_service_order_by_uuid(service_order_uuid)

@bp.route('', methods=['GET'])
@jwt_required()
def get_all_service_orders():
    """获取所有订单列表"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = ServiceOrderService(db)
    return service.get_all_service_orders()

@bp.route('/<string:service_order_uuid>', methods=['PUT'])
@jwt_required()
def update_service_order(service_order_uuid):
    """更新订单信息"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = ServiceOrderService(db)
    
    try:
        data = ServiceOrderUpdateRequest.model_validate_json(request.get_data())
    except ValidationError as e:
        return APIResponse.validation_error(e.errors())
    
    return service.update_service_order(service_order_uuid, data)

@bp.route('/<string:service_order_uuid>', methods=['DELETE'])
@jwt_required()
def delete_service_order(service_order_uuid):
    """删除订单"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = ServiceOrderService(db)
    return service.delete_service_order(service_order_uuid)
