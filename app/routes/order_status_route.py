from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from pydantic import ValidationError
from app.services.order_status_service import OrderStatusService
from app.schemas.order_status_schema import (
    OrderStatusCreateRequest,
    OrderStatusUpdateRequest
)
from app.utils.response import APIResponse
from app.db import get_db_session

bp = Blueprint('order_statuses', __name__, url_prefix='/api/order_statuses')

@bp.route('', methods=['POST'])
@jwt_required()
def create_order_status():
    """创建新订单状态"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
    
    service = OrderStatusService(db)
    
    try:
        data = OrderStatusCreateRequest.model_validate_json(request.get_data())
    except ValidationError as e:
        return APIResponse.validation_error(e.errors())
    
    return service.create_order_status(data)

@bp.route('/<string:status_uuid>', methods=['GET'])
@jwt_required()
def get_order_status(status_uuid):
    """根据UUID获取订单状态详情"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = OrderStatusService(db)
    return service.get_order_status_by_uuid(status_uuid)

@bp.route('', methods=['GET'])
@jwt_required()
def get_all_order_statuses():
    """获取所有订单状态列表"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = OrderStatusService(db)
    return service.get_all_order_statuses()

@bp.route('/<string:status_uuid>', methods=['PUT'])
@jwt_required()
def update_order_status(status_uuid):
    """更新订单状态信息"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = OrderStatusService(db)
    
    try:
        data = OrderStatusUpdateRequest.model_validate_json(request.get_data())
    except ValidationError as e:
        return APIResponse.validation_error(e.errors())
    
    return service.update_order_status(status_uuid, data)

@bp.route('/<string:status_uuid>', methods=['DELETE'])
@jwt_required()
def delete_order_status(status_uuid):
    """删除订单状态"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = OrderStatusService(db)
    return service.delete_order_status(status_uuid)
