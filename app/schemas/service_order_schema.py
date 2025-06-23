"""使用 Pydantic V2 定义服务订单模式"""
from pydantic import BaseModel, Field, ConfigDict, field_validator
from datetime import datetime
from typing import Optional
from uuid import UUID

class ServiceOrderBase(BaseModel):
    """服务订单基础模式"""
    id: Optional[int] = Field(
        None,
        description="订单ID(自动生成)",
        examples=[1],
        exclude=True
    )
    uuid: Optional[bytes] = Field(
        None,
        description="订单UUID(自动生成)",
        examples=["123e4567-e89b-12d3-a456-426614174000"],
        exclude=True
    )
    customer_id: int = Field(
        ...,
        gt=0,
        description="客户ID(关联users.id)",
        examples=[1]
    )
    companion_id: int = Field(
        ...,
        gt=0,
        description="陪伴者ID(关联companions.id)",
        examples=[2]
    )
    service_type_id: int = Field(
        ...,
        gt=0,
        description="服务类型ID(关联service_types.id)",
        examples=[1]
    )
    order_status_id: int = Field(
        ...,
        gt=0,
        description="订单状态ID(关联order_statuses.id)",
        examples=[1]
    )
    scheduled_time: datetime = Field(
        ...,
        description="预定时间"
    )
    duration_minutes: int = Field(
        ...,
        ge=30,
        le=480,
        description="服务时长(分钟,30-480)",
        examples=[60]
    )
    address: str = Field(
        ...,
        max_length=255,
        description="服务地址",
        examples=["北京市朝阳区XX街道123号"]
    )

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "customer_id": 1,
                "companion_id": 2,
                "service_type_id": 1,
                "order_status_id": 1,
                "scheduled_time": "2023-01-01T10:00:00",
                "duration_minutes": 60,
                "address": "北京市朝阳区XX街道123号"
            }
        }
    )

class ServiceOrderCreateRequest(BaseModel):
    """创建服务订单请求模式"""
    customer_id: int = Field(
        ...,
        gt=0,
        description="客户ID(关联users.id)",
        examples=[1]
    )
    companion_id: int = Field(
        ...,
        gt=0,
        description="陪伴者ID(关联companions.id)",
        examples=[2]
    )
    service_type_id: int = Field(
        ...,
        gt=0,
        description="服务类型ID(关联service_types.id)",
        examples=[1]
    )
    order_status_id: int = Field(
        ...,
        gt=0,
        description="订单状态ID(关联order_statuses.id)",
        examples=[1]
    )
    scheduled_time: datetime = Field(
        ...,
        description="预定时间"
    )
    duration_minutes: int = Field(
        ...,
        ge=30,
        le=480,
        description="服务时长(分钟,30-480)",
        examples=[60]
    )
    address: str = Field(
        ...,
        max_length=255,
        description="服务地址",
        examples=["北京市朝阳区XX街道123号"]
    )

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "customer_id": 1,
                "companion_id": 2,
                "service_type_id": 1,
                "order_status_id": 1,
                "scheduled_time": "2023-01-01T10:00:00",
                "duration_minutes": 60,
                "address": "北京市朝阳区XX街道123号"
            }
        }
    )

class ServiceOrderUpdateRequest(BaseModel):
    """更新服务订单请求模式"""
    customer_id: Optional[int] = Field(
        None,
        gt=0,
        description="新客户ID(关联users.id)",
        examples=[1]
    )
    companion_id: Optional[int] = Field(
        None,
        gt=0,
        description="新陪伴者ID(关联companions.id)",
        examples=[3]
    )
    service_type_id: Optional[int] = Field(
        None,
        gt=0,
        description="新服务类型ID(关联service_types.id)",
        examples=[2]
    )
    order_status_id: Optional[int] = Field(
        None,
        gt=0,
        description="新订单状态ID(关联order_statuses.id)",
        examples=[2]
    )
    scheduled_time: Optional[datetime] = Field(
        None,
        description="新预定时间"
    )
    duration_minutes: Optional[int] = Field(
        None,
        ge=30,
        le=480,
        description="新服务时长(分钟,30-480)",
        examples=[90]
    )
    address: Optional[str] = Field(
        None,
        max_length=255,
        description="新服务地址",
        examples=["北京市海淀区XX街道456号"]
    )

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "customer_id": 1,
                "companion_id": 3,
                "service_type_id": 2,
                "order_status_id": 2,
                "scheduled_time": "2023-01-02T10:00:00",
                "duration_minutes": 90,
                "address": "北京市海淀区XX街道456号"
            }
        }
    )

class ServiceOrderResponse(ServiceOrderBase):
    """服务订单响应模式"""
    id: int = Field(..., description="订单ID", examples=[1])
    uuid: bytes | str = Field(..., description="订单UUID", examples=["123e4567-e89b-12d3-a456-426614174000"])
    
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
                "customer_id": 1,
                "companion_id": 2,
                "service_type_id": 1,
                "order_status_id": 1,
                "scheduled_time": "2023-01-01T10:00:00",
                "duration_minutes": 60,
                "address": "北京市朝阳区XX街道123号"
            }
        }
    )

__all__ = [
    'ServiceOrderBase',
    'ServiceOrderCreateRequest',
    'ServiceOrderUpdateRequest',
    'ServiceOrderResponse',
]
