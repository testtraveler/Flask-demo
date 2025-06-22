"""使用 Pydantic V2 定义服务订单模式"""
from datetime import datetime
from pydantic import BaseModel, Field, field_validator, ConfigDict
from typing import Optional
from ..utils.validation import validate_service_order_time
from ..utils import mysql_timestamp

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
    created_at: Optional[datetime] = Field(
        None,
        description="创建时间(自动生成)",
        exclude=True
    )
    completed_at: Optional[datetime] = Field(
        None,
        description="完成时间",
        exclude=True
    )

    @field_validator('scheduled_time')
    def validate_future_time(cls, v):
        if not validate_service_order_time(mysql_timestamp(), v):
            raise ValueError(f'预定时间必须晚于当前时间, current_time: {mysql_timestamp()}, scheduled_time: {v}')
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
                "address": "北京市朝阳区XX街道123号",
                "created_at": "2023-01-01T00:00:00",
                "completed_at": None
            }
        }
    )

class ServiceOrderCreate(BaseModel):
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

    @field_validator('scheduled_time')
    def validate_future_time(cls, v):
        if not validate_service_order_time(mysql_timestamp(), v):
            raise ValueError(f'预定时间必须晚于当前时间, current_time: {mysql_timestamp()}, scheduled_time: {v}')
        return v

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

class ServiceOrderRead(ServiceOrderBase):
    """读取服务订单响应模式"""
    id: int = Field(..., description="订单ID", examples=[1])
    uuid: bytes | str = Field(..., description="订单UUID", examples=["123e4567-e89b-12d3-a456-426614174000"])
    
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
                "customer_id": 1,
                "companion_id": 2,
                "service_type_id": 1,
                "order_status_id": 1,
                "scheduled_time": "2023-01-01T10:00:00",
                "duration_minutes": 60,
                "address": "北京市朝阳区XX街道123号",
                "created_at": "2023-01-01T00:00:00",
                "completed_at": None
            }
        }
    )

class ServiceOrderUpdate(BaseModel):
    """更新服务订单请求模式"""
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

    @field_validator('scheduled_time')
    def validate_future_time(cls, v):
        if v is not None and not validate_service_order_time(mysql_timestamp(), v):
            raise ValueError(f'预定时间必须晚于当前时间, current_time: {mysql_timestamp()}, scheduled_time: {v}')
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "companion_id": 3,
                "service_type_id": 2,
                "order_status_id": 2,
                "scheduled_time": "2023-01-02T10:00:00",
                "duration_minutes": 90,
                "address": "北京市海淀区XX街道456号"
            }
        }
    )

class ServiceOrderDelete(BaseModel):
    """删除服务订单请求模式"""
    order_id: int = Field(
        ...,
        gt=0,
        description="要删除的订单ID",
        examples=[1]
    )
    
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "order_id": 1
            }
        }
    )

class ServiceOrderResponse(BaseModel):
    """服务订单操作响应模式"""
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
        description="订单UUID字符串",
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
                "message": "订单创建成功",
                "data": {
                    "id": 1,
                    "customer_id": 1,
                    "companion_id": 2,
                    "scheduled_time": "2023-01-01T10:00:00"
                },
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "timestamp": "2023-01-01T00:00:00"
            }
        }
    )

__all__ = [
    'ServiceOrderBase',
    'ServiceOrderCreate',
    'ServiceOrderRead',
    'ServiceOrderUpdate',
    'ServiceOrderDelete',
    'ServiceOrderResponse'
]