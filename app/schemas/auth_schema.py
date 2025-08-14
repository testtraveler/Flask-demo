from pydantic import BaseModel, Field, EmailStr, field_validator
from typing import Optional
from ..utils import validate_phone_number, validate_email, validate_password, validate_gender
from ..utils.validation import ALLOWED_GENDERS

class LoginRequest(BaseModel):
    """登录请求体"""
    full_name: str = Field(..., min_length=2, max_length=100, description="用户名")
    password: str = Field(..., min_length=8, max_length=64, description="密码")
    user_uuid: Optional[str | bytes] = Field(None, description="用户UUID(可选)")

    @field_validator('password')
    def validate_password_format(cls, v):
        """验证密码格式"""
        if not validate_password(v):
            raise ValueError('无效的密码格式')
        return v

class RegisterRequest(BaseModel):
    """注册请求体"""
    full_name: str = Field(..., min_length=2, max_length=100, description="用户全名")
    password: str = Field(..., min_length=8, max_length=64, description="密码")
    email: EmailStr = Field(..., description="邮箱")
    phone_number: Optional[str] = Field(
        None,
        min_length=10,
        max_length=15,
        description="手机号(唯一)",
        examples=["13800138000"]
    )
    gender: Optional[str] = Field(
        None,
        description="性别",
        examples=ALLOWED_GENDERS
    )
    @field_validator('email')
    def validate_email_format(cls, v):
        """验证邮箱格式"""
        if not validate_email(v):
            raise ValueError('无效的邮箱格式')
        return v

    @field_validator('password')
    def validate_password_format(cls, v):
        """验证密码格式"""
        if not validate_password(v):
            raise ValueError('无效的密码格式')
        return v

    @field_validator('phone_number')
    def validate_phone_format(cls, v):
        """验证手机号格式"""
        if v is not None and not validate_phone_number(v):
            raise ValueError('无效的手机号格式')
        return v

    @field_validator('gender')
    def validate_gender(cls, v):
        """验证性别"""
        if v is not None and not validate_gender(v):
            raise ValueError('无效的性别')
        return v

class TokenResponse(BaseModel):
    """令牌响应体"""
    access_token: str = Field(..., description="访问令牌")
    token_type: str = Field(default="bearer", description="令牌类型")

__all__ = [
    "LoginRequest",
    "RegisterRequest",
    "TokenResponse",
]
