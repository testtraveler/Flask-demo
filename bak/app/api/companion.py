from flask_restx import Namespace, Resource, fields
from flask import request
from flask_jwt_extended import jwt_required
from app.controllers.companion_controller import (
    get_companions,
    get_companion_details,
    update_companion_info,
    add_companion_skill,
    update_companion_skill,
    remove_companion_skill,
    update_companion_rating
)
from app.schemas.companion_schema import (
    CompanionSchema,
    CompanionDetailSchema,
    CompanionSkillSchema,
    CompanionSkillUpdateSchema
)

# Create namespace
ns = Namespace('companions', description='Companion operations')

# Define models for Swagger docs
companion_model = ns.model('Companion', {
    'user_id': fields.String(description='User ID (String(36))', example='550e8400-e29b-41d4-a716-446655440000'),
    'certification_id': fields.String(description='Certification ID', example='CERT12345678'),
    'service_count': fields.Integer(description='Total service count'),
    'avg_rating': fields.Float(min=0.0, max=5.0, description='Average rating (0-5)', example=4.5),
    'user': fields.Nested(ns.model('UserRef', {
        'id': fields.String(description='User ID'),
        'full_name': fields.String(description='User name')
    }), description='Related user'),
    'skills': fields.List(fields.Nested(ns.model('Skill', {
        'id': fields.Integer(),
        'name': fields.String(),
        'level': fields.Integer()
    })))
})

companion_update_model = ns.model('CompanionUpdate', {
    'certification_id': fields.String(description='Certification ID')
})

skill_model = ns.model('Skill', {
    'name': fields.String(required=True, description='Skill name'),
    'level': fields.Integer(required=True, description='Skill level')
})

skill_update_model = ns.model('SkillUpdate', {
    'level': fields.Integer(required=True, description='Skill level')
})

rating_model = ns.model('Rating', {
    'rating': fields.Fixed(decimals=2, required=True, description='Rating value (1-5)', min=1.0, max=5.0),
    'update_service_count': fields.Boolean(default=True, description='Whether to update service count')
})

@ns.route('/')
class CompanionList(Resource):
    @jwt_required()
    @ns.marshal_list_with(companion_model)
    def get(self):
        """Get list of companions"""
        return get_companions()

@ns.route('/<string:companion_id>')
@ns.param('companion_id', 'The companion identifier (UUID)')
class CompanionDetail(Resource):
    @jwt_required()
    @ns.marshal_with(companion_model)
    def get(self, companion_id):
        """Get companion details"""
        return get_companion_details(companion_id)

    @jwt_required()
    @ns.expect(companion_update_model)
    @ns.marshal_with(companion_model)
    def put(self, companion_id):
        """Update companion information"""
        data = request.get_json()
        schema = CompanionSchema()
        validated_data = schema.load(data)
        return update_companion_info(companion_id, validated_data)

@ns.route('/<string:companion_id>/skills')
class CompanionSkills(Resource):
    @jwt_required()
    @ns.expect(skill_model)
    @ns.marshal_with(companion_model)
    def post(self, companion_id):
        """Add a skill to companion"""
        data = request.get_json()
        schema = CompanionSkillSchema()
        validated_data = schema.load(data)
        return add_companion_skill(companion_id, validated_data)

@ns.route('/<string:companion_id>/skills/<int:skill_id>')
@ns.param('companion_id', 'The companion identifier (UUID)')
@ns.param('skill_id', 'The skill identifier')
class CompanionSkill(Resource):
    @jwt_required()
    @ns.expect(skill_update_model)
    @ns.marshal_with(companion_model)
    def put(self, companion_id, skill_id):
        """Update companion skill"""
        data = request.get_json()
        schema = CompanionSkillUpdateSchema()
        validated_data = schema.load(data)
        return update_companion_skill(companion_id, skill_id, validated_data)

    @jwt_required()
    @ns.marshal_with(companion_model)
    def delete(self, companion_id, skill_id):
        """Remove skill from companion"""
        return remove_companion_skill(companion_id, skill_id)

@ns.route('/<string:companion_id>/rating')
class CompanionRating(Resource):
    @jwt_required()
    @ns.expect(rating_model)
    @ns.marshal_with(companion_model)
    def post(self, companion_id):
        """Rate a companion"""
        data = request.get_json()
        return update_companion_rating(companion_id, data['rating'], data.get('update_service_count', True))
