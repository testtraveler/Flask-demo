"""宠物管理API资源"""
from flask_restx import Resource, fields
from flask_jwt_extended import jwt_required
from app.api import api
from app.api.namespaces import pet_ns
from app.services.pet_service import PetService
from app.schemas.pet_schema import (
    PetCreateRequest,
    PetUpdateRequest
)
from app.utils.response import APIResponse
from app.db import get_db_session

# 定义请求/响应模型
pet_model = pet_ns.model('Pet', {
    'uuid': fields.String(description='宠物唯一标识'),
    'owner_id': fields.Integer(required=True, description='主人ID'),
    'name': fields.String(
        required=True,
        description='宠物名称',
        max_length=50
    ),
    'pet_type': fields.String(
        required=True,
        description='宠物类型',
        max_length=20
    ),
    'special_notes': fields.String(description='特殊说明')
})

@pet_ns.route('')
class PetList(Resource):
    @pet_ns.doc(security='Bearer Auth')
    @pet_ns.response(200, '成功获取宠物列表')
    @pet_ns.response(500, '服务器错误')
    @jwt_required()
    def get(self):
        """获取所有宠物列表"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = PetService(db)
        return service.get_all_pets()

    @pet_ns.doc(security='Bearer Auth')
    @pet_ns.expect(pet_model, validate=True)
    @pet_ns.response(201, '宠物创建成功')
    @pet_ns.response(400, '验证错误')
    @pet_ns.response(500, '服务器错误')
    @jwt_required()
    def post(self):
        """创建新宠物"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
        
        service = PetService(db)
        data = PetCreateRequest(**api.payload)
        return service.create_pet(data)

@pet_ns.route('/&lt;string:pet_uuid&gt;')
@pet_ns.param('pet_uuid', '宠物UUID')
class PetDetail(Resource):
    @pet_ns.doc(security='Bearer Auth')
    @pet_ns.response(200, '成功获取宠物详情')
    @pet_ns.response(404, '宠物不存在')
    @pet_ns.response(500, '服务器错误')
    @jwt_required()
    def get(self, pet_uuid):
        """根据UUID获取宠物详情"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = PetService(db)
        return service.get_pet_by_uuid(pet_uuid)

    @pet_ns.doc(security='Bearer Auth')
    @pet_ns.expect(pet_model, validate=True)
    @pet_ns.response(200, '宠物更新成功')
    @pet_ns.response(400, '验证错误')
    @pet_ns.response(404, '宠物不存在')
    @pet_ns.response(500, '服务器错误')
    @jwt_required()
    def put(self, pet_uuid):
        """更新宠物信息"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = PetService(db)
        data = PetUpdateRequest(**api.payload)
        return service.update_pet(pet_uuid, data)

    @pet_ns.doc(security='Bearer Auth')
    @pet_ns.response(204, '宠物删除成功')
    @pet_ns.response(404, '宠物不存在')
    @pet_ns.response(500, '服务器错误')
    @jwt_required()
    def delete(self, pet_uuid):
        """删除宠物"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = PetService(db)
        return service.delete_pet(pet_uuid)
