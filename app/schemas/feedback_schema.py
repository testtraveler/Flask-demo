"""Feedback Schema definitions using Pydantic V2"""
from datetime import datetime
from pydantic import BaseModel, Field, field_validator, ConfigDict
from uuid import UUID
from typing import Optional

class FeedbackBase(BaseModel):
    """Base schema for Feedback"""
    id: Optional[int] = Field(
        None,
        description="反馈ID(自动生成)",
        examples=[1],
        exclude=True
    )
    uuid: Optional[UUID] = Field(
        None,
        description="反馈UUID(自动生成)",
        examples=["123e4567-e89b-12d3-a456-426614174000"],
        exclude=True
    )
    order_id: int = Field(
        ...,
        gt=0,
        description="关联订单ID",
        examples=[1]
    )
    companion_id: int = Field(
        ...,
        gt=0,
        description="关联陪护人员ID",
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
        max_length=1000,
        description="评论文本",
        examples=["服务非常好"]
    )
    created_at: Optional[datetime] = Field(
        None,
        description="创建时间(自动生成)",
        exclude=True
    )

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
    """Request schema for creating a Feedback"""
    order_id: int = Field(
        ...,
        gt=0,
        description="关联订单ID",
        examples=[1]
    )
    companion_id: int = Field(
        ...,
        gt=0,
        description="关联陪护人员ID",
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
        max_length=1000,
        description="评论文本",
        examples=["服务非常好"]
    )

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
    """Response schema for reading a Feedback"""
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
    """Request schema for updating a Feedback"""
    rating: Optional[int] = Field(
        None,
        ge=1,
        le=5,
        description="新评分",
        examples=[4]
    )
    comment: Optional[str] = Field(
        None,
        max_length=1000,
        description="新评论",
        examples=["服务有所改善"]
    )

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
    """Request schema for deleting a Feedback"""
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
    """Response schema for Feedback operations"""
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
        description="反馈UUID"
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
                    "rating": 4
                },
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "timestamp": "2023-01-01T00:00:00"
            }
        }
    )
