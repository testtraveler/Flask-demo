"""使用 Pydantic V2 定义健康指标模式"""
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import Optional
from uuid import UUID
from ..utils.validation import (
    validate_heart_rate,
    validate_systolic_pressure,
    validate_diastolic_pressure
)

class HealthMetricBase(BaseModel):
    """健康指标基础模式"""
    id: Optional[int] = Field(
        None,
        description="健康指标ID(自动生成)",
        examples=[1],
        exclude=True
    )
    uuid: Optional[bytes] = Field(
        None,
        description="健康指标UUID(自动生成)",
        examples=["123e4567-e89b-12d3-a456-426614174000"],
        exclude=True
    )
    user_id: int = Field(
        ...,
        gt=0,
        description="关联用户ID(关联users.id)",
        examples=[1]
    )
    device_id: int = Field(
        ...,
        gt=0,
        description="关联设备ID(关联device_registry.id)",
        examples=[1]
    )
    heart_rate: int = Field(
        ...,
        ge=30,
        le=200,
        description="心率(30-200)",
        examples=[72]
    )
    systolic_pressure: int = Field(
        ...,
        ge=70,
        le=250,
        description="收缩压(70-250)",
        examples=[120]
    )
    diastolic_pressure: int = Field(
        ...,
        ge=40,
        le=150,
        description="舒张压(40-150)",
        examples=[80]
    )
    fall_detected: bool = Field(
        default=False,
        description="是否检测到跌倒"
    )

    @field_validator('heart_rate')
    def validate_hr(cls, v):
        """验证心率值是否有效"""
        if not validate_heart_rate(v):
            raise ValueError('心率必须在30-200之间')
        return v
    
    @field_validator('systolic_pressure')
    def validate_sp(cls, v):
        """验证收缩压值是否有效"""
        if not validate_systolic_pressure(v):
            raise ValueError('收缩压必须在70-250之间')
        return v

    @field_validator('diastolic_pressure')
    def validate_dp(cls, v):
        """验证舒张压值是否有效"""
        if not validate_diastolic_pressure(v):
            raise ValueError('舒张压必须在40-150之间')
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
                "systolic_pressure": 120,
                "diastolic_pressure": 80,
                "fall_detected": False
            }
        }
    )

class HealthMetricCreateRequest(BaseModel):
    """创建健康指标请求模式"""
    user_id: int = Field(
        ...,
        gt=0,
        description="关联用户ID(关联users.id)",
        examples=[1]
    )
    device_id: int = Field(
        ...,
        gt=0,
        description="关联设备ID(关联device_registry.id)",
        examples=[1]
    )
    heart_rate: int = Field(
        ...,
        ge=30,
        le=200,
        description="心率(30-200)",
        examples=[72]
    )
    systolic_pressure: int = Field(
        ...,
        ge=70,
        le=250,
        description="收缩压(70-250)",
        examples=[120]
    )
    diastolic_pressure: int = Field(
        ...,
        ge=40,
        le=150,
        description="舒张压(40-150)",
        examples=[80]
    )
    fall_detected: bool = Field(
        default=False,
        description="是否检测到跌倒"
    )

    @field_validator('heart_rate')
    def validate_hr(cls, v):
        """验证心率值"""
        return HealthMetricBase.validate_hr(v)
    
    @field_validator('systolic_pressure')
    def validate_sp(cls, v):
        """验证收缩压值"""
        return HealthMetricBase.validate_sp(v)

    @field_validator('diastolic_pressure')
    def validate_dp(cls, v):
        """验证舒张压值"""
        return HealthMetricBase.validate_dp(v)

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "user_id": 1,
                "device_id": 1,
                "heart_rate": 72,
                "systolic_pressure": 120,
                "diastolic_pressure": 80,
                "fall_detected": False
            }
        }
    )

class HealthMetricUpdateRequest(BaseModel):
    """更新健康指标请求模式"""
    heart_rate: Optional[int] = Field(
        None,
        ge=30,
        le=200,
        description="新心率",
        examples=[75]
    )
    systolic_pressure: Optional[int] = Field(
        None,
        ge=70,
        le=250,
        description="新收缩压",
        examples=[125]
    )
    diastolic_pressure: Optional[int] = Field(
        None,
        ge=40,
        le=150,
        description="新舒张压",
        examples=[85]
    )
    fall_detected: Optional[bool] = Field(
        None,
        description="更新跌倒检测状态"
    )

    @field_validator('heart_rate')
    def validate_hr(cls, v):
        """验证心率值"""
        if v is not None:
            return HealthMetricBase.validate_hr(v)
        return v
    
    @field_validator('systolic_pressure')
    def validate_sp(cls, v):
        """验证收缩压值"""
        if v is not None:
            return HealthMetricBase.validate_sp(v)
        return v

    @field_validator('diastolic_pressure')
    def validate_dp(cls, v):
        """验证舒张压值"""
        if v is not None:
            return HealthMetricBase.validate_dp(v)
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "heart_rate": 75,
                "systolic_pressure": 125,
                "diastolic_pressure": 85,
                "fall_detected": True
            }
        }
    )

class HealthMetricResponse(HealthMetricBase):
    """健康指标响应模式"""
    id: int = Field(..., description="健康指标ID", examples=[1])
    uuid: bytes | str = Field(..., description="健康指标UUID", examples=["123e4567-e89b-12d3-a456-426614174000"])
    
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
                "device_id": 1,
                "heart_rate": 72,
                "systolic_pressure": 120,
                "diastolic_pressure": 80,
                "fall_detected": False
            }
        }
    )



__all__ = [
    'HealthMetricBase',
    'HealthMetricCreateRequest',
    'HealthMetricUpdateRequest',
    'HealthMetricResponse',
]
