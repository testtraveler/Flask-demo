"""User Schema definitions using Pydantic V2"""
from datetime import datetime
from pydantic import BaseModel, Field, field_validator, ConfigDict
from uuid import UUID
from typing import Optional
from ..utils.validation import validate_phone_number, validate_email, validate_user_role, validate_password

class UserBase(BaseModel):
    """Base schema for User"""
    id: Optional[int] = Field(
        None,
        description="用户ID(自动生成)",
        examples=[1],
        exclude=True  # 不应出现在创建/更新输入中
    )
    uuid: Optional[UUID] = Field(
        None,
        description="用户UUID(自动生成)",
        exclude=True
    )
    user_role_id: Optional[int] = Field(
        None,
        description="关联的角色ID",
        gt=0,
        examples=[1]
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
    created_at: Optional[datetime] = Field(
        None,
        description="创建时间(自动生成)",
        exclude=True
    )
    updated_at: Optional[datetime] = Field(
        None,
        description="更新时间(自动生成)",
        exclude=True
    )
    role_name: Optional[str] = Field(
        None,
        description="从关联角色获取的角色名称"
    )

    # 字段验证器
    @field_validator('phone_number')
    def validate_phone_format(cls, v):
        if v is not None and not validate_phone_number(v):
            raise ValueError('Invalid phone number format')
        return v

    @field_validator('email')
    def validate_email_format(cls, v):
        if v is not None and not validate_email(v):
            raise ValueError('Invalid email format')
        return v

    @field_validator('role_name')
    def validate_role_name(cls, v):
        if v is not None and not validate_user_role(v):
            raise ValueError('Invalid user role')
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "user_role_id": 1,
                "phone_number": "13800138000",
                "email": "user@example.com",
                "full_name": "张三",
                "is_verified": False,
                "created_at": "2023-01-01T00:00:00",
                "updated_at": "2023-01-02T00:00:00",
                "role_name": "user"
            }
        }
    )

class UserCreate(BaseModel):
    """Request schema for creating a User"""
    user_role_id: int = Field(
        ...,
        gt=0,
        description="关联的角色ID",
        examples=[1]
    )
    password: str = Field(  # 改为接收明文密码
        ...,
        min_length=8,
        max_length=64,
        description="用户密码(8-64个字符)",
        examples=["MySecurePassword123!"]
    )
    full_name: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="用户全名",
        examples=["张三"]
    )
    phone_number: Optional[str] = Field(
        None,
        min_length=10,
        max_length=15,
        description="手机号(可选)",
        examples=["13800138000"]
    )
    email: Optional[str] = Field(
        None,
        max_length=100,
        description="邮箱(可选)",
        examples=["user@example.com"]
    )

    # 复用验证逻辑
    @field_validator('phone_number')
    def validate_phone_format(cls, v):
        if v is not None and not validate_phone_number(v):
            raise ValueError('Invalid phone number format')
        return v

    @field_validator('email')
    def validate_email_format(cls, v):
        if v is not None and not validate_email(v):
            raise ValueError('Invalid email format')
        return v
    
    @field_validator('password')
    def validate_password_format(cls, v):
        if not validate_password(v):
            raise ValueError('Invalid password format')
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "user_role_id": 1,
                "password_hash": "5e884898da...",
                "full_name": "张三",
                "phone_number": "13800138000",
                "email": "user@example.com"
            }
        }
    )

class UserRead(UserBase):
    """Response schema for reading a User"""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "id": 1,
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "user_role_id": 1,
                "phone_number": "13800138000",
                "email": "user@example.com",
                "full_name": "张三",
                "is_verified": True,
                "created_at": "2023-01-01T00:00:00",
                "updated_at": "2023-01-02T00:00:00",
                "role_name": "user"
            }
        }
    )

class UserUpdate(BaseModel):
    """Request schema for updating a User"""
    phone_number: Optional[str] = Field(
        None,
        min_length=10,
        max_length=15,
        description="新手机号",
        examples=["13800138001"]
    )
    email: Optional[str] = Field(
        None,
        max_length=100,
        description="新邮箱",
        examples=["new@example.com"]
    )
    full_name: Optional[str] = Field(
        None,
        min_length=2,
        max_length=100,
        description="新全名",
        examples=["李四"]
    )
    is_verified: Optional[bool] = Field(
        None,
        description="更新验证状态"
    )

    @field_validator('phone_number')
    def validate_phone_format(cls, v):
        if v is not None and not validate_phone_number(v):
            raise ValueError('Invalid phone number format')
        return v

    @field_validator('email')
    def validate_email_format(cls, v):
        if v is not None and not validate_email(v):
            raise ValueError('Invalid email format')
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "phone_number": "13800138001",
                "email": "new@example.com",
                "full_name": "李四",
                "is_verified": True
            }
        }
    )

class UserDelete(BaseModel):
    """Request schema for deleting a User"""
    user_id: int = Field(
        ...,
        gt=0,
        description="要删除的用户ID",
        examples=[1]
    )
    
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "user_id": 1
            }
        }
    )

class UserResponse(BaseModel):
    """Response schema for User operations"""
    success: bool = Field(
        ...,
        description="操作是否成功"
    )
    message: str = Field(
        ...,
        description="操作结果消息",
        examples=["操作成功"]
    )
    data: Optional[dict] = Field(
        None,
        description="返回的数据"
    )
    uuid: Optional[UUID] = Field(
        None,
        description="用户UUID"
    )
    timestamp: datetime = Field(
        default_factory=datetime.now,
        description="响应时间戳"
    )
    
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "success": True,
                "message": "用户创建成功",
                "data": {
                    "id": 1,
                    "full_name": "张三"
                },
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "timestamp": "2023-01-01T00:00:00"
            }
        }
    )
