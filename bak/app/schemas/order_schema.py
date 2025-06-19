"""老年陪伴服务系统 - 订单数据序列化"""
from marshmallow import Schema, fields, validate, validates_schema
from datetime import datetime
from ..models.order import ServiceOrder
from ..models.order_status import OrderStatus
from ..models.service_type import ServiceType
from ..models.user import User
from ..schemas.user_schema import UserProfileSchema

class OrderSchema(Schema):
    """订单基础信息序列化"""
    class Meta:
        ordered = True
        
    id = fields.String(dump_only=True, metadata="订单唯一标识")
    customer_id = fields.String(required=True, metadata="客户用户ID")
    companion_id = fields.String(metadata="陪伴者用户ID")
    service_type_id = fields.Integer(required=True, metadata="服务类型ID")
    scheduled_time = fields.DateTime(required=True, metadata="预约服务时间")
    duration_minutes = fields.Integer(
        required=True,
        validate=validate.Range(min=30, max=480),
        metadata="服务时长(分钟)"
    )
    address = fields.String(
        required=True,
        validate=validate.Length(min=5, max=255),
        metadata="服务地址"
    )
    order_status_id = fields.Integer(dump_only=True, metadata="订单状态ID")
    created_at = fields.DateTime(dump_only=True, metadata="下单时间")

    @validates_schema
    def validate_ids(self, data, **kwargs):
        """验证关联ID是否存在"""
        if not User.query.get(data.get('customer_id')):
            raise validate.ValidationError("无效的客户ID", field_name="customer_id")
            
        if data.get('companion_id') and not User.query.get(data.get('companion_id')):
            raise validate.ValidationError("无效的陪伴者ID", field_name="companion_id")
            
        if not ServiceType.query.get(data.get('service_type_id')):
            raise validate.ValidationError("无效的服务类型ID", field_name="service_type_id")

class OrderCreateSchema(Schema):
    """订单创建数据序列化"""
    service_type_id = fields.Integer(required=True, metadata="服务类型ID")
    scheduled_time = fields.DateTime(required=True, metadata="预约服务时间")
    duration_minutes = fields.Integer(
        required=True,
        validate=validate.Range(min=30, max=480),
        metadata="服务时长(分钟)"
    )
    address = fields.String(
        required=True,
        validate=validate.Length(min=5, max=255),
        metadata="服务地址"
    )

class OrderStatusUpdateSchema(Schema):
    """订单状态更新序列化"""
    status_id = fields.Integer(required=True, metadata="状态ID")

    @validates_schema
    def validate_status_id(self, data, **kwargs):
        """验证状态ID是否存在"""
        if not OrderStatus.query.get(data.get('status_id')):
            raise validate.ValidationError("无效的订单状态ID", field_name="status_id")

class OrderDetailSchema(Schema):
    """订单详情序列化"""
    id = fields.String(dump_only=True, metadata="订单唯一标识")
    customer = fields.Nested(
        UserProfileSchema(only=('id', 'full_name', 'phone_number')),
        dump_only=True,
        metadata="客户信息"
    )
    companion = fields.Nested(
        UserProfileSchema(only=('id', 'full_name')),
        dump_only=True,
        metadata="陪伴者信息"
    )
    service_type = fields.Nested(
        lambda: ServiceTypeSchema(only=('id', 'name', 'description')),
        dump_only=True,
        metadata="服务类型"
    )
    scheduled_time = fields.DateTime(dump_only=True, metadata="预约服务时间")
    duration_minutes = fields.Integer(dump_only=True, metadata="服务时长(分钟)")
    address = fields.String(dump_only=True, metadata="服务地址")
    status = fields.Nested(
        lambda: OrderStatusSchema(only=('id', 'status')),
        dump_only=True,
        metadata="订单状态"
    )
    created_at = fields.DateTime(dump_only=True, metadata="下单时间")
    updated_at = fields.DateTime(dump_only=True, metadata="更新时间")

class OrderListSchema(Schema):
    """订单列表序列化"""
    id = fields.String(dump_only=True, metadata="订单唯一标识")
    customer = fields.Nested(
        UserProfileSchema(only=('id', 'full_name')),
        dump_only=True,
        metadata="客户信息"
    )
    companion = fields.Nested(
        UserProfileSchema(only=('id', 'full_name')),
        dump_only=True,
        metadata="陪伴者信息"
    )
    service_type = fields.String(attribute="service_type.name", dump_only=True, metadata="服务类型")
    scheduled_time = fields.DateTime(dump_only=True, metadata="预约服务时间")
    duration_minutes = fields.Integer(dump_only=True, metadata="服务时长(分钟)")
    status = fields.String(attribute="status.status", dump_only=True, metadata="订单状态")
    created_at = fields.DateTime(dump_only=True, metadata="下单时间")

class ServiceTypeSchema(Schema):
    """服务类型序列化"""
    id = fields.Integer(dump_only=True, metadata="服务类型ID")
    name = fields.String(dump_only=True, metadata="服务名称")
    description = fields.String(dump_only=True, metadata="服务描述")

class OrderStatusSchema(Schema):
    """订单状态序列化"""
    id = fields.Integer(dump_only=True, metadata="状态ID")
    status = fields.String(dump_only=True, metadata="状态值")

# 实例化常用schema
order_schema = OrderSchema()
order_create_schema = OrderCreateSchema()
order_status_update_schema = OrderStatusUpdateSchema()
order_detail_schema = OrderDetailSchema()
order_list_schema = OrderListSchema()
service_type_schema = ServiceTypeSchema()
order_status_schema = OrderStatusSchema()
