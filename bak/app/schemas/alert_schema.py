"""告警相关Schema定义"""
from marshmallow import Schema, fields, validate

class AlertCreateSchema(Schema):
    """创建告警Schema"""
    user_id = fields.String(required=True, metadata='用户ID')
    order_id = fields.String(metadata='订单ID')
    alert_type = fields.String(
        required=True,
        validate=validate.OneOf(['health', 'geo', 'service']),
        metadata='告警类型(health/geo/service)'
    )
    message = fields.String(required=True, metadata='告警内容')
    severity = fields.Integer(
        validate=validate.Range(min=1, max=3),
        metadata='严重等级(1-3)'
    )

class AlertUpdateSchema(Schema):
    """更新告警Schema"""
    message = fields.String(metadata='告警内容')
    severity = fields.Integer(
        validate=validate.Range(min=1, max=3),
        metadata='严重等级(1-3)'
    )
    resolved = fields.Boolean(metadata='是否解决')

class AlertResponseSchema(Schema):
    """告警响应Schema"""
    id = fields.Integer(metadata='告警ID')
    user_id = fields.String(metadata='用户ID')
    order_id = fields.String(metadata='订单ID')
    alert_type = fields.String(metadata='告警类型')
    message = fields.String(metadata='告警内容')
    severity = fields.Integer(metadata='严重等级')
    triggered_at = fields.DateTime(metadata='触发时间')
    resolved_at = fields.DateTime(metadata='解决时间')
