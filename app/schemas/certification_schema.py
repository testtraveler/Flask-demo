"""使用 Pydantic V2 定义证书模式"""
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import Optional
from uuid import UUID

class CertificationBase(BaseModel):
    """证书基础模式"""
    id: Optional[int] = Field(
        None,
        description="证书ID(自动生成)",
        examples=[1],
        exclude=True
    )
    uuid: Optional[bytes] = Field(
        None,
        description="证书UUID(自动生成)",
        examples=["123e4567-e89b-12d3-a456-426614174000"],
        exclude=True
    )
    name: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="证书名称(唯一)",
        examples=["高级护理认证"]
    )
    description: Optional[str] = Field(
        None,
        max_length=255,
        description="证书描述",
        examples=["具备高级护理技能的认证"]
    )
    created_at: datetime = Field(
        default_factory=datetime.now,
        description="创建时间"
    )

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "name": "高级护理认证",
                "description": "具备高级护理技能的认证",
                "created_at": "2023-01-01T00:00:00"
            }
        }
    )

class CertificationCreateRequest(BaseModel):
    """创建证书请求模式"""
    name: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="证书名称(唯一)",
        examples=["高级护理认证"]
    )
    description: Optional[str] = Field(
        None,
        max_length=255,
        description="证书描述",
        examples=["具备高级护理技能的认证"]
    )
    created_at: Optional[datetime] = Field(
        None,
        description="创建时间(可选，默认为当前时间)"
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

class CertificationUpdateRequest(BaseModel):
    """更新证书请求模式"""
    name: Optional[str] = Field(
        None,
        min_length=2,
        max_length=100,
        description="新证书名称",
        examples=["高级护理认证"]
    )
    description: Optional[str] = Field(
        None,
        max_length=255,
        description="新证书描述",
        examples=["具备高级护理技能的认证"]
    )

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "name": "高级护理认证",
                "description": "具备高级护理技能的认证"
            }
        }
    )

class CertificationResponse(CertificationBase):
    """证书响应模式"""
    id: int = Field(..., description="证书ID", examples=[1])
    uuid: bytes | str = Field(..., description="证书UUID", examples=["123e4567-e89b-12d3-a456-426614174000"])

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
                "name": "高级护理认证",
                "description": "具备高级护理技能的认证",
                "created_at": "2023-01-01T00:00:00"
            }
        }
    )


__all__ = [
    "CertificationBase",
    "CertificationCreateRequest",
    "CertificationUpdateRequest",
    "CertificationResponse",
]
