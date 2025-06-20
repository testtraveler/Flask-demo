"""使用 Pydantic V2 定义用户角色模式"""
from datetime import datetime
from pydantic import BaseModel, Field, field_validator, ConfigDict
from typing import Optional
from ..models import UserRole
from ..utils import mysql_timestamp, validate_user_role, ALLOWED_ROLES

class UserRoleBase(BaseModel):
    """用户角色基础模式"""
    id: Optional[int] = Field(
        None,
        description="角色ID(自动生成)",
        examples=[1],
        exclude=True  # 不应出现在创建输入中
    )
    uuid: Optional[bytes] = Field(
        None,
        description="角色UUID(自动生成)",
        examples=["123e4567-e89b-12d3-a456-426614174000"],
        exclude=True
    )
    role_name: str = Field(
        ...,
        min_length=2,
        max_length=20,
        description="角色名称(唯一)",
        examples=['admin']
    )
    
    @field_validator('role_name')
    def validate_role(cls, v):
        """验证角色名称是否有效"""
        if not validate_user_role(v):
            raise ValueError(f'无效的角色名称: {v}。有效角色为: {ALLOWED_ROLES}')
        return v
    
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "role_name": "admin"
            }
        }
    )

class UserRoleCreate(BaseModel):
    """创建用户角色请求模式"""
    role_name: str = Field(
        ...,
        min_length=2,
        max_length=20,
        description="角色名称(唯一)",
        examples=["admin"]
    )
    
    # 复用基础验证器
    @field_validator('role_name')
    def validate_role_create(cls, v):
        return UserRoleBase.validate_role(v)
    
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "role_name": "admin"
            }
        }
    )

class UserRoleRead(UserRoleBase):
    """读取用户角色响应模式"""
    id: int = Field(..., description="角色ID", examples=[1])
    uuid: bytes | str = Field(..., description="角色UUID", examples=["123e4567-e89b-12d3-a456-426614174000"])
    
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
                "role_name": "admin"
            }
        }
    )

class UserRoleUpdate(BaseModel):
    """更新用户角色请求模式"""
    role_name: str = Field(
        ...,
        min_length=2,
        max_length=20,
        description="新角色名称",
        examples=["super_admin"]
    )
    
    @field_validator('role_name')
    def validate_role_update(cls, v):
        return UserRoleBase.validate_role(v)
    
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "role_name": "super_admin"
            }
        }
    )

class UserRoleDelete(BaseModel):
    """删除用户角色请求模式"""
    role_id: int = Field(
        ...,
        gt=0,
        description="要删除的角色ID",
        examples=[1]
    )
    
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "role_id": 1
            }
        }
    )

class UserRoleResponse(BaseModel):
    """用户角色操作响应模式"""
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
        description="角色UUID字符串形式"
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
                "message": "角色创建成功",
                "data": {
                    "id": 1,
                    "role_name": "admin"
                },
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "timestamp": "2023-01-01 00:00:00"
            }
        }
    )

class UserRoleListResponse(BaseModel):
    """批量查询用户角色响应模式"""
    success: bool = Field(True, description="操作是否成功")
    data: list[UserRoleRead] = Field(..., description="用户角色列表数据")
    count: int = Field(..., description="返回的记录数")
    timestamp: datetime = Field(default_factory=mysql_timestamp, description="响应时间戳")
    
    @classmethod
    def from_queryset(cls, queryset: list[UserRole]):
        """直接从查询集合构造响应"""
        return cls(
            data=queryset,
            count=len(queryset)
        )

class UserRolePartialUpdate(BaseModel):
    """部分更新用户角色模式"""
    role_name: Optional[str] = Field(
        None,
        min_length=2,
        max_length=20,
        description="新角色名称",
        examples=["super_admin"]
    )
    
    @field_validator('role_name')
    def validate_role_update(cls, v):
        """验证角色名称"""
        if v is not None:
            return UserRoleBase.validate_role(v)
        return v

class UserRoleQueryParams(BaseModel):
    """查询用户角色参数模式"""
    role_name: Optional[str] = Field(None, description="按角色名称筛选")
    page: int = Field(1, ge=1, description="页码")
    per_page: int = Field(10, ge=1, le=100, description="每页数量")

__all__ = [
    "UserRoleBase",
    "UserRoleCreate",
    "UserRoleRead",
    "UserRoleUpdate",
    "UserRoleDelete",
    "UserRoleResponse",
    "UserRoleListResponse",
    "UserRolePartialUpdate",
    "UserRoleQueryParams"
]