"""使用 Pydantic V2 定义陪伴者技能模式"""
from datetime import datetime
from pydantic import BaseModel, Field, ConfigDict, field_validator
from typing import Optional, Literal
from uuid import UUID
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
        """验证熟练度等级是否有效"""
        if not validate_proficiency_level(v):
            raise ValueError('无效的熟练度等级')
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "id": 1,
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "companion_id": 1,
                "service_type_id": 1,
                "proficiency_level": "Skilled",
            }
        }
    )

class CompanionSkillCreateRequest(BaseModel):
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
        """验证熟练度等级"""
        return CompanionSkillBase.validate_level(v)

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "companion_id": 1,
                "service_type_id": 1,
                "proficiency_level": "Skilled",
            }
        }
    )

class CompanionSkillUpdateRequest(BaseModel):
    """更新陪伴者技能请求模式"""
    proficiency_level: Optional[Literal['Inexperienced', 'Competent', 'Skilled', 'Advanced', 'Expert']] = Field(
        None,
        description="新熟练度",
        examples=["Advanced"]
    )

    @field_validator('proficiency_level')
    def validate_level(cls, v):
        """验证熟练度等级"""
        if v is not None:
            return CompanionSkillBase.validate_level(v)
        return v

    model_config = ConfigDict(
        from_attributes=True,
        json_schema_extra={
            "example": {
                "uuid": "123e4567-e89b-12d3-a456-426614174000",
                "proficiency_level": "Advanced",
            }
        }
    )

class CompanionSkillResponse(CompanionSkillBase):
    """陪伴者技能响应模式"""
    uuid: bytes | str = Field(..., description="技能UUID", examples=["123e4567-e89b-12d3-a456-426614174000"])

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
                "companion_id": 1,
                "service_type_id": 1,
                "proficiency_level": "Skilled",
            }
        }
    )

__all__ = [
    'CompanionSkillBase',
    'CompanionSkillCreateRequest',
    'CompanionSkillUpdateRequest',
    'CompanionSkillResponse',
]
