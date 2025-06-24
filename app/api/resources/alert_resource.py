"""告警管理API资源"""
from flask_restx import Resource, fields
from flask_jwt_extended import jwt_required
from app.api import api
from app.api.namespaces import alert_ns
from app.services.alert_service import AlertService
from app.schemas.alert_schema import (
    AlertCreateRequest,
    AlertUpdateRequest
)
from app.utils.response import APIResponse
from app.db import get_db_session

# 定义请求/响应模型
alert_model = alert_ns.model('Alert', {
    'id': fields.Integer(description='告警ID'),
    'user_id': fields.Integer(required=True, description='用户ID'),
    'service_order_id': fields.Integer(description='服务订单ID'),
    'alert_type': fields.String(
        required=True,
        description='告警类型',
        enum=['System', 'Service', 'Billing', 'Security']
    ),
    'message': fields.String(
        required=True,
        description='告警内容',
        max_length=512
    ),
    'severity': fields.String(
        description='严重程度',
        enum=['Low', 'Medium', 'High', 'Critical'],
        default='Medium'
    ),
    'triggered_at': fields.DateTime(description='触发时间'),
    'resolved_at': fields.DateTime(description='解决时间')
})

@alert_ns.route('')
class AlertList(Resource):
    @alert_ns.doc(security='Bearer Auth')
    @alert_ns.response(200, '成功获取告警列表')
    @alert_ns.response(500, '服务器错误')
    @jwt_required()
    def get(self):
        """获取所有告警列表"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = AlertService(db)
        return service.get_all_alerts()

    @alert_ns.doc(security='Bearer Auth')
    @alert_ns.expect(alert_model, validate=True)
    @alert_ns.response(201, '告警创建成功')
    @alert_ns.response(400, '验证错误')
    @alert_ns.response(500, '服务器错误')
    @jwt_required()
    def post(self):
        """创建新告警"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
        
        service = AlertService(db)
        data = AlertCreateRequest(**api.payload)
        return service.create_alert(data)

@alert_ns.route('/&lt;string:alert_uuid&gt;')
@alert_ns.param('alert_uuid', '告警UUID')
class AlertDetail(Resource):
    @alert_ns.doc(security='Bearer Auth')
    @alert_ns.response(200, '成功获取告警详情')
    @alert_ns.response(404, '告警不存在')
    @alert_ns.response(500, '服务器错误')
    @jwt_required()
    def get(self, alert_uuid):
        """根据UUID获取告警详情"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = AlertService(db)
        return service.get_alert_by_uuid(alert_uuid)

    @alert_ns.doc(security='Bearer Auth')
    @alert_ns.expect(alert_model, validate=True)
    @alert_ns.response(200, '告警更新成功')
    @alert_ns.response(400, '验证错误')
    @alert_ns.response(404, '告警不存在')
    @alert_ns.response(500, '服务器错误')
    @jwt_required()
    def put(self, alert_uuid):
        """更新告警信息"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = AlertService(db)
        data = AlertUpdateRequest(**api.payload)
        return service.update_alert(alert_uuid, data)

    @alert_ns.doc(security='Bearer Auth')
    @alert_ns.response(204, '告警删除成功')
    @alert_ns.response(404, '告警不存在')
    @alert_ns.response(500, '服务器错误')
    @jwt_required()
    def delete(self, alert_uuid):
        """删除告警"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = AlertService(db)
        return service.delete_alert(alert_uuid)
