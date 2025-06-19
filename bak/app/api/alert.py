from flask_restx import Namespace, Resource, fields
from flask import request
from flask_jwt_extended import jwt_required
from app.controllers.alert_controller import (
    get_alerts,
    get_alert_details,
    resolve_alert,
    get_unresolved_alert_count,
    get_alert_statistics
)

# Create namespace
ns = Namespace('alerts', description='Alert operations')

# Define models for Swagger docs
alert_model = ns.model('Alert', {
    'id': fields.Integer(description='Alert ID'),
    'user_id': fields.String(description='User ID', example='uuid-string-here'),
    'order_id': fields.String(description='Order ID', example='uuid-string-here'),
    'alert_type': fields.String(description='Alert type (health/geo/service)', enum=['health', 'geo', 'service']),
    'message': fields.String(description='Alert message'),
    'severity': fields.Integer(description='Severity level (1-3)', min=1, max=3),
    'triggered_at': fields.DateTime(description='Trigger time'),
    'resolved_at': fields.DateTime(description='Resolution time'),
    'user': fields.Nested(ns.model('UserRef', {
        'id': fields.String(description='User ID'),
        'name': fields.String(description='User name')
    }), description='Related user'),
    'order': fields.Nested(ns.model('OrderRef', {
        'id': fields.String(description='Order ID'),
        'service_type': fields.String(description='Service type')
    }), description='Related order')
})

alert_resolve_model = ns.model('AlertResolve', {
    'notes': fields.String(description='Resolution notes')
})

statistics_model = ns.model('AlertStatistics', {
    'total': fields.Integer(description='Total alerts'),
    'resolved': fields.Integer(description='Resolved alerts'),
    'unresolved': fields.Integer(description='Unresolved alerts'),
    'by_type': fields.Raw(description='Alerts by type')
})

@ns.route('/')
class AlertList(Resource):
    @jwt_required()
    @ns.marshal_list_with(alert_model)
    def get(self):
        """Get list of alerts"""
        return get_alerts()

@ns.route('/<int:alert_id>')
@ns.param('alert_id', 'The alert identifier')
class AlertDetail(Resource):
    @jwt_required()
    @ns.marshal_with(alert_model)
    def get(self, alert_id):
        """Get alert details"""
        return get_alert_details(alert_id)

    @jwt_required()
    @ns.expect(alert_resolve_model)
    @ns.marshal_with(alert_model)
    def put(self, alert_id):
        """Resolve an alert"""
        data = request.get_json()
        return resolve_alert(alert_id, data.get('notes'))

@ns.route('/unresolved-count')
class UnresolvedAlertCount(Resource):
    @jwt_required()
    def get(self):
        """Get count of unresolved alerts"""
        return get_unresolved_alert_count()

@ns.route('/statistics')
class AlertStats(Resource):
    @jwt_required()
    @ns.marshal_with(statistics_model)
    def get(self):
        """Get alert statistics"""
        return get_alert_statistics()
