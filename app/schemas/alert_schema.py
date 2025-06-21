"""使用 Pydantic V2 定义告警模式"""
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import Optional, Literal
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
        if not validate_alert_type(v):
            raise ValueError("无效的告警类型")
        return v

    @field_validator('severity')
    def validate_severity(cls, v):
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

class AlertCreate(BaseModel):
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

    @field_validator('alert_type')
    def validate_alert_type(cls, v):
        if not validate_alert_type(v):
            raise ValueError("无效的告警类型")
        return v

    @field_validator('severity')
    def validate_severity(cls, v):
        if not validate_severity(v):
            raise ValueError("无效的严重程度")
        return v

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

class AlertRead(AlertBase):
    """读取告警响应模式"""
    id: int = Field(..., description="告警ID", examples=[1])
    uuid: bytes | str = Field(..., description="告警UUID", examples=["123e4567-e89b-12d3-a456-426614174000"])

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
                "service_order_id": 1,
                "alert_type": "System",
                "message": "系统检测到异常行为",
                "severity": "Medium",
                "triggered_at": "2023-01-01T00:00:00",
                "resolved_at": None
            }
        }
    )

class AlertUpdate(BaseModel):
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
        if v is not None and not validate_alert_type(v):
            raise ValueError("无效的告警类型")
        return v

    @field_validator('severity')
    def validate_severity(cls, v):
        if v is not None and not validate_severity(v):
            raise ValueError("无效的严重程度")
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "resolved_at": "2023-01-02T00:00:00",
                "message": "问题已解决",
                "severity": "Low",
                "alert_type": "System"
            }
        }
    )

class AlertDelete(BaseModel):
    """删除告警请求模式"""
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
    """告警操作响应模式"""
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
        description="告警UUID字符串",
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
                "message": "告警创建成功",
                "data": {
                    "id": 1,
                    "user_id": 1,
                    "alert_type": "System"
                },
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "timestamp": "2023-01-01 0:00:00"
            }
        }
    )

__all__ = [
    "AlertBase",
    "AlertCreate",
    "AlertRead",
    "AlertUpdate",
    "AlertDelete",
    "AlertResponse"
]