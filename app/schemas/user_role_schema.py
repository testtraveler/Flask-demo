"""UserRole Schema definitions using Pydantic V2"""
from datetime import datetime
from pydantic import BaseModel, Field, field_validator, ConfigDict
from uuid import UUID
from typing import Optional
from ..utils.validation import validate_user_role, ALLOWED_ROLES

class UserRoleBase(BaseModel):
    """Base schema for UserRole"""
    id: Optional[int] = Field(
        None,
        description="角色ID(自动生成)",
        examples=[1],
        exclude=True  # 不应出现在创建输入中
    )
    uuid: Optional[UUID] = Field(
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
        examples=['admin', 'customer', 'companion', 'family']
    )
    
    @field_validator('role_name')
    def validate_role(cls, v):
        """验证角色名称是否有效"""
        if not validate_user_role(v):
            raise ValueError(f'Invalid user role: {v}. Valid roles are: {ALLOWED_ROLES}')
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
    """Request schema for creating a UserRole"""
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
    """Response schema for reading a UserRole"""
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
    """Request schema for updating a UserRole"""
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
    """Request schema for deleting a UserRole"""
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
    """Response schema for UserRole operations"""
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
        description="角色UUID"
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
                "timestamp": "2023-01-01T00:00:00"
            }
        }
    )
