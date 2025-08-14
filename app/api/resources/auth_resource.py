"""认证鉴权API资源"""
from flask import request
from flask_restx import Resource, fields
from flask_jwt_extended import create_access_token, jwt_required
from app.api import api
from app.api.namespaces import auth_ns
from app.services.auth_service import AuthService
from app.schemas.auth_schema import (
    LoginRequest,
    RegisterRequest,
    TokenResponse
)
from app.utils.response import APIResponse
from app.db import get_db_session

# 定义请求/响应模型
login_model = auth_ns.model('Login', {
    'user_uuid': fields.String(required=True, description='用户UUID'),
    'password': fields.String(required=True, description='密码', min_length=8, max_length=64)
})

register_model = auth_ns.model('Register', {
    'full_name': fields.String(required=True, description='用户全名', min_length=2, max_length=100),
    'password': fields.String(required=True, description='密码', min_length=8, max_length=64),
    'email': fields.String(required=True, description='邮箱'),
    'phone_number': fields.String(description='手机号', min_length=10, max_length=15),
    'gender': fields.String(description='性别')
})

token_model = auth_ns.model('Token', {
    'access_token': fields.String(description='访问令牌'),
    'token_type': fields.String(default='bearer', description='令牌类型')
})

@auth_ns.route('/login')
class AuthLogin(Resource):
    @auth_ns.doc('user_login')
    @auth_ns.expect(login_model, validate=True)
    @auth_ns.response(200, '登录成功', token_model)
    @auth_ns.response(400, '验证错误')
    @auth_ns.response(401, '认证失败')
    @auth_ns.response(500, '服务器错误')
    def post(self):
        """用户登录"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
        
        try:
            # 调用认证服务
            service = AuthService(db)
            login_data = LoginRequest(**api.payload)
            result = service.authenticate(login_data)
            
            if result.success:
                return APIResponse.success(
                    data=TokenResponse(
                        access_token=result.data['access_token'],
                        token_type='bearer'
                    )
                )
            return result
        except Exception as e:
            return APIResponse.server_error(str(e))

@auth_ns.route('/register')
class AuthRegister(Resource):
    @auth_ns.doc('user_register')
    @auth_ns.expect(register_model, validate=True)
    @auth_ns.response(201, '注册成功', token_model)
    @auth_ns.response(400, '验证错误')
    @auth_ns.response(500, '服务器错误')
    def post(self):
        """用户注册"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
        
        try:
            # 调用注册服务
            service = AuthService(db)
            register_data = RegisterRequest(**api.payload)
            result = service.register(register_data)
            
            if result.success:
                return APIResponse.success(
                    status_code=201,
                    data=TokenResponse(
                        access_token=result.data['access_token'],
                        token_type='bearer'
                    )
                )
            return result
        except Exception as e:
            return APIResponse.server_error(str(e))

@auth_ns.route('/logout')
class AuthLogout(Resource):
    @auth_ns.doc('user_logout', security='Bearer Auth')
    @auth_ns.response(204, '登出成功')
    @auth_ns.response(401, '认证失败')
    @auth_ns.response(500, '服务器错误')
    @jwt_required()
    def post(self):
        """用户登出"""
        db = get_db_session()
        if db is None:
            return APIResponse.server_error("数据库连接失败")
        
        try:
            # 从请求头获取令牌
            auth_header = request.headers.get('Authorization')
            if not auth_header or not auth_header.startswith('Bearer '):
                return APIResponse.unauthorized("缺少有效的认证令牌")
            
            token = auth_header.split(' ')[1]
            
            # 调用登出服务
            service = AuthService(db)
            return service.invalidate_token(token)
        except Exception as e:
            return APIResponse.server_error(str(e))
