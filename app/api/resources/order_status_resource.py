"""订单状态管理API资源"""
from flask_restx import Resource, fields
from flask_jwt_extended import jwt_required
from app.api import api
from app.api.namespaces import order_status_ns
from app.services.order_status_service import OrderStatusService
from app.schemas.order_status_schema import (
    OrderStatusCreateRequest,
    OrderStatusUpdateRequest
)
from app.utils.response import APIResponse
from app.db import get_db_session

# 定义请求/响应模型
order_status_model = order_status_ns.model('OrderStatus', {
    'uuid': fields.String(description='订单状态唯一标识'),
    'status': fields.String(
        required=True,
        description='订单状态',
        enum=['pending', 'matched', 'in_progress', 'unpaid', 'completed', 'cancelled', 'failed']
    )
})

@order_status_ns.route('')
class OrderStatusList(Resource):
    @order_status_ns.doc(security='Bearer Auth')
    @order_status_ns.response(200, '成功获取订单状态列表')
    @order_status_ns.response(500, '服务器错误')
    @jwt_required()
    def get(self):
        """获取所有订单状态列表"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = OrderStatusService(db)
        return service.get_all_order_statuses()

    @order_status_ns.doc(security='Bearer Auth')
    @order_status_ns.expect(order_status_model, validate=True)
    @order_status_ns.response(201, '订单状态创建成功')
    @order_status_ns.response(400, '验证错误')
    @order_status_ns.response(500, '服务器错误')
    @jwt_required()
    def post(self):
        """创建新订单状态"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
        
        service = OrderStatusService(db)
        data = OrderStatusCreateRequest(**api.payload)
        return service.create_order_status(data)

@order_status_ns.route('/&lt;string:order_status_uuid&gt;')
@order_status_ns.param('order_status_uuid', '订单状态UUID')
class OrderStatusDetail(Resource):
    @order_status_ns.doc(security='Bearer Auth')
    @order_status_ns.response(200, '成功获取订单状态详情')
    @order_status_ns.response(404, '订单状态不存在')
    @order_status_ns.response(500, '服务器错误')
    @jwt_required()
    def get(self, order_status_uuid):
        """根据UUID获取订单状态详情"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = OrderStatusService(db)
        return service.get_order_status_by_uuid(order_status_uuid)

    @order_status_ns.doc(security='Bearer Auth')
    @order_status_ns.expect(order_status_model, validate=True)
    @order_status_ns.response(200, '订单状态更新成功')
    @order_status_ns.response(400, '验证错误')
    @order_status_ns.response(404, '订单状态不存在')
    @order_status_ns.response(500, '服务器错误')
    @jwt_required()
    def put(self, order_status_uuid):
        """更新订单状态信息"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = OrderStatusService(db)
        data = OrderStatusUpdateRequest(**api.payload)
        return service.update_order_status(order_status_uuid, data)

    @order_status_ns.doc(security='Bearer Auth')
    @order_status_ns.response(204, '订单状态删除成功')
    @order_status_ns.response(404, '订单状态不存在')
    @order_status_ns.response(500, '服务器错误')
    @jwt_required()
    def delete(self, order_status_uuid):
        """删除订单状态"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = OrderStatusService(db)
        return service.delete_order_status(order_status_uuid)
