"""DeviceRegistry Schema definitions using Pydantic V2"""
from datetime import datetime
from pydantic import BaseModel, Field, field_validator, ConfigDict
from uuid import UUID
from typing import Optional
from ..utils.validation import validate_mac_address

class DeviceRegistryBase(BaseModel):
    """Base schema for DeviceRegistry"""
    id: Optional[int] = Field(
        None,
        description="设备ID(自动生成)",
        examples=[1],
        exclude=True
    )
    uuid: Optional[UUID] = Field(
        None,
        description="设备UUID(自动生成)",
        examples=["123e4567-e89b-12d3-a456-426614174000"],
        exclude=True
    )
    user_id: int = Field(
        ...,
        gt=0,
        description="关联用户ID",
        examples=[1]
    )
    device_type: str = Field(
        ...,
        min_length=2,
        max_length=20,
        description="设备类型",
        examples=["smart_watch", "health_monitor", "location_tracker"]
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
    registered_at: Optional[datetime] = Field(
        None,
        description="注册时间(自动生成)",
        exclude=True
    )
    last_active: Optional[datetime] = Field(
        None,
        description="最后活跃时间"
    )


    @field_validator('mac_address')
    def validate_mac(cls, v):
        if not validate_mac_address(v):
            raise ValueError('Invalid MAC address format (e.g. 00:1A:2B:3C:4D:5E)')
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
                "registered_at": "2023-01-01T00:00:00",
                "last_active": "2023-01-02T00:00:00"
            }
        }
    )

class DeviceRegistryCreate(BaseModel):
    """Request schema for creating a DeviceRegistry"""
    user_id: int = Field(
        ...,
        gt=0,
        description="关联用户ID",
        examples=[1]
    )
    device_type: str = Field(
        ...,
        min_length=2,
        max_length=20,
        description="设备类型",
        examples=["smart_watch", "health_monitor", "location_tracker"]
    )
    mac_address: str = Field(
        ...,
        min_length=17,
        max_length=17,
        description="MAC地址(格式如: 00:1A:2B:3C:4D:5E)",
        examples=["00:1A:2B:3C:4D:5E"]
    )

    @field_validator('mac_address')
    def validate_mac(cls, v):
        if not validate_mac_address(v):
            raise ValueError('Invalid MAC address format (e.g. 00:1A:2B:3C:4D:5E)')
        return v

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

class DeviceRegistryRead(DeviceRegistryBase):
    """Response schema for reading a DeviceRegistry"""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "id": 1,
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "user_id": 1,
                "device_type": "smart_watch",
                "mac_address": "00:1A:2B:3C:4D:5E",
                "is_active": True,
                "registered_at": "2023-01-01T00:00:00",
                "last_active": "2023-01-02T00:00:00"
            }
        }
    )

class DeviceRegistryUpdate(BaseModel):
    """Request schema for updating a DeviceRegistry"""
    device_type: Optional[str] = Field(
        None,
        min_length=2,
        max_length=20,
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
                "device_type": "health_monitor",
                "is_active": False
            }
        }
    )

class DeviceRegistryDelete(BaseModel):
    """Request schema for deleting a DeviceRegistry"""
    device_id: int = Field(
        ...,
        gt=0,
        description="要删除的设备ID",
        examples=[1]
    )
    
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "device_id": 1
            }
        }
    )

class DeviceRegistryResponse(BaseModel):
    """Response schema for DeviceRegistry operations"""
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
        description="设备UUID"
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
                "message": "设备更新成功",
                "data": {
                    "id": 1,
                    "device_type": "health_monitor"
                },
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "timestamp": "2023-01-01T00:00:00"
            }
        }
    )
