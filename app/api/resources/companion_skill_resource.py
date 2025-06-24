"""陪伴者技能管理API资源"""
from flask_restx import Resource, fields
from flask_jwt_extended import jwt_required
from app.api import api
from app.api.namespaces import companion_skill_ns
from app.services.companion_skill_service import CompanionSkillService
from app.schemas.companion_skill_schema import (
    CompanionSkillCreateRequest,
    CompanionSkillUpdateRequest
)
from app.utils.response import APIResponse
from app.db import get_db_session

# 定义请求/响应模型
companion_skill_model = companion_skill_ns.model('CompanionSkill', {
    'id': fields.Integer(description='技能ID'),
    'companion_id': fields.Integer(required=True, description='陪伴者ID'),
    'service_type_id': fields.Integer(required=True, description='服务类型ID'),
    'proficiency_level': fields.String(
        required=True,
        description='熟练度等级',
        enum=['Inexperienced', 'Competent', 'Skilled', 'Advanced', 'Expert'],
        default='Inexperienced'
    )
})

@companion_skill_ns.route('')
class CompanionSkillList(Resource):
    @companion_skill_ns.doc(security='Bearer Auth')
    @companion_skill_ns.response(200, '成功获取技能列表')
    @companion_skill_ns.response(500, '服务器错误')
    @jwt_required()
    def get(self):
        """获取所有技能列表"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = CompanionSkillService(db)
        return service.get_all_companion_skills()

    @companion_skill_ns.doc(security='Bearer Auth')
    @companion_skill_ns.expect(companion_skill_model, validate=True)
    @companion_skill_ns.response(201, '技能创建成功')
    @companion_skill_ns.response(400, '验证错误')
    @companion_skill_ns.response(500, '服务器错误')
    @jwt_required()
    def post(self):
        """创建新技能"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
        
        service = CompanionSkillService(db)
        data = CompanionSkillCreateRequest(**api.payload)
        return service.create_companion_skill(data)

@companion_skill_ns.route('/&lt;string:skill_uuid&gt;')
@companion_skill_ns.param('skill_uuid', '技能UUID')
class CompanionSkillDetail(Resource):
    @companion_skill_ns.doc(security='Bearer Auth')
    @companion_skill_ns.response(200, '成功获取技能详情')
    @companion_skill_ns.response(404, '技能不存在')
    @companion_skill_ns.response(500, '服务器错误')
    @jwt_required()
    def get(self, skill_uuid):
        """根据UUID获取技能详情"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = CompanionSkillService(db)
        return service.get_companion_skill_by_uuid(skill_uuid)

    @companion_skill_ns.doc(security='Bearer Auth')
    @companion_skill_ns.expect(companion_skill_model, validate=True)
    @companion_skill_ns.response(200, '技能更新成功')
    @companion_skill_ns.response(400, '验证错误')
    @companion_skill_ns.response(404, '技能不存在')
    @companion_skill_ns.response(500, '服务器错误')
    @jwt_required()
    def put(self, skill_uuid):
        """更新技能信息"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = CompanionSkillService(db)
        data = CompanionSkillUpdateRequest(**api.payload)
        return service.update_companion_skill(skill_uuid, data)

    @companion_skill_ns.doc(security='Bearer Auth')
    @companion_skill_ns.response(204, '技能删除成功')
    @companion_skill_ns.response(404, '技能不存在')
    @companion_skill_ns.response(500, '服务器错误')
    @jwt_required()
    def delete(self, skill_uuid):
        """删除技能"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = CompanionSkillService(db)
        return service.delete_companion_skill(skill_uuid)
