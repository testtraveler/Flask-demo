"""使用 Pydantic V2 定义位置模式"""
from datetime import datetime
from pydantic import BaseModel, Field, field_validator, ConfigDict
from typing import Optional
from uuid import UUID
from ..utils.validation import validate_coordinates

class LocationBase(BaseModel):
    """位置基础模式"""
    id: Optional[int] = Field(
        None,
        description="位置ID(自动生成)",
        examples=[1],
        exclude=True
    )
    uuid: Optional[bytes] = Field(
        None,
        description="位置UUID(自动生成)",
        examples=["123e4567-e89b-12d3-a456-426614174000"],
        exclude=True
    )
    user_id: int = Field(
        ...,
        gt=0,
        description="关联用户ID(关联users.id)",
        examples=[1]
    )
    order_id: Optional[int] = Field(
        None,
        gt=0,
        description="关联订单ID(关联service_orders.id)",
        examples=[1]
    )
    latitude: float = Field(
        ...,
        ge=-90,
        le=90,
        description="纬度(-90到90,精度6位小数)",
        examples=[39.9042]
    )
    longitude: float = Field(
        ...,
        ge=-180,
        le=180,
        description="经度(-180到180,精度6位小数)",
        examples=[116.4074]
    )

    @field_validator('latitude', 'longitude')
    def validate_coords(cls, v, info):
        """验证坐标值是否有效"""
        if not validate_coordinates(
            v if info.field_name == 'latitude' else 0,
            v if info.field_name == 'longitude' else 0
        ):
            raise ValueError(f'无效的{info.field_name}值')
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
                "longitude": 116.4074
            }
        }
    )

class LocationCreateRequest(BaseModel):
    """创建位置请求模式"""
    user_id: int = Field(
        ...,
        gt=0,
        description="关联用户ID(关联users.id)",
        examples=[1]
    )
    order_id: Optional[int] = Field(
        None,
        gt=0,
        description="关联订单ID(关联service_orders.id)",
        examples=[1]
    )
    latitude: float = Field(
        ...,
        ge=-90,
        le=90,
        description="纬度(-90到90,精度6位小数)",
        examples=[39.9042]
    )
    longitude: float = Field(
        ...,
        ge=-180,
        le=180,
        description="经度(-180到180,精度6位小数)",
        examples=[116.4074]
    )

    @field_validator('latitude', 'longitude')
    def validate_coords(cls, v, info):
        """验证坐标值"""
        return LocationBase.validate_coords(v, info)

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

class LocationUpdateRequest(BaseModel):
    """更新位置请求模式"""
    latitude: Optional[float] = Field(
        None,
        ge=-90,
        le=90,
        description="新纬度(-90到90,精度6位小数)",
        examples=[39.9130]
    )
    longitude: Optional[float] = Field(
        None,
        ge=-180,
        le=180,
        description="新经度(-180到180,精度6位小数)",
        examples=[116.3903]
    )

    @field_validator('latitude', 'longitude')
    def validate_coords(cls, v, info):
        """验证坐标值"""
        if v is not None:
            return LocationBase.validate_coords(v, info)
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "latitude": 39.9130,
                "longitude": 116.3903
            }
        }
    )

class LocationResponse(LocationBase):
    """位置响应模式"""
    id: int = Field(..., description="位置ID", examples=[1])
    uuid: bytes | str = Field(..., description="位置UUID", examples=["123e4567-e89b-12d3-a456-426614174000"])
    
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
                "user_id": 1,
                "order_id": 1,
                "latitude": 39.9042,
                "longitude": 116.4074
            }
        }
    )



__all__ = [
    'LocationBase',
    'LocationCreateRequest',
    'LocationUpdateRequest',
    'LocationResponse',
]
