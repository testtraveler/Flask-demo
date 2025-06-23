"""使用 Pydantic V2 定义订单状态模式"""
from datetime import datetime
from pydantic import BaseModel, Field, field_validator, ConfigDict
from typing import Optional, Literal
from uuid import UUID
from ..utils import validate_service_order_status

class OrderStatusBase(BaseModel):
    """订单状态基础模式"""
    id: Optional[int] = Field(
        None,
        description="状态ID(自动生成)",
        examples=[1],
        exclude=True
    )
    uuid: Optional[bytes] = Field(
        None,
        description="状态UUID(自动生成)",
        examples=["123e4567-e89b-12d3-a456-426614174000"],
        exclude=True
    )
    status: Literal['pending', 'matched', 'in_progress', 'unpaid', 'completed', 'cancelled', 'failed'] = Field(
        ...,
        description="订单状态(pending/matched/in_progress/unpaid/completed/cancelled/failed)",
        examples=["pending"]
    )

    @field_validator("status")
    def validate_status(cls, v):
        """验证订单状态是否有效"""
        if not validate_service_order_status(v):
            raise ValueError("无效的订单状态")
        return v
    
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

class OrderStatusCreateRequest(BaseModel):
    """创建订单状态请求模式"""
    status: Literal['pending', 'matched', 'in_progress', 'unpaid', 'completed', 'cancelled', 'failed'] = Field(
        ...,
        description="订单状态",
        examples=["pending"]
    )

    @field_validator("status")
    def validate_status_create(cls, v):
        """验证订单状态"""
        return OrderStatusBase.validate_status(v)

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "status": "pending"
            }
        }
    )

class OrderStatusUpdateRequest(BaseModel):
    """更新订单状态请求模式"""
    status: Literal['pending', 'matched', 'in_progress', 'unpaid', 'completed', 'cancelled', 'failed'] = Field(
        ...,
        description="新订单状态",
        examples=["completed"]
    )

    @field_validator("status")
    def validate_status_update(cls, v):
        """验证订单状态"""
        return OrderStatusBase.validate_status(v)

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "status": "completed"
            }
        }
    )

class OrderStatusResponse(OrderStatusBase):
    """订单状态响应模式"""
    id: int = Field(..., description="状态ID", examples=[1])
    uuid: bytes | str = Field(..., description="状态UUID", examples=["123e4567-e89b-12d3-a456-426614174000"])
    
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
                "status": "pending"
            }
        }
    )

__all__ = [
    "OrderStatusBase",
    "OrderStatusCreateRequest",
    "OrderStatusUpdateRequest",
    "OrderStatusResponse",
]
