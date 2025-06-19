"""老年陪伴服务系统 - 健康数据序列化"""
from marshmallow import Schema, fields, validate, validates_schema
from datetime import datetime
from ..models.health import HealthMetric
from ..models.device import Device
from ..models.user import User
from ..schemas.user_schema import UserProfileSchema

class HealthMetricSchema(Schema):
    """健康数据基础序列化"""
    class Meta:
        ordered = True
        
    id = fields.Integer(dump_only=True, metadata="健康记录ID")
    user_id = fields.String(dump_only=True, metadata="用户ID")
    device_id = fields.String(dump_only=True, metadata="设备ID")
    heart_rate = fields.Integer(
        validate=validate.Range(min=30, max=200),
        metadata="心率(bpm)"
    )
    blood_pressure = fields.String(
        validate=validate.Regexp(r'^\d{2,3}/\d{2,3}$'),
        metadata="血压(格式:120/80)"
    )
    fall_detected = fields.Boolean(dump_only=True, metadata="跌倒检测标记")
    recorded_at = fields.DateTime(dump_only=True, metadata="记录时间")

class HealthMetricSubmitSchema(Schema):
    """健康数据提交序列化"""
    device_id = fields.String(required=True, metadata="设备ID")
    heart_rate = fields.Integer(
        validate=validate.Range(min=30, max=200),
        metadata="心率(bpm)"
    )
    blood_pressure = fields.String(
        validate=validate.Regexp(r'^\d{2,3}/\d{2,3}$'),
        metadata="血压(格式:120/80)"
    )
    fall_detected = fields.Boolean(metadata="跌倒检测标记")

    @validates_schema
    def validate_device_id(self, data, **kwargs):
        """验证设备ID是否存在"""
        if not Device.query.get(data.get('device_id')):
            raise validate.ValidationError("无效的设备ID", field_name="device_id")

class HealthMetricDetailSchema(Schema):
    """健康数据详情序列化"""
    id = fields.Integer(dump_only=True, metadata="健康记录ID")
    user = fields.Nested(
        UserProfileSchema(only=('id', 'full_name')),
        dump_only=True,
        metadata="用户信息"
    )
    device = fields.Nested(
        lambda: DeviceSchema(only=('id', 'device_type')),
        dump_only=True,
        metadata="设备信息"
    )
    heart_rate = fields.Integer(dump_only=True, metadata="心率(bpm)")
    blood_pressure = fields.String(dump_only=True, metadata="血压")
    fall_detected = fields.Boolean(dump_only=True, metadata="跌倒检测标记")
    recorded_at = fields.DateTime(dump_only=True, metadata="记录时间")

class HealthMetricHistorySchema(Schema):
    """健康数据历史序列化"""
    id = fields.Integer(dump_only=True, metadata="健康记录ID")
    heart_rate = fields.Integer(dump_only=True, metadata="心率(bpm)")
    blood_pressure = fields.String(dump_only=True, metadata="血压")
    fall_detected = fields.Boolean(dump_only=True, metadata="跌倒检测标记")
    recorded_at = fields.DateTime(dump_only=True, metadata="记录时间")

class HealthStatisticsSchema(Schema):
    """健康统计数据序列化"""
    time_range = fields.Dict(
        dump_only=True,
        metadata="时间范围"
    )
    record_count = fields.Integer(dump_only=True, metadata="记录数量")
    average_heart_rate = fields.Float(dump_only=True, metadata="平均心率")
    fall_detected_count = fields.Integer(dump_only=True, metadata="跌倒检测次数")
    latest_record = fields.Nested(
        lambda: HealthMetricDetailSchema(),
        dump_only=True,
        metadata="最新记录"
    )

class DeviceSchema(Schema):
    """设备信息序列化"""
    id = fields.String(dump_only=True, metadata="设备ID")
    device_type = fields.String(dump_only=True, metadata="设备类型")

# 实例化常用schema
health_metric_schema = HealthMetricSchema()
health_metric_submit_schema = HealthMetricSubmitSchema()
health_metric_detail_schema = HealthMetricDetailSchema()
health_metric_history_schema = HealthMetricHistorySchema()
health_statistics_schema = HealthStatisticsSchema()
device_schema = DeviceSchema()
