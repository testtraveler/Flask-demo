"""Companion Schema definitions using Pydantic V2"""
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict
from uuid import UUID
from typing import Optional

class CompanionBase(BaseModel):
    """Base schema for Companion"""
    id: Optional[int] = Field(
        None,
        description="陪伴者ID(自动生成)",
        examples=[1],
        exclude=True
    )
    uuid: Optional[UUID] = Field(
        None,
        description="陪伴者UUID(自动生成)",
        examples=["123e4567-e89b-12d3-a456-426614174000"],
        exclude=True
    )
    certification_id: int = Field(
        ...,
        gt=0,
        description="关联的认证ID",
        examples=[1]
    )
    service_count: int = Field(
        default=0,
        ge=0,
        description="服务次数",
        examples=[10]
    )
    avg_rating: float = Field(
        default=0.0,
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
    """Request schema for creating a Companion"""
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
    """Response schema for reading a Companion"""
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
    """Request schema for updating a Companion"""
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
    """Request schema for deleting a Companion"""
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
    """Response schema for Companion operations"""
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
