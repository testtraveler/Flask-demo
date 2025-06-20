"""使用 Pydantic V2 定义健康指标模式"""
from datetime import datetime
from pydantic import BaseModel, Field, field_validator, ConfigDict
from typing import Optional
from ..utils.validation import validate_heart_rate, validate_blood_pressure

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
    recorded_at: Optional[datetime] = Field(
        None,
        description="记录时间(自动生成)",
        exclude=True
    )

    @field_validator('heart_rate')
    def validate_hr(cls, v):
        if not validate_heart_rate(v):
            raise ValueError('心率必须在30-200之间')
        return v

    @field_validator('systolic_pressure', 'diastolic_pressure')
    def validate_bp(cls, v):
        if not validate_blood_pressure(v):
            raise ValueError('血压值超出合理范围')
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
                "fall_detected": False,
                "recorded_at": "2023-01-01T00:00:00"
            }
        }
    )

class HealthMetricCreate(BaseModel):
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
        if not validate_heart_rate(v):
            raise ValueError('心率必须在30-200之间')
        return v

    @field_validator('systolic_pressure', 'diastolic_pressure')
    def validate_bp(cls, v):
        if not validate_blood_pressure(v):
            raise ValueError('血压值超出合理范围')
        return v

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

class HealthMetricRead(HealthMetricBase):
    """读取健康指标响应模式"""
    uuid: Optional[str] = Field(
        None,
        description="健康指标UUID字符串",
        examples=["123e4567-e89b-12d3-a456-426614174000"]
    )

    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "id": 1,
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "user_id": 1,
                "device_id": 1,
                "heart_rate": 72,
                "systolic_pressure": 120,
                "diastolic_pressure": 80,
                "fall_detected": False,
                "recorded_at": "2023-01-01T00:00:00"
            }
        }
    )

class HealthMetricUpdate(BaseModel):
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
        if v is not None and not validate_heart_rate(v):
            raise ValueError('心率必须在30-200之间')
        return v

    @field_validator('systolic_pressure', 'diastolic_pressure')
    def validate_bp(cls, v):
        if v is not None and not validate_blood_pressure(v):
            raise ValueError('血压值超出合理范围')
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "heart_rate": 75,
                "systolic_pressure": 125,
                "diastolic_pressure": 85,
                "fall_detected": True
            }
        }
    )

class HealthMetricDelete(BaseModel):
    """删除健康指标请求模式"""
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
    """健康指标操作响应模式"""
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
        description="健康指标UUID字符串",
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
                "message": "健康指标创建成功",
                "data": {
                    "id": 1,
                    "user_id": 1,
                    "heart_rate": 72
                },
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "timestamp": "2023-01-01T00:00:00"
            }
        }
    )

__all__ = [
    'HealthMetricBase',
    'HealthMetricCreate',
    'HealthMetricRead', 
    'HealthMetricUpdate',
    'HealthMetricDelete',
    'HealthMetricResponse'
]