"""位置管理API资源"""
from flask_restx import Resource, fields
from flask_jwt_extended import jwt_required
from app.api import api
from app.api.namespaces import location_ns
from app.services.location_service import LocationService
from app.schemas.location_schema import (
    LocationCreateRequest,
    LocationUpdateRequest
)
from app.utils.response import APIResponse
from app.db import get_db_session

# 定义请求/响应模型
location_model = location_ns.model('Location', {
    'id': fields.Integer(description='位置ID'),
    'user_id': fields.Integer(required=True, description='用户ID'),
    'order_id': fields.Integer(description='订单ID'),
    'latitude': fields.Fixed(
        required=True,
        description='纬度',
        decimals=6,
        min=-90,
        max=90
    ),
    'longitude': fields.Fixed(
        required=True,
        description='经度',
        decimals=6,
        min=-180,
        max=180
    ),
    'recorded_at': fields.DateTime(description='记录时间')
})

@location_ns.route('')
class LocationList(Resource):
    @location_ns.doc(security='Bearer Auth')
    @location_ns.response(200, '成功获取位置列表')
    @location_ns.response(500, '服务器错误')
    @jwt_required()
    def get(self):
        """获取所有位置列表"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = LocationService(db)
        return service.get_all_locations()

    @location_ns.doc(security='Bearer Auth')
    @location_ns.expect(location_model, validate=True)
    @location_ns.response(201, '位置创建成功')
    @location_ns.response(400, '验证错误')
    @location_ns.response(500, '服务器错误')
    @jwt_required()
    def post(self):
        """创建新位置记录"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
        
        service = LocationService(db)
        data = LocationCreateRequest(**api.payload)
        return service.create_location(data)

@location_ns.route('/&lt;string:location_uuid&gt;')
@location_ns.param('location_uuid', '位置UUID')
class LocationDetail(Resource):
    @location_ns.doc(security='Bearer Auth')
    @location_ns.response(200, '成功获取位置详情')
    @location_ns.response(404, '位置不存在')
    @location_ns.response(500, '服务器错误')
    @jwt_required()
    def get(self, location_uuid):
        """根据UUID获取位置详情"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = LocationService(db)
        return service.get_location_by_uuid(location_uuid)

    @location_ns.doc(security='Bearer Auth')
    @location_ns.expect(location_model, validate=True)
    @location_ns.response(200, '位置更新成功')
    @location_ns.response(400, '验证错误')
    @location_ns.response(404, '位置不存在')
    @location_ns.response(500, '服务器错误')
    @jwt_required()
    def put(self, location_uuid):
        """更新位置信息"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = LocationService(db)
        data = LocationUpdateRequest(**api.payload)
        return service.update_location(location_uuid, data)

    @location_ns.doc(security='Bearer Auth')
    @location_ns.response(204, '位置删除成功')
    @location_ns.response(404, '位置不存在')
    @location_ns.response(500, '服务器错误')
    @jwt_required()
    def delete(self, location_uuid):
        """删除位置记录"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = LocationService(db)
        return service.delete_location(location_uuid)
