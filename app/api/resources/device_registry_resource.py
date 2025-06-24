"""设备注册管理API资源"""
from flask_restx import Resource, fields
from flask_jwt_extended import jwt_required
from app.api import api
from app.api.namespaces import device_registry_ns
from app.services.device_registry_service import DeviceRegistryService
from app.schemas.device_registry_schema import (
    DeviceRegistryCreateRequest,
    DeviceRegistryUpdateRequest
)
from app.utils.response import APIResponse
from app.db import get_db_session

# 定义请求/响应模型
device_registry_model = device_registry_ns.model('DeviceRegistry', {
    'id': fields.Integer(description='设备ID'),
    'user_id': fields.Integer(required=True, description='用户ID'),
    'device_type': fields.String(
        required=True,
        description='设备类型',
        max_length=20
    ),
    'mac_address': fields.String(
        required=True,
        description='MAC地址',
        max_length=17
    ),
    'is_active': fields.Boolean(description='是否激活'),
    'registered_at': fields.DateTime(description='注册时间')
})

@device_registry_ns.route('')
class DeviceRegistryList(Resource):
    @device_registry_ns.doc(security='Bearer Auth')
    @device_registry_ns.response(200, '成功获取设备列表')
    @device_registry_ns.response(500, '服务器错误')
    @jwt_required()
    def get(self):
        """获取所有设备列表"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = DeviceRegistryService(db)
        return service.get_all_devices()

    @device_registry_ns.doc(security='Bearer Auth')
    @device_registry_ns.expect(device_registry_model, validate=True)
    @device_registry_ns.response(201, '设备注册成功')
    @device_registry_ns.response(400, '验证错误')
    @device_registry_ns.response(500, '服务器错误')
    @jwt_required()
    def post(self):
        """注册新设备"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
        
        service = DeviceRegistryService(db)
        data = DeviceRegistryCreateRequest(**api.payload)
        return service.register_device(data)

@device_registry_ns.route('/&lt;string:device_uuid&gt;')
@device_registry_ns.param('device_uuid', '设备UUID')
class DeviceRegistryDetail(Resource):
    @device_registry_ns.doc(security='Bearer Auth')
    @device_registry_ns.response(200, '成功获取设备详情')
    @device_registry_ns.response(404, '设备不存在')
    @device_registry_ns.response(500, '服务器错误')
    @jwt_required()
    def get(self, device_uuid):
        """根据UUID获取设备详情"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = DeviceRegistryService(db)
        return service.get_device_by_uuid(device_uuid)

    @device_registry_ns.doc(security='Bearer Auth')
    @device_registry_ns.expect(device_registry_model, validate=True)
    @device_registry_ns.response(200, '设备更新成功')
    @device_registry_ns.response(400, '验证错误')
    @device_registry_ns.response(404, '设备不存在')
    @device_registry_ns.response(500, '服务器错误')
    @jwt_required()
    def put(self, device_uuid):
        """更新设备信息"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = DeviceRegistryService(db)
        data = DeviceRegistryUpdateRequest(**api.payload)
        return service.update_device(device_uuid, data)

    @device_registry_ns.doc(security='Bearer Auth')
    @device_registry_ns.response(204, '设备注销成功')
    @device_registry_ns.response(404, '设备不存在')
    @device_registry_ns.response(500, '服务器错误')
    @jwt_required()
    def delete(self, device_uuid):
        """注销设备"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = DeviceRegistryService(db)
        return service.unregister_device(device_uuid)
