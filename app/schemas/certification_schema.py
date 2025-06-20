"""Certification Schema definitions using Pydantic V2"""
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict
from uuid import UUID
from typing import Optional

class CertificationBase(BaseModel):
    """Base schema for Certification"""
    id: Optional[int] = Field(
        None,
        description="认证ID(自动生成)",
        examples=[1],
        exclude=True
    )
    uuid: Optional[UUID] = Field(
        None,
        description="认证UUID(自动生成)",
        examples=["123e4567-e89b-12d3-a456-426614174000"],
        exclude=True
    )
    name: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="认证名称",
        examples=["高级护理认证"]
    )
    description: Optional[str] = Field(
        None,
        max_length=255,
        description="认证描述",
        examples=["具备高级护理技能的认证"]
    )

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "name": "高级护理认证",
                "description": "具备高级护理技能的认证"
            }
        }
    )

class CertificationCreate(BaseModel):
    """Request schema for creating a Certification"""
    name: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="认证名称",
        examples=["高级护理认证"]
    )
    description: Optional[str] = Field(
        None,
        max_length=255,
        description="认证描述",
        examples=["具备高级护理技能的认证"]
    )

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "name": "高级护理认证",
                "description": "具备高级护理技能的认证"
            }
        }
    )

class CertificationRead(CertificationBase):
    """Response schema for reading a Certification"""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "id": 1,
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "name": "高级护理认证",
                "description": "具备高级护理技能的认证"
            }
        }
    )

class CertificationUpdate(BaseModel):
    """Request schema for updating a Certification"""
    name: Optional[str] = Field(
        None,
        min_length=2,
        max_length=100,
        description="新认证名称",
        examples=["高级护理认证"]
    )
    description: Optional[str] = Field(
        None,
        max_length=255,
        description="新认证描述",
        examples=["具备高级护理技能的认证"]
    )

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "name": "高级护理认证",
                "description": "具备高级护理技能的认证"
            }
        }
    )

class CertificationDelete(BaseModel):
    """Request schema for deleting a Certification"""
    certification_id: int = Field(
        ...,
        gt=0,
        description="要删除的认证ID",
        examples=[1]
    )
    
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "certification_id": 1
            }
        }
    )

class CertificationResponse(BaseModel):
    """Response schema for Certification operations"""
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
        description="认证UUID"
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
                "message": "认证创建成功",
                "data": {
                    "id": 1,
                    "name": "高级护理认证"
                },
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "timestamp": "2023-01-01T00:00:00"
            }
        }
    )
