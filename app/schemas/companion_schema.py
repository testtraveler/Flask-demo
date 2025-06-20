"""使用 Pydantic V2 定义陪伴者模式"""
from datetime import datetime
from decimal import Decimal
from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import Optional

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

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "certification_id": 1,
                "service_count": 10,
                "avg_rating": 4.5
            }
        }
    )

class CompanionCreate(BaseModel):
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

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "user_id": 1,
                "certification_id": 1
            }
        }
    )

class CompanionRead(CompanionBase):
    """读取陪伴者响应模式"""
    id: int = Field(..., description="用户ID", examples=[1])
    uuid: bytes | str = Field(..., description="陪伴者UUID", examples=["123e4567-e89b-12d3-a456-426614174000"])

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
                "certification_id": 1,
                "service_count": 10,
                "avg_rating": 4.5
            }
        }
    )

class CompanionUpdate(BaseModel):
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
                "certification_id": 2
            }
        }
    )

class CompanionDelete(BaseModel):
    """删除陪伴者请求模式"""
    companion_id: int = Field(
        ...,
        gt=0,
        description="要删除的陪伴者ID",
        examples=[1]
    )
    
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "companion_id": 1
            }
        }
    )

class CompanionResponse(BaseModel):
    """陪伴者操作响应模式"""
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
        description="陪伴者UUID"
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
                "message": "陪伴者创建成功",
                "data": {
                    "id": 1,
                    "certification_id": 1
                },
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "timestamp": "2023-01-01T00:00:00"
            }
        }
    )

__all__ = [
    "CompanionBase",
    "CompanionCreate",
    "CompanionRead",
    "CompanionUpdate",
    "CompanionDelete",
    "CompanionResponse"
]