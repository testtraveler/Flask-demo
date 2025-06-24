"""反馈管理API资源"""
from flask_restx import Resource, fields
from flask_jwt_extended import jwt_required
from app.api import api
from app.api.namespaces import feedback_ns
from app.services.feedback_service import FeedbackService
from app.schemas.feedback_schema import (
    FeedbackCreateRequest,
    FeedbackUpdateRequest
)
from app.utils.response import APIResponse
from app.db import get_db_session

# 定义请求/响应模型
feedback_model = feedback_ns.model('Feedback', {
    'id': fields.Integer(description='反馈ID'),
    'user_id': fields.Integer(required=True, description='用户ID'),
    'companion_id': fields.Integer(required=True, description='陪伴者ID'),
    'order_id': fields.Integer(required=True, description='订单ID'),
    'rating': fields.Integer(
        required=True,
        description='评分(1-5)',
        min=1,
        max=5
    ),
    'comment': fields.String(required=True, description='评论内容'),
    'created_at': fields.DateTime(description='创建时间')
})

@feedback_ns.route('')
class FeedbackList(Resource):
    @feedback_ns.doc(security='Bearer Auth')
    @feedback_ns.response(200, '成功获取反馈列表')
    @feedback_ns.response(500, '服务器错误')
    @jwt_required()
    def get(self):
        """获取所有反馈列表"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = FeedbackService(db)
        return service.get_all_feedbacks()

    @feedback_ns.doc(security='Bearer Auth')
    @feedback_ns.expect(feedback_model, validate=True)
    @feedback_ns.response(201, '反馈创建成功')
    @feedback_ns.response(400, '验证错误')
    @feedback_ns.response(500, '服务器错误')
    @jwt_required()
    def post(self):
        """创建新反馈"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
        
        service = FeedbackService(db)
        data = FeedbackCreateRequest(**api.payload)
        return service.create_feedback(data)

@feedback_ns.route('/&lt;string:feedback_uuid&gt;')
@feedback_ns.param('feedback_uuid', '反馈UUID')
class FeedbackDetail(Resource):
    @feedback_ns.doc(security='Bearer Auth')
    @feedback_ns.response(200, '成功获取反馈详情')
    @feedback_ns.response(404, '反馈不存在')
    @feedback_ns.response(500, '服务器错误')
    @jwt_required()
    def get(self, feedback_uuid):
        """根据UUID获取反馈详情"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = FeedbackService(db)
        return service.get_feedback_by_uuid(feedback_uuid)

    @feedback_ns.doc(security='Bearer Auth')
    @feedback_ns.expect(feedback_model, validate=True)
    @feedback_ns.response(200, '反馈更新成功')
    @feedback_ns.response(400, '验证错误')
    @feedback_ns.response(404, '反馈不存在')
    @feedback_ns.response(500, '服务器错误')
    @jwt_required()
    def put(self, feedback_uuid):
        """更新反馈信息"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = FeedbackService(db)
        data = FeedbackUpdateRequest(**api.payload)
        return service.update_feedback(feedback_uuid, data)

    @feedback_ns.doc(security='Bearer Auth')
    @feedback_ns.response(204, '反馈删除成功')
    @feedback_ns.response(404, '反馈不存在')
    @feedback_ns.response(500, '服务器错误')
    @jwt_required()
    def delete(self, feedback_uuid):
        """删除反馈"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = FeedbackService(db)
        return service.delete_feedback(feedback_uuid)
