"""使用 Pydantic V2 定义反馈模式"""
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import Optional
from uuid import UUID
from ..utils import validate_feedback_rating

class FeedbackBase(BaseModel):
    """反馈基础模式"""
    id: Optional[int] = Field(
        None,
        description="反馈ID(自动生成)",
        examples=[1],
        exclude=True
    )
    uuid: Optional[bytes] = Field(
        None,
        description="反馈UUID(自动生成)",
        examples=["123e4567-e89b-12d3-a456-426614174000"],
        exclude=True
    )
    user_id: int = Field(
        ...,
        gt=0,
        description="用户ID(关联users.id)",
        examples=[1]
    )
    companion_id: int = Field(
        ...,
        gt=0,
        description="陪伴者ID(关联companions.id)",
        examples=[1]
    )
    order_id: int = Field(
        ...,
        gt=0,
        description="服务订单ID(关联service_orders.id)",
        examples=[1]
    )
    rating: int = Field(
        ...,
        ge=1,
        le=5,
        description="评分(1-5)",
        examples=[5]
    )
    comment: str = Field(
        ...,
        description="评论内容",
        examples=["服务非常好"]
    )

    @field_validator('rating')
    def validate_rating(cls, v):
        """验证评分是否有效"""
        if not validate_feedback_rating(v):
            raise ValueError("评分必须在1-5之间")
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "user_id": 1,
                "companion_id": 1,
                "order_id": 1,
                "rating": 5,
                "comment": "服务非常好"
            }
        }
    )

class FeedbackCreateRequest(BaseModel):
    """创建反馈请求模式"""
    user_id: int = Field(
        ...,
        gt=0,
        description="用户ID(关联users.id)",
        examples=[1]
    )
    companion_id: int = Field(
        ...,
        gt=0,
        description="陪伴者ID(关联companions.id)",
        examples=[1]
    )
    order_id: int = Field(
        ...,
        gt=0,
        description="服务订单ID(关联service_orders.id)",
        examples=[1]
    )
    rating: int = Field(
        ...,
        ge=1,
        le=5,
        description="评分(1-5)",
        examples=[5]
    )
    comment: str = Field(
        ...,
        description="评论内容",
        examples=["服务非常好"]
    )

    @field_validator('rating')
    def validate_rating(cls, v):
        """验证评分"""
        return FeedbackBase.validate_rating(v)

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "user_id": 1,
                "companion_id": 1,
                "order_id": 1,
                "rating": 5,
                "comment": "服务非常好"
            }
        }
    )


class FeedbackUpdateRequest(BaseModel):
    """更新反馈请求模式"""
    rating: Optional[int] = Field(
        None,
        ge=1,
        le=5,
        description="新评分",
        examples=[4]
    )
    comment: Optional[str] = Field(
        None,
        description="新评论",
        examples=["服务有所改善"]
    )

    @field_validator('rating')
    def validate_rating(cls, v):
        """验证评分"""
        if v is not None:
            return FeedbackBase.validate_rating(v)
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "rating": 4,
                "comment": "服务有所改善"
            }
        }
    )

class FeedbackResponse(FeedbackBase):
    """反馈响应模式"""
    id: int = Field(..., description="反馈ID", examples=[1])
    uuid: bytes | str = Field(..., description="反馈UUID", examples=["123e4567-e89b-12d3-a456-426614174000"])
    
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
                "companion_id": 1,
                "order_id": 1,
                "rating": 5,
                "comment": "服务非常好"
            }
        }
    )


__all__ = [
    "FeedbackBase",
    "FeedbackCreateRequest",
    "FeedbackUpdateRequest",
    "FeedbackResponse",
]
