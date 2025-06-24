"""使用 Pydantic V2 定义用户模式"""
from pydantic import BaseModel, Field, field_validator, ConfigDict
from typing import Optional
from uuid import UUID
from ..utils import validate_phone_number, validate_email, validate_gender, validate_password
from ..utils.validation import ALLOWED_GENDERS

class UserBase(BaseModel):
    """用户基础模式"""
    id: Optional[int] = Field(
        None,
        description="用户ID(自动生成)",
        examples=[1],
        exclude=True
    )
    uuid: Optional[bytes] = Field(
        None,
        description="用户UUID(自动生成)",
        examples=["123e4567-e89b-12d3-a456-426614174000"],
        exclude=True
    )
    user_role_id: Optional[int] = Field(
        None,
        description="角色ID(user_role.id)",
        gt=0,
        examples=[1]
    )
    gender: Optional[str] = Field(
        None,
        description="性别",
        examples=ALLOWED_GENDERS
    )
    phone_number: Optional[str] = Field(
        None,
        min_length=10,
        max_length=15,
        description="手机号(唯一)",
        examples=["13800138000"]
    )
    email: Optional[str] = Field(
        None,
        max_length=100,
        description="邮箱(唯一)",
        examples=["user@example.com"]
    )
    full_name: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="用户全名",
        examples=["张三"]
    )
    is_verified: bool = Field(
        default=False,
        description="是否已验证"
    )

    @field_validator('gender')
    def validate_gender(cls, v):
        """验证性别"""
        if v is not None and not validate_gender(v):
            raise ValueError('无效的性别')
        return v

    @field_validator('phone_number')
    def validate_phone_format(cls, v):
        """验证手机号格式"""
        if v is not None and not validate_phone_number(v):
            raise ValueError('无效的手机号格式')
        return v

    @field_validator('email')
    def validate_email_format(cls, v):
        """验证邮箱格式"""
        if v is not None and not validate_email(v):
            raise ValueError('无效的邮箱格式')
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "user_role_id": 1,
                "gender": "male",
                "phone_number": "13800138000",
                "email": "user@example.com",
                "full_name": "张三",
                "is_verified": False
            }
        },
        exclude=['password_hash']
    )
    

class UserCreateRequest(BaseModel):
    """创建用户请求模式"""
    user_role_id: Optional[int] = Field(
        None,
        description="角色ID(user_role.id)",
        gt=0,
        examples=[1]
    )
    gender: Optional[str] = Field(
        None,
        description="性别",
        examples=ALLOWED_GENDERS
    )
    phone_number: Optional[str] = Field(
        None,
        min_length=10,
        max_length=15,
        description="手机号(唯一)",
        examples=["13800138000"]
    )
    email: Optional[str] = Field(
        None,
        max_length=100,
        description="邮箱(唯一)",
        examples=["user@example.com"]
    )
    full_name: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="用户全名",
        examples=["张三"]
    )
    is_verified: bool = Field(
        default=False,
        description="是否已验证"
    )
    password: str = Field(..., min_length=8, max_length=64, description="用户密码(8-64个字符)", examples=["MySecurePassword123!"])

    @field_validator('gender')
    def validate_gender(cls, v):
        """验证性别"""
        if v is not None and not validate_gender(v):
            raise ValueError('无效的性别')
        return v

    @field_validator('phone_number')
    def validate_phone_format(cls, v):
        """验证手机号格式"""
        if v is not None and not validate_phone_number(v):
            raise ValueError('无效的手机号格式')
        return v

    @field_validator('email')
    def validate_email_format(cls, v):
        """验证邮箱格式"""
        if v is not None and not validate_email(v):
            raise ValueError('无效的邮箱格式')
        return v

    @field_validator('password')
    def validate_password_format(cls, v):
        """验证密码格式"""
        if not validate_password(v):
            raise ValueError('无效的密码格式')
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "user_role_id": 1,
                "gender": "male",
                "phone_number": "13800138000",
                "email": "user@example.com",
                "full_name": "张三",
                "is_verified": False,
                "password": "MySecurePassword123!"
            }
        }
    )

class UserUpdateRequest(BaseModel):
    """更新用户请求模式"""
    user_role_id: Optional[int] = Field(None, description="角色ID(user_role.id)", gt=0, examples=[1])
    gender: Optional[str] = Field(None, description="性别", examples=["male", "female", "secret"])
    phone_number: Optional[str] = Field(None, min_length=10, max_length=15, description="新手机号", examples=["13800138001"])
    email: Optional[str] = Field(None, max_length=100, description="新邮箱", examples=["new@example.com"])
    full_name: Optional[str] = Field(None, min_length=2, max_length=100, description="新全名", examples=["李四"])
    is_verified: Optional[bool] = Field(None, description="更新验证状态")

    @field_validator('gender')
    def validate_gender(cls, v):
        """验证性别"""
        if v is not None and not validate_gender(v):
            raise ValueError('无效的性别')
        return v

    @field_validator('phone_number')
    def validate_phone_format(cls, v):
        """验证手机号格式"""
        if v is not None and not validate_phone_number(v):
            raise ValueError('无效的手机号格式')
        return v

    @field_validator('email')
    def validate_email_format(cls, v):
        """验证邮箱格式"""
        if v is not None and not validate_email(v):
            raise ValueError('无效的邮箱格式')
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "gender": "male",
                "phone_number": "13800138001",
                "email": "new@example.com",
                "full_name": "李四",
                "is_verified": True
            }
        }
    )

class UserPasswordResetRequest(BaseModel):
    """密码重置请求验证模型"""
    current_password: str = Field(..., description="当前密码")
    new_password: str = Field(..., min_length=8, max_length=64, description="新密码")
        
    @field_validator('new_password')
    def validate_password_format(cls, v: str) -> str:
        """验证新密码复杂度"""
        if not validate_password(v):
            raise ValueError(
                '密码必须包含大小写字母和数字，且长度至少8位'
            )
        return v

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "current_password": "OldPassword123",
                "new_password": "NewSecurePassword123"
            }
        }
    )

class UserResponse(UserBase):
    """用户响应模式"""
    id: int = Field(..., gt=0, description="用户ID", examples=[1])
    uuid: bytes | str = Field(..., description="用户UUID", examples=["123e4567-e89b-12d3-a456-426614174000"])
    
    @field_validator('uuid', mode='before')
    def convert_uuid_to_str(cls, v):
        """确保UUID最终为字符串类型"""
        if isinstance(v, bytes):
            return str(UUID(bytes=v))
        return v
    
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "user_role_id": 1,
                "gender": "male",
                "phone_number": "13800138000",
                "email": "user@example.com",
                "full_name": "张三",
                "is_verified": True
            }
        }
    )

__all__ = [
    "UserBase",
    "UserCreateRequest",
    "UserUpdateRequest",
    "UserPasswordResetRequest",
    "UserResponse",
]
