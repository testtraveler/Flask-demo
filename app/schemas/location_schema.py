"""Location Schema definitions using Pydantic V2"""
from datetime import datetime
from pydantic import BaseModel, Field, field_validator, ConfigDict
from uuid import UUID
from typing import Optional
from ..utils.validation import validate_coordinates

class LocationBase(BaseModel):
    """Base schema for Location"""
    id: Optional[int] = Field(
        None,
        description="位置ID(自动生成)",
        examples=[1],
        exclude=True
    )
    uuid: Optional[UUID] = Field(
        None,
        description="位置UUID(自动生成)",
        examples=["123e4567-e89b-12d3-a456-426614174000"],
        exclude=True
    )
    user_id: int = Field(
        ...,
        gt=0,
        description="关联用户ID",
        examples=[1]
    )
    order_id: Optional[int] = Field(
        None,
        gt=0,
        description="关联订单ID(可选)",
        examples=[1]
    )
    latitude: float = Field(
        ...,
        ge=-90,
        le=90,
        description="纬度(-90到90)",
        examples=[39.9042]
    )
    longitude: float = Field(
        ...,
        ge=-180,
        le=180,
        description="经度(-180到180)",
        examples=[116.4074]
    )
    recorded_at: Optional[datetime] = Field(
        None,
        description="记录时间(自动生成)",
        exclude=True
    )

    @field_validator('latitude', 'longitude')
    def validate_coords(cls, v, field):
        if not validate_coordinates(
            v if field.name == 'latitude' else 0,
            v if field.name == 'longitude' else 0
        ):
            raise ValueError(f'Invalid {field.name} value')
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "user_id": 1,
                "order_id": 1,
                "latitude": 39.9042,
                "longitude": 116.4074,
                "recorded_at": "2023-01-01T00:00:00"
            }
        }
    )

class LocationCreate(BaseModel):
    """Request schema for creating a Location"""
    user_id: int = Field(
        ...,
        gt=0,
        description="关联用户ID",
        examples=[1]
    )
    order_id: Optional[int] = Field(
        None,
        gt=0,
        description="关联订单ID(可选)",
        examples=[1]
    )
    latitude: float = Field(
        ...,
        ge=-90,
        le=90,
        description="纬度(-90到90)",
        examples=[39.9042]
    )
    longitude: float = Field(
        ...,
        ge=-180,
        le=180,
        description="经度(-180到180)",
        examples=[116.4074]
    )

    @field_validator('latitude', 'longitude')
    def validate_coords(cls, v, field):
        if not validate_coordinates(
            v if field.name == 'latitude' else 0,
            v if field.name == 'longitude' else 0
        ):
            raise ValueError(f'Invalid {field.name} value')
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "user_id": 1,
                "order_id": 1,
                "latitude": 39.9042,
                "longitude": 116.4074
            }
        }
    )

class LocationRead(LocationBase):
    """Response schema for reading a Location"""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "id": 1,
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "user_id": 1,
                "order_id": 1,
                "latitude": 39.9042,
                "longitude": 116.4074,
                "recorded_at": "2023-01-01T00:00:00"
            }
        }
    )

class LocationUpdate(BaseModel):
    """Request schema for updating a Location"""
    latitude: Optional[float] = Field(
        None,
        ge=-90,
        le=90,
        description="新纬度",
        examples=[39.9130]
    )
    longitude: Optional[float] = Field(
        None,
        ge=-180,
        le=180,
        description="新经度",
        examples=[116.3903]
    )

    @field_validator('latitude', 'longitude')
    def validate_coords(cls, v, field):
        if v is not None and not validate_coordinates(
            v if field.name == 'latitude' else 0,
            v if field.name == 'longitude' else 0
        ):
            raise ValueError(f'Invalid {field.name} value')
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "latitude": 39.9130,
                "longitude": 116.3903
            }
        }
    )

class LocationDelete(BaseModel):
    """Request schema for deleting a Location"""
    location_id: int = Field(
        ...,
        gt=0,
        description="要删除的位置ID",
        examples=[1]
    )
    
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "location_id": 1
            }
        }
    )

class LocationResponse(BaseModel):
    """Response schema for Location operations"""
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
        description="位置UUID"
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
                "message": "位置更新成功",
                "data": {
                    "id": 1,
                    "latitude": 39.9130,
                    "longitude": 116.3903
                },
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "timestamp": "2023-01-01T00:00:00"
            }
        }
    )
