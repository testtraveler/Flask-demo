"""HealthMetric Schema definitions using Pydantic V2"""
from datetime import datetime
from pydantic import BaseModel, Field, field_validator, ConfigDict
from uuid import UUID
from typing import Optional
from ..utils.validation import validate_heart_rate, validate_blood_pressure

class HealthMetricBase(BaseModel):
    """Base schema for HealthMetric"""
    id: Optional[int] = Field(
        None,
        description="健康指标ID(自动生成)",
        examples=[1],
        exclude=True
    )
    uuid: Optional[UUID] = Field(
        None,
        description="健康指标UUID(自动生成)",
        examples=["123e4567-e89b-12d3-a456-426614174000"],
        exclude=True
    )
    user_id: int = Field(
        ...,
        gt=0,
        description="关联用户ID",
        examples=[1]
    )
    device_id: int = Field(
        ...,
        gt=0,
        description="关联设备ID",
        examples=[1]
    )
    heart_rate: int = Field(
        ...,
        ge=30,
        le=200,
        description="心率(30-200)",
        examples=[72]
    )
    blood_pressure: str = Field(
        ...,
        min_length=5,
        max_length=7,
        description="血压(格式如120/80)",
        examples=["120/80"]
    )
    fall_detected: bool = Field(
        default=False,
        description="是否检测到跌倒"
    )
    recorded_at: Optional[datetime] = Field(
        None,
        description="记录时间(自动生成)",
        exclude=True
    )

    @field_validator('heart_rate')
    def validate_hr(cls, v):
        if not validate_heart_rate(v):
            raise ValueError('Heart rate must be between 30 and 200')
        return v

    @field_validator('blood_pressure')
    def validate_bp(cls, v):
        if not validate_blood_pressure(v):
            raise ValueError('Invalid blood pressure format (e.g. 120/80)')
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "user_id": 1,
                "device_id": 1,
                "heart_rate": 72,
                "blood_pressure": "120/80",
                "fall_detected": False,
                "recorded_at": "2023-01-01T00:00:00"
            }
        }
    )

class HealthMetricCreate(BaseModel):
    """Request schema for creating a HealthMetric"""
    user_id: int = Field(
        ...,
        gt=0,
        description="关联用户ID",
        examples=[1]
    )
    device_id: int = Field(
        ...,
        gt=0,
        description="关联设备ID",
        examples=[1]
    )
    heart_rate: int = Field(
        ...,
        ge=30,
        le=200,
        description="心率(30-200)",
        examples=[72]
    )
    blood_pressure: str = Field(
        ...,
        min_length=5,
        max_length=7,
        description="血压(格式如120/80)",
        examples=["120/80"]
    )
    fall_detected: bool = Field(
        default=False,
        description="是否检测到跌倒"
    )

    @field_validator('heart_rate')
    def validate_hr(cls, v):
        if not validate_heart_rate(v):
            raise ValueError('Heart rate must be between 30 and 200')
        return v

    @field_validator('blood_pressure')
    def validate_bp(cls, v):
        if not validate_blood_pressure(v):
            raise ValueError('Invalid blood pressure format (e.g. 120/80)')
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "user_id": 1,
                "device_id": 1,
                "heart_rate": 72,
                "blood_pressure": "120/80",
                "fall_detected": False
            }
        }
    )

class HealthMetricRead(HealthMetricBase):
    """Response schema for reading a HealthMetric"""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "id": 1,
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "user_id": 1,
                "device_id": 1,
                "heart_rate": 72,
                "blood_pressure": "120/80",
                "fall_detected": False,
                "recorded_at": "2023-01-01T00:00:00"
            }
        }
    )

class HealthMetricUpdate(BaseModel):
    """Request schema for updating a HealthMetric"""
    heart_rate: Optional[int] = Field(
        None,
        ge=30,
        le=200,
        description="新心率",
        examples=[75]
    )
    blood_pressure: Optional[str] = Field(
        None,
        min_length=5,
        max_length=7,
        description="新血压",
        examples=["125/80"]
    )
    fall_detected: Optional[bool] = Field(
        None,
        description="更新跌倒检测状态"
    )

    @field_validator('heart_rate')
    def validate_hr(cls, v):
        if v is not None and not validate_heart_rate(v):
            raise ValueError('Heart rate must be between 30 and 200')
        return v

    @field_validator('blood_pressure')
    def validate_bp(cls, v):
        if v is not None and not validate_blood_pressure(v):
            raise ValueError('Invalid blood pressure format (e.g. 120/80)')
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "heart_rate": 75,
                "blood_pressure": "125/80",
                "fall_detected": True
            }
        }
    )

class HealthMetricDelete(BaseModel):
    """Request schema for deleting a HealthMetric"""
    metric_id: int = Field(
        ...,
        gt=0,
        description="要删除的健康指标ID",
        examples=[1]
    )
    
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "metric_id": 1
            }
        }
    )

class HealthMetricResponse(BaseModel):
    """Response schema for HealthMetric operations"""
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
        description="健康指标UUID"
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
                "message": "健康指标更新成功",
                "data": {
                    "id": 1,
                    "heart_rate": 75,
                    "blood_pressure": "125/80"
                },
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "timestamp": "2023-01-01T00:00:00"
            }
        }
    )
