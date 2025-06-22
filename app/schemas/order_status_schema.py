"""使用 Pydantic V2 定义订单状态模式"""
from datetime import datetime
from pydantic import BaseModel, Field, field_validator, ConfigDict
from typing import Optional, Literal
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

class OrderStatusCreate(BaseModel):
    """创建订单状态请求模式"""
    status: Literal['pending', 'matched', 'in_progress', 'unpaid', 'completed', 'cancelled', 'failed'] = Field(
        ...,
        description="订单状态",
        examples=["pending"]
    )

    @field_validator("status")
    def validate_status(cls, v):
        if not validate_service_order_status(v):
            raise ValueError("无效的订单状态")
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "status": "pending"
            }
        }
    )

class OrderStatusRead(OrderStatusBase):
    """读取订单状态响应模式"""
    id: int = Field(..., description="状态ID", examples=[1])
    uuid: bytes | str = Field(..., description="状态UUID", examples=["123e4567-e89b-12d3-a456-426614174000"])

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
                "status": "pending"
            }
        }
    )

class OrderStatusUpdate(BaseModel):
    """更新订单状态请求模式"""
    status: Literal['pending', 'matched', 'in_progress', 'unpaid', 'completed', 'cancelled', 'failed'] = Field(
        ...,
        description="新订单状态",
        examples=["completed"]
    )

    @field_validator("status")
    def validate_status(cls, v):
        if not validate_service_order_status(v):
            raise ValueError("无效的订单状态")
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "status": "completed"
            }
        }
    )

class OrderStatusDelete(BaseModel):
    """删除订单状态请求模式"""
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
    """订单状态操作响应模式"""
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
        description="状态UUID字符串",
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

__all__ = [
    "OrderStatusBase",
    "OrderStatusCreate",
    "OrderStatusRead",
    "OrderStatusUpdate",
    "OrderStatusDelete",
    "OrderStatusResponse"
]