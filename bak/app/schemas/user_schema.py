"""老年陪伴服务系统 - 用户数据序列化"""
from marshmallow import Schema, fields, validate, validates_schema
from ..models.user import User
from ..models.role import UserRole

class UserSchema(Schema):
    """用户基础信息序列化"""
    class Meta:
        ordered = True
        
    id = fields.String(dump_only=True, metadata="用户唯一标识")
    phone_number = fields.String(
        required=True,
        validate=validate.Length(min=11, max=15),
        metadata="手机号"
    )
    full_name = fields.String(
        required=True,
        validate=validate.Length(min=2, max=100),
        metadata="用户全名"
    )
    user_role_id = fields.Integer(
        required=True,
        metadata="关联角色ID"
    )
    created_at = fields.DateTime(dump_only=True, metadata="创建时间")
    updated_at = fields.DateTime(dump_only=True, metadata="更新时间")
    is_verified = fields.Boolean(dump_only=True, metadata="实名认证状态")

    @validates_schema
    def validate_role_id(self, data, **kwargs):
        """验证角色ID是否存在"""
        if not UserRole.query.get(data.get('user_role_id')):
            raise validate.ValidationError("无效的用户角色ID", field_name="user_role_id")

class UserRegisterSchema(Schema):
    """用户注册数据序列化"""
    phone_number = fields.String(
        required=True,
        validate=validate.Length(min=11, max=15),
        metadata="手机号"
    )
    password = fields.String(
        required=True,
        validate=validate.Length(min=6, max=20),
        metadata="密码"
    )
    full_name = fields.String(
        required=True,
        validate=validate.Length(min=2, max=100),
        metadata="用户全名"
    )
    role_name = fields.String(
        required=True,
        validate=validate.OneOf(['elderly', 'family', 'companion']),
        metadata="角色名称"
    )

class UserLoginSchema(Schema):
    """用户登录数据序列化"""
    phone_number = fields.String(
        required=True,
        validate=validate.Length(min=11, max=15),
        metadata="手机号"
    )
    password = fields.String(
        required=True,
        validate=validate.Length(min=6, max=20),
        metadata="密码"
    )

class UserProfileSchema(Schema):
    """用户详情信息序列化"""
    id = fields.String(dump_only=True, metadata="用户唯一标识")
    phone_number = fields.String(dump_only=True, metadata="手机号")
    full_name = fields.String(metadata="用户全名")
    role = fields.Nested(
        lambda: UserRoleSchema(only=('id', 'role_name')),
        dump_only=True,
        metadata="用户角色"
    )
    created_at = fields.DateTime(dump_only=True, metadata="创建时间")

class UserRoleSchema(Schema):
    """用户角色序列化"""
    id = fields.Integer(dump_only=True, metadata="角色ID")
    role_name = fields.String(dump_only=True, metadata="角色名称")
    
class UserUpdateSchema(Schema):
    """用户更新数据序列化"""
    full_name = fields.String(
        validate=validate.Length(min=2, max=100),
        metadata="用户全名"
    )
    user_role_id = fields.Integer(
        metadata="关联角色ID"
    )

# 实例化常用schema
user_schema = UserSchema()
user_register_schema = UserRegisterSchema()
user_login_schema = UserLoginSchema()
user_profile_schema = UserProfileSchema()
user_role_schema = UserRoleSchema()
