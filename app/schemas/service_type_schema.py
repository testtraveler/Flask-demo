"""ServiceType Schema definitions using Pydantic V2"""
from datetime import datetime
from pydantic import BaseModel, Field, field_validator, ConfigDict
from uuid import UUID
from typing import Optional
from ..utils import validate_service_type

class ServiceTypeBase(BaseModel):
    """Base schema for ServiceType"""
    id: Optional[int] = Field(
        None,
        description="服务类型ID(自动生成)",
        examples=[1],
        exclude=True
    )
    uuid: Optional[bytes] = Field(
        None,
        description="服务类型UUID(自动生成)",
        examples=["123e4567-e89b-12d3-a456-426614174000"],
        exclude=True
    )
    name: str = Field(
        ...,
        min_length=2,
        max_length=50,
        description="服务类型名称",
        examples=["日常陪伴"]
    )
    description: str = Field(
        ...,
        max_length=1000,
        description="服务类型描述",
        examples=["提供日常陪伴、聊天、散步等服务"]
    )

    @field_validator('name')
    def validate_service_type(cls, v):
        if v is not None and not validate_service_type(v):
            raise ValueError('Invalid service type')
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "name": "日常陪伴",
                "description": "提供日常陪伴、聊天、散步等服务"
            }
        }
    )

class ServiceTypeCreate(BaseModel):
    """Request schema for creating a ServiceType"""
    name: str = Field(
        ...,
        min_length=2,
        max_length=50,
        description="服务类型名称",
        examples=["日常陪伴"]
    )
    description: Optional[str] = Field(
        None,
        max_length=1000,
        description="服务类型描述",
        examples=["提供日常陪伴、聊天、散步等服务"]
    )

    @field_validator('name')
    def validate_service_type(cls, v):
        if v is not None and not validate_service_type(v):
            raise ValueError('Invalid service type')
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "name": "日常陪伴",
                "description": "提供日常陪伴、聊天、散步等服务"
            }
        }
    )

class ServiceTypeRead(ServiceTypeBase):
    """Response schema for reading a ServiceType"""
    id: int = Field(..., description="服务类型ID", examples=[1])
    uuid: bytes | str = Field(..., description="服务类型UUID", examples=["123e4567-e89b-12d3-a456-426614174000"])
    
    description: Optional[str] = Field(
        None,
        max_length=1000,
        description="服务类型描述",
        examples=["提供日常陪伴、聊天、散步等服务"]
    )
    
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
                "name": "日常陪伴",
                "description": "提供日常陪伴、聊天、散步等服务"
            }
        }
    )

class ServiceTypeUpdate(BaseModel):
    """Request schema for updating a ServiceType"""
    name: Optional[str] = Field(
        None,
        min_length=2,
        max_length=50,
        description="新服务类型名称",
        examples=["医疗陪护"]
    )
    description: Optional[str] = Field(
        None,
        max_length=1000,
        description="新服务类型描述",
        examples=["提供医疗陪护、服药提醒等服务"]
    )

    @field_validator('name')
    def validate_service_type(cls, v):
        if v is not None and not validate_service_type(v):
            raise ValueError('Invalid service type')
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "name": "医疗陪护",
                "description": "提供医疗陪护、服药提醒等服务"
            }
        }
    )

class ServiceTypeDelete(BaseModel):
    """Request schema for deleting a ServiceType"""
    type_id: int = Field(
        ...,
        gt=0,
        description="要删除的服务类型ID",
        examples=[1]
    )
    
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "type_id": 1
            }
        }
    )

class ServiceTypeResponse(BaseModel):
    """Response schema for ServiceType operations"""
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
        description="服务类型UUID"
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
                "message": "服务类型创建成功",
                "data": {
                    "id": 1,
                    "name": "日常陪伴"
                },
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "timestamp": "2023-01-01T00:00:00"
            }
        }
    )

__all__ = [
    'ServiceTypeBase',
    'ServiceTypeCreate',
    'ServiceTypeRead',
    'ServiceTypeUpdate',
    'ServiceTypeDelete',
    'ServiceTypeResponse'
]