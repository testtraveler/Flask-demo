"""服务类型管理API资源"""
from flask_restx import Resource, fields
from flask_jwt_extended import jwt_required
from app.api import api
from app.api.namespaces import service_type_ns
from app.services.service_type_service import ServiceTypeService
from app.schemas.service_type_schema import (
    ServiceTypeCreateRequest,
    ServiceTypeUpdateRequest
)
from app.utils.response import APIResponse
from app.db import get_db_session

# 定义请求/响应模型
service_type_model = service_type_ns.model('ServiceType', {
    'uuid': fields.String(description='服务类型唯一标识'),
    'name': fields.String(
        required=True,
        description='服务类型名称(唯一,最大255字符)',
        max_length=255
    ),
    'description': fields.String(description='服务类型描述')
})

@service_type_ns.route('')
class ServiceTypeList(Resource):
    @service_type_ns.doc(security='Bearer Auth')
    @service_type_ns.response(200, '成功获取服务类型列表')
    @service_type_ns.response(500, '服务器错误')
    @jwt_required()
    def get(self):
        """获取所有服务类型列表"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = ServiceTypeService(db)
        return service.get_all_service_types()

    @service_type_ns.doc(security='Bearer Auth')
    @service_type_ns.expect(service_type_model, validate=True)
    @service_type_ns.response(201, '服务类型创建成功')
    @service_type_ns.response(400, '验证错误')
    @service_type_ns.response(500, '服务器错误')
    @jwt_required()
    def post(self):
        """创建新服务类型"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
        
        service = ServiceTypeService(db)
        data = ServiceTypeCreateRequest(**api.payload)
        return service.create_service_type(data)

@service_type_ns.route('/&lt;string:service_type_uuid&gt;')
@service_type_ns.param('service_type_uuid', '服务类型UUID')
class ServiceTypeDetail(Resource):
    @service_type_ns.doc(security='Bearer Auth')
    @service_type_ns.response(200, '成功获取服务类型详情')
    @service_type_ns.response(404, '服务类型不存在')
    @service_type_ns.response(500, '服务器错误')
    @jwt_required()
    def get(self, service_type_uuid):
        """根据UUID获取服务类型详情"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = ServiceTypeService(db)
        return service.get_service_type_by_uuid(service_type_uuid)

    @service_type_ns.doc(security='Bearer Auth')
    @service_type_ns.expect(service_type_model, validate=True)
    @service_type_ns.response(200, '服务类型更新成功')
    @service_type_ns.response(400, '验证错误')
    @service_type_ns.response(404, '服务类型不存在')
    @service_type_ns.response(500, '服务器错误')
    @jwt_required()
    def put(self, service_type_uuid):
        """更新服务类型信息"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = ServiceTypeService(db)
        data = ServiceTypeUpdateRequest(**api.payload)
        return service.update_service_type(service_type_uuid, data)

    @service_type_ns.doc(security='Bearer Auth')
    @service_type_ns.response(204, '服务类型删除成功')
    @service_type_ns.response(404, '服务类型不存在')
    @service_type_ns.response(500, '服务器错误')
    @jwt_required()
    def delete(self, service_type_uuid):
        """删除服务类型"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = ServiceTypeService(db)
        return service.delete_service_type(service_type_uuid)
