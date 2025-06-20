"""Pet Schema definitions using Pydantic V2"""
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict
from uuid import UUID
from typing import Optional

class PetBase(BaseModel):
    """Base schema for Pet"""
    id: Optional[int] = Field(
        None,
        description="宠物ID(自动生成)",
        examples=[1],
        exclude=True
    )
    uuid: Optional[UUID] = Field(
        None,
        description="宠物UUID(自动生成)",
        examples=["123e4567-e89b-12d3-a456-426614174000"],
        exclude=True
    )
    owner_id: int = Field(
        ...,
        gt=0,
        description="主人用户ID",
        examples=[1]
    )
    name: str = Field(
        ...,
        min_length=2,
        max_length=50,
        description="宠物名称",
        examples=["豆豆"]
    )
    pet_type: str = Field(
        ...,
        max_length=20,
        description="宠物类型",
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

class PetCreate(BaseModel):
    """Request schema for creating a Pet"""
    owner_id: int = Field(
        ...,
        gt=0,
        description="主人用户ID",
        examples=[1]
    )
    name: str = Field(
        ...,
        min_length=2,
        max_length=50,
        description="宠物名称",
        examples=["豆豆"]
    )
    pet_type: str = Field(
        ...,
        max_length=20,
        description="宠物类型",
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

class PetRead(PetBase):
    """Response schema for reading a Pet"""
    model_config = ConfigDict(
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

class PetUpdate(BaseModel):
    """Request schema for updating a Pet"""
    name: Optional[str] = Field(
        None,
        min_length=2,
        max_length=50,
        description="新宠物名称",
        examples=["毛毛"]
    )
    pet_type: Optional[str] = Field(
        None,
        max_length=20,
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
                "name": "毛毛",
                "pet_type": "cat",
                "special_notes": "对牛奶过敏"
            }
        }
    )

class PetDelete(BaseModel):
    """Request schema for deleting a Pet"""
    pet_id: int = Field(
        ...,
        gt=0,
        description="要删除的宠物ID",
        examples=[1]
    )
    
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "pet_id": 1
            }
        }
    )

class PetResponse(BaseModel):
    """Response schema for Pet operations"""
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
        description="宠物UUID"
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
                "message": "宠物创建成功",
                "data": {
                    "id": 1,
                    "name": "豆豆"
                },
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "timestamp": "2023-01-01T00:00:00"
            }
        }
    )
