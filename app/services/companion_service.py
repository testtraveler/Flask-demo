# app/services/companion_service.py
from typing import Optional, List
from sqlalchemy.orm import Session
from ..models.companion import Companion
from ..models.companion_skill import CompanionSkill
from ..schemas.companion_schema import (
    CompanionCreate,
    CompanionUpdate,
    CompanionRead,
    CompanionResponse
)
from ..utils.response import APIResponse
from .user_service import UserService

class CompanionService:
    def __init__(self, db: Session):
        self.db = db
        self.user_service = UserService(db)

    def create_companion(self, companion_data: CompanionCreate) -> CompanionResponse:
        """创建新陪伴者
        
        Args:
            companion_data: 包含陪伴者信息的创建DTO
            
        Returns:
            包含操作结果的CompanionResponse
        """
        # 验证用户是否存在
        user_response = self.user_service.get_user_by_id(companion_data.user_id)
        if not user_response.success:
            return APIResponse.validation_error("指定的用户不存在")

        # 检查是否已是陪伴者
        existing_companion = self.db.query(Companion).filter(
            Companion.user_id == companion_data.user_id
        ).first()
        
        if existing_companion:
            return APIResponse.conflict("该用户已是陪伴者")

        # 创建陪伴者
        companion = Companion(
            user_id=companion_data.user_id,
            hourly_rate=companion_data.hourly_rate,
            introduction=companion_data.introduction,
            experience_years=companion_data.experience_years,
            is_verified=False
        )
        
        self.db.add(companion)
        self.db.commit()
        self.db.refresh(companion)
        
        return APIResponse.success(
            data=CompanionRead.model_validate(companion),
            message="陪伴者创建成功"
        )

    def get_companion_by_id(self, companion_id: int) -> Optional[CompanionResponse]:
        """根据ID获取陪伴者信息
        
        Args:
            companion_id: 陪伴者ID
            
        Returns:
            包含陪伴者信息的CompanionResponse或None
        """
        companion = self.db.query(Companion).filter(Companion.id == companion_id).first()
        
        if not companion:
            return APIResponse.not_found("未找到该陪伴者")
            
        return APIResponse.success(data=CompanionRead.model_validate(companion))

    def update_companion(self, companion_id: int, companion_data: CompanionUpdate) -> CompanionResponse:
        """更新陪伴者信息
        
        Args:
            companion_id: 陪伴者ID
            companion_data: 包含更新信息的DTO
            
        Returns:
            包含操作结果的CompanionResponse
        """
        companion = self.db.query(Companion).filter(Companion.id == companion_id).first()
        
        if not companion:
            return APIResponse.not_found("未找到该陪伴者")
            
        # 更新时薪
        if companion_data.hourly_rate is not None:
            companion.hourly_rate = companion_data.hourly_rate
            
        # 更新自我介绍
        if companion_data.introduction:
            companion.introduction = companion_data.introduction
            
        # 更新经验年限
        if companion_data.experience_years is not None:
            companion.experience_years = companion_data.experience_years
            
        # 更新验证状态
        if companion_data.is_verified is not None:
            companion.is_verified = companion_data.is_verified
            
        self.db.commit()
        self.db.refresh(companion)
        
        return APIResponse.success(
            data=CompanionRead.model_validate(companion),
            message="陪伴者信息更新成功"
        )

    def add_skill_to_companion(self, companion_id: int, skill_id: int) -> CompanionResponse:
        """为陪伴者添加技能
        
        Args:
            companion_id: 陪伴者ID
            skill_id: 技能ID
            
        Returns:
            包含操作结果的CompanionResponse
        """
        companion = self.db.query(Companion).filter(Companion.id == companion_id).first()
        if not companion:
            return APIResponse.not_found("未找到该陪伴者")

        # 检查技能是否已存在
        existing_skill = self.db.query(CompanionSkill).filter(
            CompanionSkill.companion_id == companion_id,
            CompanionSkill.skill_id == skill_id
        ).first()
        
        if existing_skill:
            return APIResponse.conflict("该技能已添加")

        # 添加新技能
        new_skill = CompanionSkill(
            companion_id=companion_id,
            skill_id=skill_id
        )
        
        self.db.add(new_skill)
        self.db.commit()
        
        return APIResponse.success(message="技能添加成功")

    def remove_skill_from_companion(self, companion_id: int, skill_id: int) -> CompanionResponse:
        """移除陪伴者的技能
        
        Args:
            companion_id: 陪伴者ID
            skill_id: 技能ID
            
        Returns:
            包含操作结果的CompanionResponse
        """
        skill = self.db.query(CompanionSkill).filter(
            CompanionSkill.companion_id == companion_id,
            CompanionSkill.skill_id == skill_id
        ).first()
        
        if not skill:
            return APIResponse.not_found("未找到该技能")
            
        self.db.delete(skill)
        self.db.commit()
        
        return APIResponse.success(message="技能移除成功")

    def get_companion_skills(self, companion_id: int) -> List[int]:
        """获取陪伴者的技能列表
        
        Args:
            companion_id: 陪伴者ID
            
        Returns:
            技能ID列表
        """
        skills = self.db.query(CompanionSkill).filter(
            CompanionSkill.companion_id == companion_id
        ).all()
        
        return [skill.skill_id for skill in skills]
