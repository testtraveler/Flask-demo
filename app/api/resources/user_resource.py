"""用户管理API资源"""
from flask_restx import Resource, fields
from flask_jwt_extended import jwt_required
from app.api import api
from app.api.namespaces import user_ns
from app.services.user_service import UserService
from app.schemas.user_schema import (
    UserCreateRequest,
    UserUpdateRequest
)
from app.utils.response import APIResponse
from app.db import get_db_session

# 定义请求/响应模型
user_model = user_ns.model('User', {
    'uuid': fields.String(description='用户唯一标识'),
    'user_role_id': fields.Integer(required=True, description='用户角色ID'),
    'full_name': fields.String(
        required=True,
        description='用户全名',
        max_length=100
    ),
    'phone_number': fields.String(
        description='手机号',
        max_length=15
    ),
    'email': fields.String(
        description='邮箱',
        max_length=100
    ),
    'gender': fields.String(
        description='性别',
        enum=['male', 'female', 'secret'],
        default='secret'
    )
})

@user_ns.route('')
class UserList(Resource):
    @user_ns.doc(security='Bearer Auth')
    @user_ns.response(200, '成功获取用户列表')
    @user_ns.response(500, '服务器错误')
    @jwt_required()
    def get(self):
        """获取所有用户列表"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = UserService(db)
        return service.get_all_users()

    @user_ns.doc(security='Bearer Auth')
    @user_ns.expect(user_model, validate=True)
    @user_ns.response(201, '用户创建成功')
    @user_ns.response(400, '验证错误')
    @user_ns.response(500, '服务器错误')
    @jwt_required()
    def post(self):
        """创建新用户"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
        
        service = UserService(db)
        data = UserCreateRequest(**api.payload)
        return service.create_user(data)

@user_ns.route('/&lt;string:user_uuid&gt;')
@user_ns.param('user_uuid', '用户UUID')
class UserDetail(Resource):
    @user_ns.doc(security='Bearer Auth')
    @user_ns.response(200, '成功获取用户详情')
    @user_ns.response(404, '用户不存在')
    @user_ns.response(500, '服务器错误')
    @jwt_required()
    def get(self, user_uuid):
        """根据UUID获取用户详情"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = UserService(db)
        return service.get_user_by_uuid(user_uuid)

    @user_ns.doc(security='Bearer Auth')
    @user_ns.expect(user_model, validate=True)
    @user_ns.response(200, '用户更新成功')
    @user_ns.response(400, '验证错误')
    @user_ns.response(404, '用户不存在')
    @user_ns.response(500, '服务器错误')
    @jwt_required()
    def put(self, user_uuid):
        """更新用户信息"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = UserService(db)
        data = UserUpdateRequest(**api.payload)
        return service.update_user(user_uuid, data)

    @user_ns.doc(security='Bearer Auth')
    @user_ns.response(204, '用户删除成功')
    @user_ns.response(404, '用户不存在')
    @user_ns.response(500, '服务器错误')
    @jwt_required()
    def delete(self, user_uuid):
        """删除用户"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
            
        service = UserService(db)
        return service.delete_user(user_uuid)
