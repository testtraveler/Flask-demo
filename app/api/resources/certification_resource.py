"""认证管理API资源"""
from flask_restx import Resource, fields
from flask_jwt_extended import jwt_required
from app.api import api
from app.api.namespaces import certification_ns
from app.services.certification_service import CertificationService
from app.schemas.certification_schema import (
    CertificationCreateRequest,
    CertificationUpdateRequest
)
from app.utils.response import APIResponse
from app.db import get_db_session

# 定义请求/响应模型
certification_model = certification_ns.model('Certification', {
    'uuid': fields.String(description='认证唯一标识'),
    'name': fields.String(
        required=True,
        description='认证名称',
        max_length=100
    ),
    'description': fields.String(
        description='认证描述',
        max_length=255
    )
})

@certification_ns.route('')
class CertificationList(Resource):
    @certification_ns.doc(security='Bearer Auth')
    @certification_ns.response(200, '成功获取认证列表')
    @certification_ns.response(500, '服务器错误')
    @jwt_required()
    def get(self):
        """获取所有认证列表"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = CertificationService(db)
        return service.get_all_certifications()

    @certification_ns.doc(security='Bearer Auth')
    @certification_ns.expect(certification_model, validate=True)
    @certification_ns.response(201, '认证创建成功')
    @certification_ns.response(400, '验证错误')
    @certification_ns.response(500, '服务器错误')
    @jwt_required()
    def post(self):
        """创建新认证"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
        
        service = CertificationService(db)
        data = CertificationCreateRequest(**api.payload)
        return service.create_certification(data)

@certification_ns.route('/&lt;string:certification_uuid&gt;')
@certification_ns.param('certification_uuid', '认证UUID')
class CertificationDetail(Resource):
    @certification_ns.doc(security='Bearer Auth')
    @certification_ns.response(200, '成功获取认证详情')
    @certification_ns.response(404, '认证不存在')
    @certification_ns.response(500, '服务器错误')
    @jwt_required()
    def get(self, certification_uuid):
        """根据UUID获取认证详情"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = CertificationService(db)
        return service.get_certification_by_uuid(certification_uuid)

    @certification_ns.doc(security='Bearer Auth')
    @certification_ns.expect(certification_model, validate=True)
    @certification_ns.response(200, '认证更新成功')
    @certification_ns.response(400, '验证错误')
    @certification_ns.response(404, '认证不存在')
    @certification_ns.response(500, '服务器错误')
    @jwt_required()
    def put(self, certification_uuid):
        """更新认证信息"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = CertificationService(db)
        data = CertificationUpdateRequest(**api.payload)
        return service.update_certification(certification_uuid, data)

    @certification_ns.doc(security='Bearer Auth')
    @certification_ns.response(204, '认证删除成功')
    @certification_ns.response(404, '认证不存在')
    @certification_ns.response(500, '服务器错误')
    @jwt_required()
    def delete(self, certification_uuid):
        """删除认证"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = CertificationService(db)
        return service.delete_certification(certification_uuid)
