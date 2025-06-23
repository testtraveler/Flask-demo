"""使用 Pydantic V2 定义告警模式"""
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import Optional, Literal
from uuid import UUID
from ..utils import validate_alert_type, validate_severity

class AlertBase(BaseModel):
    """告警基础模式"""
    id: Optional[int] = Field(
        None,
        description="告警ID(自动生成)",
        examples=[1],
        exclude=True
    )
    uuid: Optional[bytes] = Field(
        None,
        description="告警UUID(自动生成)",
        examples=["123e4567-e89b-12d3-a456-426614174000"],
        exclude=True
    )
    user_id: int = Field(
        ...,
        gt=0,
        description="用户ID(关联users.id)",
        examples=[1]
    )
    service_order_id: Optional[int] = Field(
        None,
        gt=0,
        description="订单ID(关联service_orders.id)",
        examples=[1]
    )
    alert_type: Literal['System', 'Service', 'Billing', 'Security'] = Field(
        ...,
        description="告警类型(System/Service/Billing/Security)",
        examples=["System"]
    )
    message: str = Field(
        ...,
        max_length=512,
        description="告警信息",
        examples=["系统检测到异常行为"]
    )
    severity: Literal['Low', 'Medium', 'High', 'Critical'] = Field(
        default='Medium',
        description="严重程度(Low/Medium/High/Critical)",
        examples=["Medium"]
    )
    triggered_at: datetime = Field(
        default_factory=datetime.now,
        description="触发时间"
    )
    resolved_at: Optional[datetime] = Field(
        None,
        description="解决时间"
    )

    @field_validator('alert_type')
    def validate_alert_type(cls, v):
        """验证告警类型是否有效"""
        if not validate_alert_type(v):
            raise ValueError("无效的告警类型")
        return v

    @field_validator('severity')
    def validate_severity(cls, v):
        """验证严重程度是否有效"""
        if not validate_severity(v):
            raise ValueError("无效的严重程度")
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "user_id": 1,
                "service_order_id": 1,
                "alert_type": "System",
                "message": "系统检测到异常行为",
                "severity": "Medium",
                "triggered_at": "2023-01-01T00:00:00",
                "resolved_at": None
            }
        }
    )

class AlertCreateRequest(BaseModel):
    """创建告警请求模式"""
    user_id: int = Field(
        ...,
        gt=0,
        description="用户ID(关联users.id)",
        examples=[1]
    )
    service_order_id: Optional[int] = Field(
        None,
        gt=0,
        description="订单ID(关联service_orders.id)",
        examples=[1]
    )
    alert_type: Literal['System', 'Service', 'Billing', 'Security'] = Field(
        ...,
        description="告警类型(System/Service/Billing/Security)",
        examples=["System"]
    )
    message: str = Field(
        ...,
        max_length=512,
        description="告警信息",
        examples=["系统检测到异常行为"]
    )
    severity: Literal['Low', 'Medium', 'High', 'Critical'] = Field(
        default='Medium',
        description="严重程度(Low/Medium/High/Critical)",
        examples=["Medium"]
    )
    triggered_at: Optional[datetime] = Field(
        None,
        description="触发时间(可选，默认为当前时间)"
    )

    @field_validator('alert_type')
    def validate_alert_type(cls, v):
        """验证告警类型"""
        return AlertBase.validate_alert_type(v)

    @field_validator('severity')
    def validate_severity(cls, v):
        """验证严重程度"""
        return AlertBase.validate_severity(v)

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "user_id": 1,
                "service_order_id": 1,
                "alert_type": "System",
                "message": "系统检测到异常行为",
                "severity": "Medium"
            }
        }
    )

class AlertUpdateRequest(BaseModel):
    """更新告警请求模式"""
    resolved_at: Optional[datetime] = Field(
        None,
        description="解决时间"
    )
    message: Optional[str] = Field(
        None,
        max_length=512,
        description="更新告警信息"
    )
    severity: Optional[Literal['Low', 'Medium', 'High', 'Critical']] = Field(
        None,
        description="更新严重程度"
    )
    alert_type: Optional[Literal['System', 'Service', 'Billing', 'Security']] = Field(
        None,
        description="更新告警类型"
    )

    @field_validator('alert_type')
    def validate_alert_type(cls, v):
        """验证告警类型"""
        if v is not None:
            return AlertBase.validate_alert_type(v)
        return v

    @field_validator('severity')
    def validate_severity(cls, v):
        """验证严重程度"""
        if v is not None:
            return AlertBase.validate_severity(v)
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "resolved_at": "2023-01-02T00:00:00",
                "message": "问题已解决",
                "severity": "Low",
                "alert_type": "System"
            }
        }
    )

class AlertResponse(AlertBase):
    """告警响应模式"""
    id: int = Field(..., description="告警ID", examples=[1])
    uuid: str = Field(..., description="告警UUID", examples=["123e4567-e89b-12d3-a456-426614174000"])
    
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
                "service_order_id": 1,
                "alert_type": "System",
                "message": "系统检测到异常行为",
                "severity": "Medium",
                "triggered_at": "2023-01-01T00:00:00",
                "resolved_at": None
            }
        }
    )

__all__ = [
    "AlertBase",
    "AlertCreateRequest",
    "AlertUpdateRequest",
    "AlertResponse",
]
