"""老年陪伴服务系统 - 陪伴者数据序列化"""
from marshmallow import Schema, fields, validate, validates_schema
from ..models.companion import Companion
from ..models.companion_skill import CompanionSkill
from ..models.service_type import ServiceType
from ..models.feedback import Feedback
from ..schemas.user_schema import UserProfileSchema
from ..schemas.order_schema import OrderListSchema

class CompanionSchema(Schema):
    """陪伴者基础信息序列化"""
    class Meta:
        ordered = True
        
    user_id = fields.String(dump_only=True, metadata="用户ID")
    certification_id = fields.String(
        validate=validate.Length(max=50),
        metadata="资质证书编号"
    )
    service_count = fields.Integer(dump_only=True, metadata="累计服务次数")
    avg_rating = fields.Float(
        dump_only=True,
        validate=validate.Range(min=0, max=5),
        metadata="平均评分(0-5分)"
    )

class CompanionDetailSchema(Schema):
    """陪伴者详情序列化"""
    user = fields.Nested(
        UserProfileSchema(only=('id', 'full_name', 'phone_number')),
        dump_only=True,
        metadata="用户基本信息"
    )
    certification_id = fields.String(dump_only=True, metadata="资质证书编号")
    service_count = fields.Integer(dump_only=True, metadata="累计服务次数")
    avg_rating = fields.Float(dump_only=True, metadata="平均评分")
    skills = fields.Nested(
        lambda: CompanionSkillSchema(many=True),
        dump_only=True,
        metadata="技能列表"
    )
    feedbacks = fields.Nested(
        lambda: FeedbackSchema(many=True),
        dump_only=True,
        metadata="服务评价"
    )

class CompanionListSchema(Schema):
    """陪伴者列表序列化"""
    user_id = fields.String(dump_only=True, metadata="用户ID")
    user = fields.Nested(
        UserProfileSchema(only=('full_name',)),
        dump_only=True,
        metadata="用户姓名"
    )
    certification_id = fields.String(dump_only=True, metadata="资质证书编号")
    service_count = fields.Integer(dump_only=True, metadata="累计服务次数")
    avg_rating = fields.Float(dump_only=True, metadata="平均评分")
    skills = fields.List(
        fields.Nested(lambda: CompanionSkillSchema(only=('service_type', 'proficiency_level'))),
        dump_only=True,
        metadata="技能列表"
    )

class CompanionSkillSchema(Schema):
    """陪伴者技能序列化"""
    companion_id = fields.String(dump_only=True, metadata="陪伴者ID")
    service_type_id = fields.Integer(required=True, metadata="服务类型ID")
    service_type = fields.Nested(
        lambda: ServiceTypeSchema(only=('id', 'name')),
        dump_only=True,
        metadata="服务类型"
    )
    proficiency_level = fields.Integer(
        required=True,
        validate=validate.Range(min=1, max=5),
        metadata="技能熟练度(1-5级)"
    )

    @validates_schema
    def validate_service_type(self, data, **kwargs):
        """验证服务类型是否存在"""
        if not ServiceType.query.get(data.get('service_type_id')):
            raise validate.ValidationError("无效的服务类型ID", field_name="service_type_id")

class CompanionSkillUpdateSchema(Schema):
    """陪伴者技能更新序列化"""
    proficiency_level = fields.Integer(
        required=True,
        validate=validate.Range(min=1, max=5),
        metadata="技能熟练度(1-5级)"
    )

class FeedbackSchema(Schema):
    """服务反馈序列化"""
    id = fields.Integer(dump_only=True, metadata="反馈ID")
    order_id = fields.String(dump_only=True, metadata="订单ID")
    order = fields.Nested(
        OrderListSchema(only=('id', 'service_type', 'scheduled_time')),
        dump_only=True,
        metadata="订单信息"
    )
    rating = fields.Integer(
        dump_only=True,
        validate=validate.Range(min=1, max=5),
        metadata="满意度评分(1-5分)"
    )
    comment = fields.String(dump_only=True, metadata="文字评价")
    created_at = fields.DateTime(dump_only=True, metadata="评价时间")

class ServiceTypeSchema(Schema):
    """服务类型序列化"""
    id = fields.Integer(dump_only=True, metadata="服务类型ID")
    name = fields.String(dump_only=True, metadata="服务名称")
    description = fields.String(dump_only=True, metadata="服务描述")

# 实例化常用schema
companion_schema = CompanionSchema()
companion_detail_schema = CompanionDetailSchema()
companion_list_schema = CompanionListSchema()
companion_skill_schema = CompanionSkillSchema()
companion_skill_update_schema = CompanionSkillUpdateSchema()
feedback_schema = FeedbackSchema()
service_type_schema = ServiceTypeSchema()
