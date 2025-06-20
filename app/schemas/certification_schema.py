"""使用 Pydantic V2 定义证书模式"""
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import Optional, Union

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
        description="证书名称",
        examples=["高级护理认证"]
    )
    description: Optional[str] = Field(
        None,
        max_length=255,
        description="证书描述",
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
    """创建证书请求模式"""
    name: str = Field(
        ...,
        min_length=2,
        max_length=100,
        description="证书名称",
        examples=["高级护理认证"]
    )
    description: Optional[str] = Field(
        None,
        max_length=255,
        description="证书描述",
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
    """读取证书响应模式"""
    id: int = Field(..., description="证书ID", examples=[1])
    uuid: bytes | str = Field(..., description="证书UUID字符串", examples=["123e4567-e89b-12d3-a456-426614174000"])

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
                "name": "高级护理认证",
                "description": "具备高级护理技能的认证"
            }
        }
    )

class CertificationUpdate(BaseModel):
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
                "name": "高级护理认证",
                "description": "具备高级护理技能的认证"
            }
        }
    )

class CertificationDelete(BaseModel):
    """删除证书请求模式"""
    certification_id: int = Field(
        ...,
        gt=0,
        description="要删除的证书ID",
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
    """证书操作响应模式"""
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
        description="证书UUID字符串",
        examples=["123e4567-e89b-12d3-a456-426614174000"]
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
                "message": "证书创建成功",
                "data": {
                    "id": 1,
                    "name": "高级护理认证"
                },
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "timestamp": "2023-01-01T00:00:00"
            }
        }
    )

__all__ = [
    "CertificationBase",
    "CertificationCreate",
    "CertificationRead",
    "CertificationUpdate",
    "CertificationDelete",
    "CertificationResponse"
]