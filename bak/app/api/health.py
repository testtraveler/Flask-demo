from flask_restx import Namespace, Resource, fields
from flask import request
from flask_jwt_extended import jwt_required
from app.controllers.health_controller import (
    submit_health_data,
    get_health_history,
    get_health_record,
    get_health_statistics
)
from app.schemas.health_schema import (
    HealthMetricSubmitSchema,
    HealthMetricHistorySchema,
    HealthStatisticsSchema
)

# Create namespace
ns = Namespace('health', description='Health operations')

# Define models for Swagger docs
metric_model = ns.model('HealthMetric', {
    'id': fields.Integer(description='Metric ID (BIGINT)'),
    'user_id': fields.String(description='User ID (String(36))'),
    'device_id': fields.String(description='Device ID (String(36))'),
    'heart_rate': fields.Integer(description='Heart rate (bpm)'),
    'blood_pressure': fields.String(description='Blood pressure (format:120/80)'),
    'fall_detected': fields.Boolean(description='Fall detection flag'),
    'recorded_at': fields.DateTime(description='Recording time')
})

metric_submit_model = ns.model('HealthMetricSubmit', {
    'device_id': fields.String(required=True, description='Device ID (String(36))'),
    'heart_rate': fields.Integer(description='Heart rate (bpm)'),
    'blood_pressure': fields.String(description='Blood pressure (format:120/80)'),
    'fall_detected': fields.Boolean(description='Fall detection flag')
})

history_query_model = ns.model('HistoryQuery', {
    'type': fields.String(description='Metric type'),
    'start_date': fields.DateTime(description='Start date'),
    'end_date': fields.DateTime(description='End date')
})

statistics_model = ns.model('HealthStatistics', {
    'type': fields.String(description='Metric type'),
    'average': fields.Float(description='Average value'),
    'min': fields.Float(description='Minimum value'),
    'max': fields.Float(description='Maximum value'),
    'count': fields.Integer(description='Number of records')
})

@ns.route('/metrics')
class HealthMetrics(Resource):
    @jwt_required()
    @ns.expect(metric_submit_model)
    @ns.marshal_with(metric_model, code=201)
    def post(self):
        """Submit health metric data"""
        data = request.get_json()
        schema = HealthMetricSubmitSchema()
        validated_data = schema.load(data)
        return submit_health_data(validated_data)

    @jwt_required()
    @ns.expect(history_query_model)
    @ns.marshal_list_with(metric_model)
    def get(self):
        """Get health metric history"""
        args = request.args
        schema = HealthMetricHistorySchema()
        validated_data = schema.load(args)
        return get_health_history(validated_data)

@ns.route('/metrics/<int:metric_id>')
@ns.param('metric_id', 'The health metric identifier')
class HealthMetric(Resource):
    @jwt_required()
    @ns.marshal_with(metric_model)
    def get(self, metric_id):
        """Get specific health metric"""
        return get_health_record(metric_id)

@ns.route('/statistics')
class HealthStats(Resource):
    @jwt_required()
    @ns.expect(history_query_model)
    @ns.marshal_with(statistics_model)
    def get(self):
        """Get health statistics"""
        args = request.args
        schema = HealthStatisticsSchema()
        validated_data = schema.load(args)
        return get_health_statistics(validated_data)
