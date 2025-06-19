from flask_restx import Namespace, Resource, fields
from flask import request
from flask_jwt_extended import jwt_required
from app.routes.user import (
    get_user as routes_get_user,
    update_user as routes_update_user
)
from app.schemas.user_schema import (
    UserProfileSchema,
    UserUpdateSchema
)

# Create namespace
ns = Namespace('users', description='User operations')

# Define models for Swagger docs
user_model = ns.model('User', {
    'id': fields.String(description='User ID (UUID)'),
    'phone_number': fields.String(description='Phone number (login account)'),
    'full_name': fields.String(description='User full name'),
    'user_role_id': fields.Integer(description='User role ID (BIGINT)'),
    'is_verified': fields.Boolean(description='Verification status'),
    'created_at': fields.DateTime(description='Creation date'),
    'updated_at': fields.DateTime(description='Last update date')
})

update_model = ns.model('UserUpdate', {
    'full_name': fields.String(description='User full name'),
    'phone_number': fields.String(description='Phone number (login account)')
})

@ns.route('/<int:user_id>')
@ns.param('user_id', 'The user identifier')
class User(Resource):
    @jwt_required()
    @ns.marshal_with(user_model)
    def get(self, user_id):
        """Get a specific user"""
        return routes_get_user(user_id)

    @jwt_required()
    @ns.expect(update_model)
    @ns.marshal_with(user_model)
    def put(self, user_id):
        """Update user information"""
        data = request.get_json()
        schema = UserUpdateSchema()
        validated_data = schema.load(data)
        return routes_update_user(user_id, validated_data)

@ns.route('/me')
class CurrentUser(Resource):
    @jwt_required()
    @ns.marshal_with(user_model)
    def get(self):
        """Get current user info (alias for /auth/me)"""
        from app.controllers.auth_controller import get_current_user
        return get_current_user()
