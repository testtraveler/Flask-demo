"""陪伴者管理API资源"""
from flask_restx import Resource, fields
from flask_jwt_extended import jwt_required
from app.api import api
from app.api.namespaces import companion_ns
from app.services.companion_service import CompanionService
from app.schemas.companion_schema import (
    CompanionCreateRequest,
    CompanionUpdateRequest
)
from app.utils.response import APIResponse
from app.db import get_db_session

# 定义请求/响应模型
companion_model = companion_ns.model('Companion', {
    'uuid': fields.String(description='陪伴者唯一标识'),
    'id': fields.Integer(required=True, description='用户ID'),
    'certification_id': fields.Integer(required=True, description='认证ID'),
    'service_count': fields.Integer(description='服务次数'),
    'avg_rating': fields.Float(description='平均评分')
})

@companion_ns.route('')
class CompanionList(Resource):
    @companion_ns.doc(security='Bearer Auth')
    @companion_ns.response(200, '成功获取陪伴者列表')
    @companion_ns.response(500, '服务器错误')
    @jwt_required()
    def get(self):
        """获取所有陪伴者列表"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = CompanionService(db)
        return service.get_all_companions()

    @companion_ns.doc(security='Bearer Auth')
    @companion_ns.expect(companion_model, validate=True)
    @companion_ns.response(201, '陪伴者创建成功')
    @companion_ns.response(400, '验证错误')
    @companion_ns.response(500, '服务器错误')
    @jwt_required()
    def post(self):
        """创建新陪伴者"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
        
        service = CompanionService(db)
        data = CompanionCreateRequest(**api.payload)
        return service.create_companion(data)

@companion_ns.route('/&lt;string:companion_uuid&gt;')
@companion_ns.param('companion_uuid', '陪伴者UUID')
class CompanionDetail(Resource):
    @companion_ns.doc(security='Bearer Auth')
    @companion_ns.response(200, '成功获取陪伴者详情')
    @companion_ns.response(404, '陪伴者不存在')
    @companion_ns.response(500, '服务器错误')
    @jwt_required()
    def get(self, companion_uuid):
        """根据UUID获取陪伴者详情"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = CompanionService(db)
        return service.get_companion_by_uuid(companion_uuid)

    @companion_ns.doc(security='Bearer Auth')
    @companion_ns.expect(companion_model, validate=True)
    @companion_ns.response(200, '陪伴者更新成功')
    @companion_ns.response(400, '验证错误')
    @companion_ns.response(404, '陪伴者不存在')
    @companion_ns.response(500, '服务器错误')
    @jwt_required()
    def put(self, companion_uuid):
        """更新陪伴者信息"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = CompanionService(db)
        data = CompanionUpdateRequest(**api.payload)
        return service.update_companion(companion_uuid, data)

    @companion_ns.doc(security='Bearer Auth')
    @companion_ns.response(204, '陪伴者删除成功')
    @companion_ns.response(404, '陪伴者不存在')
    @companion_ns.response(500, '服务器错误')
    @jwt_required()
    def delete(self, companion_uuid):
        """删除陪伴者"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = CompanionService(db)
        return service.delete_companion(companion_uuid)
