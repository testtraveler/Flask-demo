"""使用 Pydantic V2 定义设备注册模式"""
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import Optional, Literal
from uuid import UUID
from ..utils import validate_mac_address

class DeviceRegistryBase(BaseModel):
    """设备注册基础模式"""
    id: Optional[int] = Field(
        None,
        description="设备ID(自动生成)",
        examples=[1],
        exclude=True
    )
    uuid: Optional[bytes] = Field(
        None,
        description="设备UUID(自动生成)",
        examples=["123e4567-e89b-12d3-a456-426614174000"],
        exclude=True
    )
    user_id: int = Field(
        ...,
        gt=0,
        description="用户ID(关联users.id)",
        examples=[1]
    )
    device_type: Literal['smart_watch', 'health_monitor', 'location_tracker', 'other'] = Field(
        ...,
        description="设备类型",
        examples=["smart_watch"]
    )
    mac_address: str = Field(
        ...,
        min_length=17,
        max_length=17,
        description="MAC地址(格式如: 00:1A:2B:3C:4D:5E)",
        examples=["00:1A:2B:3C:4D:5E"]
    )
    is_active: bool = Field(
        default=True,
        description="设备是否激活"
    )
    registered_at: datetime = Field(
        default_factory=datetime.now,
        description="注册时间"
    )

    @field_validator('mac_address')
    def validate_mac(cls, v):
        """验证MAC地址格式"""
        if not validate_mac_address(v):
            raise ValueError('无效的MAC地址格式(如: 00:1A:2B:3C:4D:5E)')
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "user_id": 1,
                "device_type": "smart_watch",
                "mac_address": "00:1A:2B:3C:4D:5E",
                "is_active": True,
                "registered_at": "2023-01-01T00:00:00"
            }
        }
    )

class DeviceRegistryCreateRequest(BaseModel):
    """创建设备注册请求模式"""
    user_id: int = Field(
        ...,
        gt=0,
        description="用户ID(关联users.id)",
        examples=[1]
    )
    device_type: Literal['smart_watch', 'health_monitor', 'location_tracker', 'other'] = Field(
        ...,
        description="设备类型",
        examples=["smart_watch"]
    )
    mac_address: str = Field(
        ...,
        min_length=17,
        max_length=17,
        description="MAC地址(格式如: 00:1A:2B:3C:4D:5E)",
        examples=["00:1A:2B:3C:4D:5E"]
    )
    registered_at: Optional[datetime] = Field(
        None,
        description="注册时间(可选，默认为当前时间)"
    )

    @field_validator('mac_address')
    def validate_mac(cls, v):
        """验证MAC地址格式"""
        return DeviceRegistryBase.validate_mac(v)

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "user_id": 1,
                "device_type": "smart_watch",
                "mac_address": "00:1A:2B:3C:4D:5E"
            }
        }
    )

class DeviceRegistryUpdateRequest(BaseModel):
    """更新设备注册请求模式"""
    device_type: Optional[Literal['smart_watch', 'health_monitor', 'location_tracker', 'other']] = Field(
        None,
        description="新设备类型",
        examples=["health_monitor"]
    )
    is_active: Optional[bool] = Field(
        None,
        description="更新激活状态"
    )

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "device_type": "health_monitor",
                "is_active": False
            }
        }
    )

class DeviceRegistryResponse(DeviceRegistryBase):
    """设备注册响应模式"""
    id: int = Field(..., description="设备ID", examples=[1])
    uuid: bytes | str = Field(..., description="设备UUID", examples=["123e4567-e89b-12d3-a456-426614174000"])
    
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
                "device_type": "smart_watch",
                "mac_address": "00:1A:2B:3C:4D:5E",
                "is_active": True,
                "registered_at": "2023-01-01T00:00:00"
            }
        }
    )

__all__ = [
    'DeviceRegistryBase',
    'DeviceRegistryCreateRequest',
    'DeviceRegistryUpdateRequest',
    'DeviceRegistryResponse',
]
