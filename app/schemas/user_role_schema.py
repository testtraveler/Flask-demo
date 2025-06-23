"""使用 Pydantic V2 定义用户角色模式"""
from datetime import datetime
from pydantic import BaseModel, Field, field_validator, ConfigDict
from typing import Optional
from ..utils import validate_user_role, ALLOWED_ROLES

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

class UserRoleCreateRequest(BaseModel):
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

class UserRoleUpdateRequest(BaseModel):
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

class UserRoleResponse(UserRoleBase):
    """用户角色通用响应模式"""
    id: int = Field(..., gt=0, description="角色ID", examples=[1])
    uuid: bytes | str = Field(..., description="角色UUID", examples=["123e4567-e89b-12d3-a456-426614174000"])
    
    @field_validator('uuid', mode='before')
    def convert_uuid_to_bytes(cls, v):
        """确保UUID最终存储为str类型"""
        from uuid import UUID
        if isinstance(v, bytes):
            return str(UUID(bytes=v))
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


__all__ = [
    "UserRoleBase",
    "UserRoleCreateRequest",
    "UserRoleUpdateRequest",
    "UserRoleResponse",
]