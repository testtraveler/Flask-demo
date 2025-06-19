from flask_restx import Namespace, Resource, fields
from flask import request
from app.controllers.auth_controller import (
    register_user,
    login_user,
    logout_user,
    get_current_user
)
from app.schemas.user_schema import (
    UserRegisterSchema,
    UserLoginSchema,
    UserProfileSchema
)

# Create namespace
ns = Namespace('auth', description='Authentication operations')

# Define models for Swagger docs
register_model = ns.model('Register', {
    'phone_number': fields.String(required=True, description='User phone number', min_length=11, max_length=15, example='13800138000'),
    'password': fields.String(required=True, description='User password', min_length=8, max_length=32),
    'full_name': fields.String(required=True, description='User full name', min_length=2, max_length=100, example='张三'),
    'user_role_id': fields.Integer(required=True, description='User role ID', min=1)
})

login_model = ns.model('Login', {
    'phone_number': fields.String(required=True, description='User phone number', min_length=11, max_length=15),
    'password': fields.String(required=True, description='User password', min_length=8, max_length=32)
})

user_model = ns.model('User', {
    'id': fields.String(description='User ID (UUID)', example='550e8400-e29b-41d4-a716-446655440000'),
    'phone_number': fields.String(description='Phone number', example='13800138000'),
    'full_name': fields.String(description='User full name', example='张三'),
    'user_role_id': fields.Integer(description='Role ID'),
    'is_verified': fields.Boolean(description='Verification status'),
    'created_at': fields.DateTime(description='Creation date'),
    'role': fields.Nested(ns.model('RoleRef', {
        'id': fields.Integer(description='Role ID'),
        'name': fields.String(description='Role name')
    }), description='User role')
})

@ns.route('/register')
class Register(Resource):
    @ns.expect(register_model)
    @ns.marshal_with(user_model, code=201)
    def post(self):
        """Register a new user"""
        data = request.get_json()
        schema = UserRegisterSchema()
        validated_data = schema.load(data)
        return register_user(validated_data)

@ns.route('/login')
class Login(Resource):
    @ns.expect(login_model)
    def post(self):
        """User login"""
        data = request.get_json()
        schema = UserLoginSchema()
        validated_data = schema.load(data)
        return login_user(validated_data)

@ns.route('/logout')
class Logout(Resource):
    def post(self):
        """User logout"""
        return logout_user()

@ns.route('/me')
class CurrentUser(Resource):
    @ns.marshal_with(user_model)
    def get(self):
        """Get current user info"""
        return get_current_user()
