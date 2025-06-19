from flask_restx import Namespace, Resource, fields
from flask import request
from flask_jwt_extended import jwt_required
from app.controllers.order_controller import (
    create_order,
    get_orders,
    get_order_details,
    update_order_status,
    assign_order
)
from app.schemas.order_schema import (
    OrderCreateSchema,
    OrderStatusUpdateSchema,
    OrderListSchema
)

# Create namespace
ns = Namespace('orders', description='Order operations')

# Define models for Swagger docs
order_model = ns.model('Order', {
    'id': fields.String(description='Order ID (UUID)'),
    'customer_id': fields.String(description='Customer ID (String(36))'),
    'companion_id': fields.String(description='Companion ID (String(36))'),
    'service_type_id': fields.Integer(description='Service type ID (BIGINT)'),
    'order_status_id': fields.Integer(description='Status ID (BIGINT)'),
    'scheduled_time': fields.DateTime(description='Scheduled service time'),
    'duration_minutes': fields.Integer(description='Service duration in minutes'),
    'address': fields.String(description='Service address'),
    'created_at': fields.DateTime(description='Creation time')
})

order_create_model = ns.model('OrderCreate', {
    'service_type_id': fields.Integer(required=True, description='Service type ID (BIGINT)'),
    'scheduled_time': fields.DateTime(required=True, description='Scheduled service time'),
    'duration_minutes': fields.Integer(required=True, description='Service duration in minutes'),
    'address': fields.String(required=True, description='Service address')
})

status_update_model = ns.model('StatusUpdate', {
    'order_status_id': fields.Integer(required=True, description='New status ID (BIGINT)')
})

assign_model = ns.model('AssignOrder', {
    'companion_id': fields.String(required=True, description='Companion ID (String(36))')
})

@ns.route('/')
class OrderList(Resource):
    @jwt_required()
    @ns.marshal_list_with(order_model)
    def get(self):
        """Get list of orders"""
        return get_orders()

    @jwt_required()
    @ns.expect(order_create_model)
    @ns.marshal_with(order_model, code=201)
    def post(self):
        """Create a new order"""
        data = request.get_json()
        schema = OrderCreateSchema()
        validated_data = schema.load(data)
        return create_order(validated_data)

@ns.route('/<int:order_id>')
@ns.param('order_id', 'The order identifier')
class OrderDetail(Resource):
    @jwt_required()
    @ns.marshal_with(order_model)
    def get(self, order_id):
        """Get order details"""
        return get_order_details(order_id)

    @jwt_required()
    @ns.expect(status_update_model)
    @ns.marshal_with(order_model)
    def put(self, order_id):
        """Update order status"""
        data = request.get_json()
        schema = OrderStatusUpdateSchema()
        validated_data = schema.load(data)
        return update_order_status(order_id, validated_data)

@ns.route('/<int:order_id>/assign')
class OrderAssign(Resource):
    @jwt_required()
    @ns.expect(assign_model)
    @ns.marshal_with(order_model)
    def post(self, order_id):
        """Assign order to companion"""
        data = request.get_json()
        return assign_order(order_id, data['companion_id'])
