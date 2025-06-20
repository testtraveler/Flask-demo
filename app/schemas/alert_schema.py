"""Alert Schema definitions using Pydantic V2"""
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict, field_validator
from uuid import UUID
from typing import Optional

class AlertBase(BaseModel):
    """Base schema for Alert"""
    id: Optional[int] = Field(
        None,
        description="告警ID(自动生成)",
        examples=[1],
        exclude=True
    )
    uuid: Optional[UUID] = Field(
        None,
        description="告警UUID(自动生成)",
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
        description="关联订单ID",
        examples=[1]
    )
    alert_type: str = Field(
        ...,
        min_length=2,
        max_length=20,
        description="告警类型",
        examples=["emergency", "warning", "info", "system"]
    )
    message: str = Field(
        ...,
        max_length=255,
        description="告警消息",
        examples=["用户触发紧急告警"]
    )
    severity: int = Field(
        default=1,
        ge=1,
        le=5,
        description="严重程度(1-5)",
        examples=[3]
    )
    triggered_at: Optional[datetime] = Field(
        None,
        description="触发时间(自动生成)",
        exclude=True
    )
    resolved_at: Optional[datetime] = Field(
        None,
        description="解决时间"
    )

    @field_validator('alert_type')
    def validate_alert_type(cls, v):
        allowed_types = ["emergency", "warning", "info", "system"]
        if v not in allowed_types:
            raise ValueError(f'Invalid alert type. Allowed types: {allowed_types}')
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "user_id": 1,
                "order_id": 1,
                "alert_type": "emergency",
                "message": "用户触发紧急告警",
                "severity": 3,
                "triggered_at": "2023-01-01T00:00:00",
                "resolved_at": None
            }
        }
    )

class AlertCreate(BaseModel):
    """Request schema for creating an Alert"""
    user_id: int = Field(
        ...,
        gt=0,
        description="关联用户ID",
        examples=[1]
    )
    order_id: Optional[int] = Field(
        None,
        gt=0,
        description="关联订单ID",
        examples=[1]
    )
    alert_type: str = Field(
        ...,
        min_length=2,
        max_length=20,
        description="告警类型",
        examples=["emergency", "warning", "info", "system"]
    )
    message: str = Field(
        ...,
        max_length=255,
        description="告警消息",
        examples=["用户触发紧急告警"]
    )
    severity: int = Field(
        default=1,
        ge=1,
        le=5,
        description="严重程度(1-5)",
        examples=[3]
    )

    @field_validator('alert_type')
    def validate_alert_type(cls, v):
        allowed_types = ["emergency", "warning", "info", "system"]
        if v not in allowed_types:
            raise ValueError(f'Invalid alert type. Allowed types: {allowed_types}')
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "user_id": 1,
                "order_id": 1,
                "alert_type": "emergency",
                "message": "用户触发紧急告警",
                "severity": 3
            }
        }
    )

class AlertRead(AlertBase):
    """Response schema for reading an Alert"""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "id": 1,
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "user_id": 1,
                "order_id": 1,
                "alert_type": "emergency",
                "message": "用户触发紧急告警",
                "severity": 3,
                "triggered_at": "2023-01-01T00:00:00",
                "resolved_at": None
            }
        }
    )

class AlertUpdate(BaseModel):
    """Request schema for updating an Alert"""
    resolved_at: Optional[datetime] = Field(
        None,
        description="解决时间"
    )
    message: Optional[str] = Field(
        None,
        max_length=255,
        description="更新告警消息"
    )
    severity: Optional[int] = Field(
        None,
        ge=1,
        le=5,
        description="更新严重程度"
    )
    alert_type: Optional[str] = Field(
        None,
        min_length=2,
        max_length=20,
        description="更新告警类型"
    )

    @field_validator('alert_type')
    def validate_alert_type(cls, v):
        if v is not None:
            allowed_types = ["emergency", "warning", "info", "system"]
            if v not in allowed_types:
                raise ValueError(f'Invalid alert type. Allowed types: {allowed_types}')
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "resolved_at": "2023-01-02T00:00:00",
                "message": "告警已处理",
                "severity": 1,
                "alert_type": "info"
            }
        }
    )

class AlertDelete(BaseModel):
    """Request schema for deleting an Alert"""
    alert_id: int = Field(
        ...,
        gt=0,
        description="要删除的告警ID",
        examples=[1]
    )
    
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "alert_id": 1
            }
        }
    )

class AlertResponse(BaseModel):
    """Response schema for Alert operations"""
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
        description="告警UUID"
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
                "message": "告警更新成功",
                "data": {
                    "id": 1,
                    "resolved_at": "2023-01-02T00:00:00"
                },
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "timestamp": "2023-01-01T00:00:00"
            }
        }
    )
