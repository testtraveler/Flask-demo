"""使用 Pydantic V2 定义宠物模式"""
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import Optional, Literal
from uuid import UUID

class PetBase(BaseModel):
    """宠物基础模式"""
    id: Optional[int] = Field(
        None,
        description="宠物ID(自动生成)",
        examples=[1],
        exclude=True
    )
    uuid: Optional[bytes] = Field(
        None,
        description="宠物UUID(自动生成)",
        examples=["123e4567-e89b-12d3-a456-426614174000"],
        exclude=True
    )
    owner_id: int = Field(
        ...,
        gt=0,
        description="主人用户ID(关联users.id)",
        examples=[1]
    )
    name: str = Field(
        ...,
        min_length=2,
        max_length=50,
        description="宠物名称",
        examples=["豆豆"]
    )
    pet_type: Literal['dog', 'cat', 'bird', 'other'] = Field(
        ...,
        description="宠物类型(dog/cat/bird/other)",
        examples=["dog"]
    )
    special_notes: Optional[str] = Field(
        None,
        max_length=500,
        description="特殊说明",
        examples=["对花生过敏"]
    )

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "owner_id": 1,
                "name": "豆豆",
                "pet_type": "dog",
                "special_notes": "对花生过敏"
            }
        }
    )

class PetCreateRequest(BaseModel):
    """创建宠物请求模式"""
    owner_id: int = Field(
        ...,
        gt=0,
        description="主人用户ID(关联users.id)",
        examples=[1]
    )
    name: str = Field(
        ...,
        min_length=2,
        max_length=50,
        description="宠物名称",
        examples=["豆豆"]
    )
    pet_type: Literal['dog', 'cat', 'bird', 'other'] = Field(
        ...,
        description="宠物类型(dog/cat/bird/other)",
        examples=["dog"]
    )
    special_notes: Optional[str] = Field(
        None,
        max_length=500,
        description="特殊说明",
        examples=["对花生过敏"]
    )

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "owner_id": 1,
                "name": "豆豆",
                "pet_type": "dog",
                "special_notes": "对花生过敏"
            }
        }
    )

class PetUpdateRequest(BaseModel):
    """更新宠物请求模式"""
    name: Optional[str] = Field(
        None,
        min_length=2,
        max_length=50,
        description="新宠物名称",
        examples=["毛毛"]
    )
    pet_type: Optional[Literal['dog', 'cat', 'bird', 'other']] = Field(
        None,
        description="新宠物类型",
        examples=["cat"]
    )
    special_notes: Optional[str] = Field(
        None,
        max_length=500,
        description="新特殊说明",
        examples=["对牛奶过敏"]
    )

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "name": "毛毛",
                "pet_type": "cat",
                "special_notes": "对牛奶过敏"
            }
        }
    )

class PetResponse(PetBase):
    """宠物响应模式"""
    id: int = Field(..., description="宠物ID", examples=[1])
    uuid: bytes | str = Field(..., description="宠物UUID", examples=["123e4567-e89b-12d3-a456-426614174000"])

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
                "owner_id": 1,
                "name": "豆豆",
                "pet_type": "dog",
                "special_notes": "对花生过敏"
            }
        }
    )

__all__ = [
    "PetBase",
    "PetCreateRequest",
    "PetUpdateRequest",
    "PetResponse",
]
