"""用户角色管理API资源"""
from flask_restx import Resource, fields
from flask_jwt_extended import jwt_required
from app.api import api
from app.api.namespaces import user_role_ns
from app.services.user_role_service import UserRoleService
from app.schemas.user_role_schema import (
    UserRoleCreateRequest,
    UserRoleUpdateRequest
)
from app.utils.response import APIResponse
from app.db import get_db_session

# 定义请求/响应模型
role_model = user_role_ns.model('Role', {
    'uuid': fields.String(description='角色唯一标识'),
    'name': fields.String(
        required=True,
        description='角色名称(唯一,最大20字符)',
        max_length=20
    )
})

@user_role_ns.route('')
class UserRoleList(Resource):
    @user_role_ns.doc(security='Bearer Auth')
    @user_role_ns.response(200, '成功获取角色列表')
    @user_role_ns.response(500, '服务器错误')
    @jwt_required()
    def get(self):
        """获取所有角色列表"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = UserRoleService(db)
        return service.get_all_roles()

    @user_role_ns.doc(security='Bearer Auth')
    @user_role_ns.expect(role_model, validate=True)
    @user_role_ns.response(201, '角色创建成功')
    @user_role_ns.response(400, '验证错误')
    @user_role_ns.response(500, '服务器错误')
    @jwt_required()
    def post(self):
        """创建新用户角色"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
        
        service = UserRoleService(db)
        data = UserRoleCreateRequest(**api.payload)
        return service.create_role(data)

@user_role_ns.route('/&lt;string:role_uuid&gt;')
@user_role_ns.param('role_uuid', '角色UUID')
class UserRoleDetail(Resource):
    @user_role_ns.doc(security='Bearer Auth')
    @user_role_ns.response(200, '成功获取角色详情')
    @user_role_ns.response(404, '角色不存在')
    @user_role_ns.response(500, '服务器错误')
    @jwt_required()
    def get(self, role_uuid):
        """根据UUID获取角色详情"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = UserRoleService(db)
        return service.get_role_by_uuid(role_uuid)

    @user_role_ns.doc(security='Bearer Auth')
    @user_role_ns.expect(role_model, validate=True)
    @user_role_ns.response(200, '角色更新成功')
    @user_role_ns.response(400, '验证错误')
    @user_role_ns.response(404, '角色不存在')
    @user_role_ns.response(500, '服务器错误')
    @jwt_required()
    def put(self, role_uuid):
        """更新角色信息"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = UserRoleService(db)
        data = UserRoleUpdateRequest(**api.payload)
        return service.update_role(role_uuid, data)

    @user_role_ns.doc(security='Bearer Auth')
    @user_role_ns.response(204, '角色删除成功')
    @user_role_ns.response(404, '角色不存在')
    @user_role_ns.response(500, '服务器错误')
    @jwt_required()
    def delete(self, role_uuid):
        """删除角色"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = UserRoleService(db)
        return service.delete_role(role_uuid)
