"""CompanionSkill Schema definitions using Pydantic V2"""
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict, field_validator
from uuid import UUID
from typing import Optional
from ..utils.validation import validate_proficiency_level

class CompanionSkillBase(BaseModel):
    """Base schema for CompanionSkill"""
    id: Optional[int] = Field(
        None,
        description="关联陪伴者ID",
        examples=[1],
        exclude=True
    )
    uuid: Optional[UUID] = Field(
        None,
        description="技能UUID(自动生成)",
        examples=["123e4567-e89b-12d3-a456-426614174000"],
        exclude=True
    )
    companion_id: Optional[int] = Field(
        None,
        gt=0,
        description="关联陪伴者ID",
        examples=[1],
        exclude=True
    )
    service_type_id: int = Field(
        ...,
        gt=0,
        description="关联服务类型ID",
        examples=[1]
    )
    proficiency_level: int = Field(
        default=1,
        ge=1,
        le=5,
        description="熟练程度(1-5)",
        examples=[3]
    )

    @field_validator('proficiency_level')
    def validate_level(cls, v):
        if not validate_proficiency_level(v):
            raise ValueError('Proficiency level must be between 1 and 5')
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "companion_id": 1,
                "service_type_id": 1,
                "proficiency_level": 3
            }
        }
    )

class CompanionSkillCreate(BaseModel):
    """Request schema for creating a CompanionSkill"""
    companion_id: int = Field(
        ...,
        gt=0,
        description="关联陪伴者ID",
        examples=[1]
    )
    service_type_id: int = Field(
        ...,
        gt=0,
        description="关联服务类型ID",
        examples=[1]
    )
    proficiency_level: int = Field(
        default=1,
        ge=1,
        le=5,
        description="熟练程度(1-5)",
        examples=[3]
    )

    @field_validator('proficiency_level')
    def validate_level(cls, v):
        if not validate_proficiency_level(v):
            raise ValueError('Proficiency level must be between 1 and 5')
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "companion_id": 1,
                "service_type_id": 1,
                "proficiency_level": 3
            }
        }
    )

class CompanionSkillRead(CompanionSkillBase):
    """Response schema for reading a CompanionSkill"""
    model_config = ConfigDict(
        json_schema_extra={
            "example": {
                "id": 1,
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "companion_id": 1,
                "service_type_id": 1,
                "proficiency_level": 3
            }
        }
    )

class CompanionSkillUpdate(BaseModel):
    """Request schema for updating a CompanionSkill"""
    proficiency_level: Optional[int] = Field(
        None,
        ge=1,
        le=5,
        description="新熟练程度(1-5)",
        examples=[4]
    )

    @field_validator('proficiency_level')
    def validate_level(cls, v):
        if v is not None and not validate_proficiency_level(v):
            raise ValueError('Proficiency level must be between 1 and 5')
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "proficiency_level": 4
            }
        }
    )

class CompanionSkillDelete(BaseModel):
    """Request schema for deleting a CompanionSkill"""
    companion_id: int = Field(
        ...,
        gt=0,
        description="关联陪伴者ID",
        examples=[1]
    )
    service_type_id: int = Field(
        ...,
        gt=0,
        description="关联服务类型ID",
        examples=[1]
    )

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "companion_id": 1,
                "service_type_id": 1
            }
        }
    )

class CompanionSkillResponse(BaseModel):
    """Response schema for CompanionSkill operations"""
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
        description="技能UUID"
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
                "message": "技能更新成功",
                "data": {
                    "companion_id": 1,
                    "service_type_id": 1,
                    "proficiency_level": 4
                },
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "timestamp": "2023-01-01T00:00:00"
            }
        }
    )
