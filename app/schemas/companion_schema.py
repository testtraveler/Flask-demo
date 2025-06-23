"""使用 Pydantic V2 定义陪伴者模式"""
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import Optional
from uuid import UUID

class CompanionBase(BaseModel):
    """陪伴者基础模式"""
    id: Optional[int] = Field(
        None,
        description="用户ID(关联users.id)",
        examples=[1],
        exclude=True
    )
    uuid: Optional[bytes] = Field(
        None,
        description="陪伴者UUID(自动生成)",
        examples=["123e4567-e89b-12d3-a456-426614174000"],
        exclude=True
    )
    certification_id: int = Field(
        ...,
        gt=0,
        description="关联的认证ID(关联certifications.id)",
        examples=[1]
    )
    service_count: int = Field(
        default=0,
        ge=0,
        description="服务次数",
        examples=[10]
    )
    avg_rating: Decimal = Field(
        default=Decimal('0.00'),
        ge=0,
        le=5,
        description="平均评分(0-5)",
        examples=[4.5]
    )
    registered_at: datetime = Field(
        default_factory=datetime.now,
        description="注册时间"
    )

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "certification_id": 1,
                "service_count": 10,
                "avg_rating": 4.5,
                "registered_at": "2023-01-01T00:00:00"
            }
        }
    )

class CompanionCreateRequest(BaseModel):
    """创建陪伴者请求模式"""
    user_id: int = Field(
        ...,
        gt=0,
        description="关联的用户ID",
        examples=[1]
    )
    certification_id: int = Field(
        ...,
        gt=0,
        description="关联的认证ID",
        examples=[1]
    )
    registered_at: Optional[datetime] = Field(
        None,
        description="注册时间(可选，默认为当前时间)"
    )

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "user_id": 1,
                "certification_id": 1
            }
        }
    )

class CompanionUpdateRequest(BaseModel):
    """更新陪伴者请求模式"""
    certification_id: Optional[int] = Field(
        None,
        gt=0,
        description="新认证ID",
        examples=[2]
    )

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "certification_id": 2
            }
        }
    )

class CompanionResponse(CompanionBase):
    """陪伴者响应模式"""
    id: int = Field(..., description="用户ID", examples=[1])
    uuid: bytes | str = Field(..., description="陪伴者UUID", examples=["123e4567-e89b-12d3-a456-426614174000"])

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
                "certification_id": 1,
                "service_count": 10,
                "avg_rating": 4.5,
                "registered_at": "2023-01-01T00:00:00"
            }
        }
    )


__all__ = [
    "CompanionBase",
    "CompanionCreateRequest",
    "CompanionUpdateRequest",
    "CompanionResponse",
]
