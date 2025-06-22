"""使用 Pydantic V2 定义反馈模式"""
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import Optional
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
        description="评论内容"
    )
    created_at: Optional[datetime] = Field(
        None,
        description="创建时间(自动生成)",
        exclude=True
    )

    @field_validator('rating')
    def validate_rating(cls, v):
        if not validate_feedback_rating(v):
            raise ValueError("评分必须在1-5之间")
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "order_id": 1,
                "companion_id": 1,
                "rating": 5,
                "comment": "服务非常好",
                "created_at": "2023-01-01T00:00:00"
            }
        }
    )

class FeedbackCreate(BaseModel):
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
        if not validate_feedback_rating(v):
            raise ValueError("评分必须在1-5之间")
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "order_id": 1,
                "companion_id": 1,
                "rating": 5,
                "comment": "服务非常好"
            }
        }
    )

class FeedbackRead(FeedbackBase):
    """读取反馈响应模式"""
    id: int = Field(..., description="反馈ID", examples=[1])
    uuid: bytes | str = Field(..., description="反馈UUID", examples=["123e4567-e89b-12d3-a456-426614174000"])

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
                "order_id": 1,
                "companion_id": 1,
                "rating": 5,
                "comment": "服务非常好",
                "created_at": "2023-01-01T00:00:00"
            }
        }
    )

class FeedbackUpdate(BaseModel):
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
        if v is not None and not validate_feedback_rating(v):
            raise ValueError("评分必须在1-5之间")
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

class FeedbackDelete(BaseModel):
    """删除反馈请求模式"""
    feedback_id: int = Field(
        ...,
        gt=0,
        description="要删除的反馈ID",
        examples=[1]
    )
    
    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "feedback_id": 1
            }
        }
    )

class FeedbackResponse(BaseModel):
    """反馈操作响应模式"""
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
        description="反馈UUID字符串",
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
                "message": "反馈更新成功",
                "data": {
                    "id": 1,
                    "order_id": 1,
                    "rating": 4
                },
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "timestamp": "2023-01-01T00:00:00"
            }
        }
    )

__all__ = [
    "FeedbackBase",
    "FeedbackCreate",
    "FeedbackRead",
    "FeedbackUpdate",
    "FeedbackDelete",
    "FeedbackResponse"
]