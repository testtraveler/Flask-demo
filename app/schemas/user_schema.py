"""使用 Pydantic V2 定义用户模式"""
from datetime import datetime
from pydantic import BaseModel, Field, field_validator, ConfigDict
from typing import Optional
from ..models import User
from ..utils import validate_phone_number, validate_email, validate_user_role, validate_password


class UserBase(BaseModel):
    """用户基础模式，包含所有基本字段"""
    id: Optional[int] = Field(
        None,
        description="用户ID(自动生成)",
        examples=[1],
        exclude=True  # 不应出现在创建/更新输入中
    )
    uuid: Optional[bytes] = Field(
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
        description="创建时间(自动生成)格式:YYYY-MM-DD HH:MM:SS",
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

    @field_validator('role_name')
    def validate_role_name(cls, v):
        """验证角色名称"""
        if v is not None and not validate_user_role(v):
            raise ValueError('无效的角色名称')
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
                "created_at": "2023-01-01 00:00:00",
                "updated_at": "2023-01-02 00:00:00",
                "role_name": "user"
            }
        },
        exclude=['password_hash']  # 排除密码哈希字段
    )

class UserCreate(BaseModel):
    """创建用户请求模式"""
    user_role_id: int = Field(
        ..., 
        gt=0,
        description="关联的角色ID",
        examples=[1]
    )
    password: str = Field(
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
                "user_role_id": 1,
                "password": "MySecurePassword123!",
                "full_name": "张三",
                "phone_number": "13800138000",
                "email": "user@example.com"
            }
        }
    )

class UserRead(UserBase):
    """读取用户响应模式"""
    id: int = Field(..., description="用户ID", examples=[1])
    uuid: bytes | str = Field(..., description="用户UUID", examples=["123e4567-e89b-12d3-a456-426614174000"])
    
    @field_validator('uuid', mode='before')
    def convert_uuid_to_bytes(cls, v):
        """确保UUID最终存储为bytes类型"""
        from uuid import UUID
        if isinstance(v, str):
            return UUID(v).bytes
        return v
    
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
                "created_at": "2023-01-01 00:00:00",
                "updated_at": "2023-01-02 00:00:00",
                "role_name": "user"
            }
        }
    )

class UserUpdate(BaseModel):
    """更新用户请求模式"""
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
                "phone_number": "13800138001",
                "email": "new@example.com",
                "full_name": "李四",
                "is_verified": True
            }
        }
    )

class UserDelete(BaseModel):
    """删除用户请求模式"""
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
    """用户操作响应模式"""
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
    uuid: Optional[str] = Field(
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
                "timestamp": "2023-01-01 00:00:00"
            }
        }
    )

class UserListResponse(BaseModel):
    """批量查询用户响应模式"""
    success: bool = Field(True, description="操作是否成功")
    data: list[UserRead] = Field(..., description="用户列表数据")
    count: int = Field(..., description="返回的记录数")
    timestamp: datetime = Field(default_factory=datetime.now, description="响应时间戳")
    
    @classmethod
    def from_queryset(cls, queryset: list[User]):
        """直接从查询集合构造响应"""
        return cls(
            data=queryset,
            count=len(queryset)
        )

class UserQueryParams(BaseModel):
    """查询用户参数模式"""
    role_id: Optional[int] = Field(None, gt=0, description="按角色ID筛选")
    phone_number: Optional[str] = Field(None, description="按手机号筛选")
    email: Optional[str] = Field(None, description="按邮箱筛选")
    is_verified: Optional[bool] = Field(None, description="按验证状态筛选")
    page: int = Field(1, ge=1, description="页码")
    per_page: int = Field(10, ge=1, le=100, description="每页数量")

class UserPasswordReset(BaseModel):
    """用户密码重置模式"""
    current_password: str = Field(..., description="当前密码")
    new_password: str = Field(..., min_length=8, max_length=64, description="新密码")
    
    @field_validator('new_password')
    def validate_password_format(cls, v):
        """验证密码格式"""
        if not validate_password(v):
            raise ValueError('无效的密码格式')
        return v

class UserSafeRead(UserRead):
    """安全版本读取模式，排除所有敏感字段"""
    model_config = ConfigDict(
        exclude=["password_hash", "email", "phone_number"]
    )

class UserDeleteConfirm(BaseModel):
    """删除确认模式"""
    user_id: int = Field(..., gt=0, description="要删除的用户ID")
    confirmation: str = Field(..., pattern=r"^DELETE$", description="必须输入DELETE确认")

class UserLoginResponse(UserResponse):
    """登录专用响应模式"""
    access_token: str = Field(..., description="访问令牌")
    refresh_token: str = Field(..., description="刷新令牌")
    expires_in: int = Field(..., description="令牌有效期(秒)")

class UserPartialUpdate(BaseModel):
    """部分更新用户信息模式"""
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
                "phone_number": "13800138001",
                "email": "new@example.com",
                "full_name": "李四"
            }
        }
    )

class UserStats(BaseModel):
    """用户统计信息"""
    total_users: int = Field(..., description="用户总数")
    verified_users: int = Field(..., description="已验证用户数")
    active_users: int = Field(..., description="活跃用户数")
    by_role: dict[str, int] = Field(..., description="按角色统计")


__all__ = [
    "UserBase",
    "UserCreate",
    "UserRead",
    "UserUpdate",
    "UserDelete",
    "UserResponse",
    "UserListResponse",
    "UserQueryParams",
    "UserPasswordReset",
    "UserSafeRead",
    "UserDeleteConfirm",
    "UserLoginResponse",
    "UserPartialUpdate",
    "UserStats"
]