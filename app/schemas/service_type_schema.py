"""服务类型模式定义，使用 Pydantic V2"""
from pydantic import BaseModel, Field, field_validator, ConfigDict
from uuid import UUID
from typing import Optional
from ..utils import validate_service_type

class ServiceTypeBase(BaseModel):
    """服务类型基础模式"""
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
        description="服务类型名称(唯一)",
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
        """验证服务类型名称是否有效"""
        if not validate_service_type(v):
            raise ValueError('无效的服务类型名称')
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

class ServiceTypeCreateRequest(BaseModel):
    """创建服务类型请求模式"""
    name: str = Field(
        ...,
        min_length=2,
        max_length=50,
        description="服务类型名称(唯一)",
        examples=["日常陪伴"]
    )
    description: Optional[str] = Field(
        None,
        max_length=1000,
        description="服务类型描述",
        examples=["提供日常陪伴、聊天、散步等服务"]
    )

    @field_validator('name')
    def validate_service_type_create(cls, v):
        """验证服务类型名称"""
        return ServiceTypeBase.validate_service_type(v)

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "name": "日常陪伴",
                "description": "提供日常陪伴、聊天、散步等服务"
            }
        }
    )

class ServiceTypeUpdateRequest(BaseModel):
    """更新服务类型请求模式"""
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
    def validate_service_type_update(cls, v):
        """验证服务类型名称"""
        if v is not None:
            return ServiceTypeBase.validate_service_type(v)
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "name": "医疗陪护",
                "description": "提供医疗陪护、服药提醒等服务"
            }
        }
    )

class ServiceTypeResponse(ServiceTypeBase):
    """服务类型响应模式"""
    id: int = Field(..., description="服务类型ID", examples=[1])
    uuid: bytes | str = Field(..., description="服务类型UUID", examples=["123e4567-e89b-12d3-a456-426614174000"])
    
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
                "name": "日常陪伴",
                "description": "提供日常陪伴、聊天、散步等服务"
            }
        }
    )

__all__ = [
    'ServiceTypeBase',
    'ServiceTypeCreateRequest',
    'ServiceTypeUpdateRequest',
    'ServiceTypeResponse',
]
