from flask import Blueprint, request
from flask_jwt_extended import jwt_required
from pydantic import ValidationError
from app.services.feedback_service import FeedbackService
from app.schemas.feedback_schema import (
    FeedbackCreateRequest,
    FeedbackUpdateRequest
)
from app.utils.response import APIResponse
from app.db import get_db_session

bp = Blueprint('feedbacks', __name__, url_prefix='/api/feedbacks')

@bp.route('', methods=['POST'])
@jwt_required()
def create_feedback():
    """创建新反馈记录"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
    
    service = FeedbackService(db)
    
    try:
        data = FeedbackCreateRequest.model_validate_json(request.get_data())
    except ValidationError as e:
        return APIResponse.validation_error(e.errors())
    
    return service.create_feedback(data)

@bp.route('/<string:feedback_uuid>', methods=['GET'])
@jwt_required()
def get_feedback(feedback_uuid):
    """根据UUID获取反馈详情"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = FeedbackService(db)
    return service.get_feedback_by_uuid(feedback_uuid)

@bp.route('', methods=['GET'])
@jwt_required()
def get_all_feedbacks():
    """获取所有反馈记录"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = FeedbackService(db)
    return service.get_all_feedbacks()

@bp.route('/<string:feedback_uuid>', methods=['PUT'])
@jwt_required()
def update_feedback(feedback_uuid):
    """更新反馈信息"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = FeedbackService(db)
    
    try:
        data = FeedbackUpdateRequest.model_validate_json(request.get_data())
    except ValidationError as e:
        return APIResponse.validation_error(e.errors())
    
    return service.update_feedback(feedback_uuid, data)

@bp.route('/<string:feedback_uuid>', methods=['DELETE'])
@jwt_required()
def delete_feedback(feedback_uuid):
    """删除反馈记录"""
    db = get_db_session()
    if db is None:
        return APIResponse.server_error("数据库连接失败")
        
    service = FeedbackService(db)
    return service.delete_feedback(feedback_uuid)
