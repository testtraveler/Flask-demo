"""使用 Pydantic V2 定义位置模式"""
from datetime import datetime
from pydantic import BaseModel, Field, field_validator, ConfigDict
from typing import Optional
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
    recorded_at: Optional[datetime] = Field(
        None,
        description="记录时间(自动生成)",
        exclude=True
    )

    @field_validator('latitude', 'longitude')
    def validate_coords(cls, v, info):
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
                "longitude": 116.4074,
                "recorded_at": "2023-01-01T00:00:00"
            }
        }
    )

class LocationCreate(BaseModel):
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
                "user_id": 1,
                "order_id": 1,
                "latitude": 39.9042,
                "longitude": 116.4074
            }
        }
    )

class LocationRead(LocationBase):
    """读取位置响应模式"""
    id: int = Field(..., description="位置ID", examples=[1])
    uuid: bytes | str = Field(..., description="位置UUID", examples=["123e4567-e89b-12d3-a456-426614174000"])
    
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
                "user_id": 1,
                "order_id": 1,
                "latitude": 39.9042,
                "longitude": 116.4074,
                "recorded_at": "2023-01-01T00:00:00"
            }
        }
    )

class LocationUpdate(BaseModel):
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
                "latitude": 39.9130,
                "longitude": 116.3903
            }
        }
    )

class LocationDelete(BaseModel):
    """删除位置请求模式"""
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
    """位置操作响应模式"""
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
        description="位置UUID字符串",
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
                "message": "位置创建成功",
                "data": {
                    "id": 1,
                    "user_id": 1,
                    "latitude": 39.9042,
                    "longitude": 116.4074
                },
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "timestamp": "2023-01-01T00:00:00"
            }
        }
    )

__all__ = [
    'LocationBase',
    'LocationCreate',
    'LocationRead',
    'LocationUpdate',
    'LocationDelete',
    'LocationResponse'
]