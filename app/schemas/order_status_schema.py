"""OrderStatus Schema definitions using Pydantic V2"""
from datetime import datetime
from pydantic import BaseModel, Field, field_validator, ConfigDict
from uuid import UUID
from typing import Optional
from enum import Enum
from ..utils.validation import validate_order_status

class OrderStatusEnum(str, Enum):
    """订单状态枚举"""
    PENDING = "pending"
    MATCHED = "matched"
    IN_PROGRESS = "in_progress"
    COMPLETED = "completed"
    CANCELLED = "cancelled"
    FAILED = "failed"

class OrderStatusBase(BaseModel):
    """Base schema for OrderStatus"""
    id: Optional[int] = Field(
        None,
        description="状态ID(自动生成)",
        examples=[1],
        exclude=True
    )
    uuid: Optional[UUID] = Field(
        None,
        description="状态UUID(自动生成)",
        examples=["123e4567-e89b-12d3-a456-426614174000"],
        exclude=True
    )
    status: OrderStatusEnum = Field(
        ...,
        description="订单状态",
        examples=["pending"]
    )

    @field_validator("status")
    def validate_status(cls, value):
        if not validate_order_status(value):
            raise ValueError("Invalid order status")
    
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "status": "pending"
            }
        }
    )
    

class OrderStatusCreate(BaseModel):
    """Request schema for creating a OrderStatus"""
    status: OrderStatusEnum = Field(
        ...,
        description="订单状态",
        examples=["pending"]
    )
    order_id: int = Field(
        ...,
        gt=0,
        description="关联的订单ID",
        examples=[1]
    )

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "status": "pending",
                "order_id": 1
            }
        }
    )

class OrderStatusRead(OrderStatusBase):
    """Response schema for reading a OrderStatus"""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "id": 1,
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "status": "pending"
            }
        }
    )

class OrderStatusUpdate(BaseModel):
    """Request schema for updating a OrderStatus"""
    status: OrderStatusEnum = Field(
        ...,
        description="新订单状态",
        examples=["completed"]
    )

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "status": "completed"
            }
        }
    )

class OrderStatusDelete(BaseModel):
    """Request schema for deleting a OrderStatus"""
    status_id: int = Field(
        ...,
        gt=0,
        description="要删除的状态ID",
        examples=[1]
    )
    
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "status_id": 1
            }
        }
    )

class OrderStatusResponse(BaseModel):
    """Response schema for OrderStatus operations"""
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
        description="状态UUID"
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
                "message": "状态更新成功",
                "data": {
                    "id": 1,
                    "status": "completed"
                },
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "timestamp": "2023-01-01T00:00:00"
            }
        }
    )
