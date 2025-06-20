"""使用 Pydantic V2 定义陪伴者技能模式"""
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import Optional, Literal
from ..utils import validate_proficiency_level

class CompanionSkillBase(BaseModel):
    """陪伴者技能基础模式"""
    uuid: Optional[bytes] = Field(
        None,
        description="技能UUID(自动生成)",
        examples=["123e4567-e89b-12d3-a456-426614174000"],
        exclude=True
    )
    companion_id: int = Field(
        ...,
        gt=0,
        description="陪伴者ID(关联companions.id)",
        examples=[1]
    )
    service_type_id: int = Field(
        ...,
        gt=0,
        description="服务类型ID(关联service_types.id)",
        examples=[1]
    )
    proficiency_level: Literal['Inexperienced', 'Competent', 'Skilled', 'Advanced', 'Expert'] = Field(
        default='Inexperienced',
        description="熟练度(Inexperienced/Competent/Skilled/Advanced/Expert)",
        examples=["Skilled"]
    )

    @field_validator('proficiency_level')
    def validate_level(cls, v):
        if not validate_proficiency_level(v):
            raise ValueError('无效的熟练度等级')
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "companion_id": 1,
                "service_type_id": 1,
                "proficiency_level": "Skilled"
            }
        }
    )

class CompanionSkillCreate(BaseModel):
    """创建陪伴者技能请求模式"""
    companion_id: int = Field(
        ...,
        gt=0,
        description="陪伴者ID(关联companions.id)",
        examples=[1]
    )
    service_type_id: int = Field(
        ...,
        gt=0,
        description="服务类型ID(关联service_types.id)",
        examples=[1]
    )
    proficiency_level: Literal['Inexperienced', 'Competent', 'Skilled', 'Advanced', 'Expert'] = Field(
        default='Inexperienced',
        description="熟练度(Inexperienced/Competent/Skilled/Advanced/Expert)",
        examples=["Skilled"]
    )

    @field_validator('proficiency_level')
    def validate_level(cls, v):
        if not validate_proficiency_level(v):
            raise ValueError('无效的熟练度等级')
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "companion_id": 1,
                "service_type_id": 1,
                "proficiency_level": "Skilled"
            }
        }
    )

class CompanionSkillRead(CompanionSkillBase):
    """读取陪伴者技能响应模式"""
    uuid: bytes | str = Field(..., description="技能UUID", examples=["123e4567-e89b-12d3-a456-426614174000"])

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
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "companion_id": 1,
                "service_type_id": 1,
                "proficiency_level": "Skilled"
            }
        }
    )

class CompanionSkillUpdate(BaseModel):
    """更新陪伴者技能请求模式"""
    proficiency_level: Optional[Literal['Inexperienced', 'Competent', 'Skilled', 'Advanced', 'Expert']] = Field(
        None,
        description="新熟练度",
        examples=["Advanced"]
    )

    @field_validator('proficiency_level')
    def validate_level(cls, v):
        if v is not None and not validate_proficiency_level(v):
            raise ValueError('无效的熟练度等级')
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "proficiency_level": "Advanced"
            }
        }
    )

class CompanionSkillDelete(BaseModel):
    """删除陪伴者技能请求模式"""
    companion_id: int = Field(
        ...,
        gt=0,
        description="陪伴者ID",
        examples=[1]
    )
    service_type_id: int = Field(
        ...,
        gt=0,
        description="服务类型ID",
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
    """陪伴者技能操作响应模式"""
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
        description="技能UUID字符串",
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
                "message": "技能更新成功",
                "data": {
                    "companion_id": 1,
                    "service_type_id": 1,
                    "proficiency_level": "Advanced"
                },
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "timestamp": "2023-01-01T00:00:00"
            }
        }
    )

__all__ = [
    'CompanionSkillBase',
    'CompanionSkillCreate',
    'CompanionSkillRead',
    'CompanionSkillUpdate',
    'CompanionSkillDelete',
    'CompanionSkillResponse'
]