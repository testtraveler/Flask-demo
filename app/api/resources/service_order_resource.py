"""服务订单管理API资源"""
from flask_restx import Resource, fields
from flask_jwt_extended import jwt_required
from app.api import api
from app.api.namespaces import service_order_ns
from app.services.service_order_service import ServiceOrderService
from app.schemas.service_order_schema import (
    ServiceOrderCreateRequest,
    ServiceOrderUpdateRequest
)
from app.utils.response import APIResponse
from app.db import get_db_session

# 定义请求/响应模型
service_order_model = service_order_ns.model('ServiceOrder', {
    'id': fields.Integer(description='订单ID'),
    'customer_id': fields.Integer(required=True, description='顾客ID'),
    'companion_id': fields.Integer(required=True, description='陪伴者ID'),
    'service_type_id': fields.Integer(required=True, description='服务类型ID'),
    'order_status_id': fields.Integer(required=True, description='订单状态ID'),
    'scheduled_time': fields.DateTime(required=True, description='预约时间'),
    'duration_minutes': fields.Integer(required=True, description='服务时长(分钟)'),
    'address': fields.String(
        required=True,
        description='服务地址',
        max_length=255
    )
})

@service_order_ns.route('')
class ServiceOrderList(Resource):
    @service_order_ns.doc(security='Bearer Auth')
    @service_order_ns.response(200, '成功获取服务订单列表')
    @service_order_ns.response(500, '服务器错误')
    @jwt_required()
    def get(self):
        """获取所有服务订单列表"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = ServiceOrderService(db)
        return service.get_all_service_orders()

    @service_order_ns.doc(security='Bearer Auth')
    @service_order_ns.expect(service_order_model, validate=True)
    @service_order_ns.response(201, '服务订单创建成功')
    @service_order_ns.response(400, '验证错误')
    @service_order_ns.response(500, '服务器错误')
    @jwt_required()
    def post(self):
        """创建新服务订单"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
        
        service = ServiceOrderService(db)
        data = ServiceOrderCreateRequest(**api.payload)
        return service.create_service_order(data)

@service_order_ns.route('/&lt;string:service_order_uuid&gt;')
@service_order_ns.param('service_order_uuid', '服务订单UUID')
class ServiceOrderDetail(Resource):
    @service_order_ns.doc(security='Bearer Auth')
    @service_order_ns.response(200, '成功获取服务订单详情')
    @service_order_ns.response(404, '服务订单不存在')
    @service_order_ns.response(500, '服务器错误')
    @jwt_required()
    def get(self, service_order_uuid):
        """根据UUID获取服务订单详情"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = ServiceOrderService(db)
        return service.get_service_order_by_uuid(service_order_uuid)

    @service_order_ns.doc(security='Bearer Auth')
    @service_order_ns.expect(service_order_model, validate=True)
    @service_order_ns.response(200, '服务订单更新成功')
    @service_order_ns.response(400, '验证错误')
    @service_order_ns.response(404, '服务订单不存在')
    @service_order_ns.response(500, '服务器错误')
    @jwt_required()
    def put(self, service_order_uuid):
        """更新服务订单信息"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = ServiceOrderService(db)
        data = ServiceOrderUpdateRequest(**api.payload)
        return service.update_service_order(service_order_uuid, data)

    @service_order_ns.doc(security='Bearer Auth')
    @service_order_ns.response(204, '服务订单删除成功')
    @service_order_ns.response(404, '服务订单不存在')
    @service_order_ns.response(500, '服务器错误')
    @jwt_required()
    def delete(self, service_order_uuid):
        """删除服务订单"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = ServiceOrderService(db)
        return service.delete_service_order(service_order_uuid)
