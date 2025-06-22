# app/services/companion_skill_service.py
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from ..models.companion_skill import CompanionSkill
from ..models.companion import Companion
from ..models.service_type import ServiceType
from ..schemas.companion_skill_schema import (
    CompanionSkillCreate,
    CompanionSkillUpdate,
    CompanionSkillRead,
    CompanionSkillResponse
)
from ..utils.response import APIResponse

class CompanionSkillService:
    """提供陪伴者技能相关操作的业务逻辑服务
    
    该类封装了陪伴者技能的创建、查询、更新和删除等操作，
    通过数据库会话与持久层交互。
    """
    def __init__(self, db: Session):
        """初始化CompanionSkillService实例
        
        Args:
            db (Session): SQLAlchemy数据库会话实例
        """
        self.db = db

    def create_companion_skill(self, companion_skill_data: CompanionSkillCreate) -> Tuple[APIResponse, int]:
        """创建新陪伴者技能
        
        Args:
            companion_skill_data (CompanionSkillCreate): 包含技能数据的创建数据传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
        """
        # 检查是否已存在相同技能
        existing_companion_skill = self.db.query(CompanionSkill).filter(
            CompanionSkill.companion_id == companion_skill_data.companion_id,
            CompanionSkill.service_type_id == companion_skill_data.service_type_id
        ).first()
        
        if existing_companion_skill:
            return APIResponse.conflict("该技能已存在")
            
        # 创建新技能
        companion_skill = CompanionSkill(
            companion_id=companion_skill_data.companion_id,
            service_type_id=companion_skill_data.service_type_id,
            proficiency_level=companion_skill_data.proficiency_level
        )
        
        self.db.add(companion_skill)
        self.db.commit()
        self.db.refresh(companion_skill)
        
        return APIResponse.created(
            data=companion_skill.to_dict(),
            message="技能创建成功"
        )

    def get_companion_skill_by_uuids(self, companion_uuid: str, service_type_uuid: str) -> Optional[Tuple[APIResponse, int]]:
        """根据陪伴者UUID和服务类型UUID查询技能详情
        
        Args:
            companion_uuid (str): 陪伴者UUID
            service_type_uuid (str): 服务类型UUID

        Returns:
            Optional[Tuple[APIResponse, int]]: 
                成功时返回包含技能详情的响应元组，
                技能不存在时返回None
        """
        companion_id = Companion.get_id_by_uuid(self.db, companion_uuid)
        service_type_id = ServiceType.get_id_by_uuid(self.db, service_type_uuid)
        
        if not companion_id or not service_type_id:
            return APIResponse.not_found("未找到相关资源, 无法获取技能详情")
            
        companion_skill = self.db.query(CompanionSkill).filter(
            CompanionSkill.companion_id == companion_id,
            CompanionSkill.service_type_id == service_type_id
        ).first()
        
        if not companion_skill:
            return APIResponse.not_found("未找到该技能")
            
        return APIResponse.success(data=companion_skill.to_dict())


    def get_companion_skill_by_uuid(self, companion_skill_uuid: str) -> Optional[Tuple[APIResponse, int]]:
        """根据技能UUID查询技能详情
        
        Args:
            companion_skill_uuid (str): 技能UUID

        Returns:
            Optional[Tuple[APIResponse, int]]: 
                成功时返回包含技能详情的响应元组，
                技能不存在时返回None
        """
            
        companion_skill = CompanionSkill.get_by_uuid(self.db, companion_skill_uuid)
        
        if not companion_skill:
            return APIResponse.not_found("未找到该技能")
            
        return APIResponse.success(data=companion_skill.to_dict())
    
    def get_all_companion_skills(self) -> List[CompanionSkillRead]:
        """获取系统中所有技能列表
        
        Returns:
            List[CompanionSkillRead]: 包含所有技能信息的列表，
                每个元素都是CompanionSkillRead模式的Pydantic模型实例
        """
        companion_skills = self.db.query(CompanionSkill).all()
        return [CompanionSkillRead.model_validate(companion_skill) for companion_skill in companion_skills]

    def update_companion_skill_by_uuids(self, companion_uuid: str, service_type_uuid: str, companion_skill_data: CompanionSkillUpdate) -> Tuple[APIResponse, int]:
        """更新指定技能的信息
        
        Args:
            companion_uuid (str): 陪伴者UUID
            service_type_uuid (str): 服务类型UUID
            companion_skill_data (CompanionSkillUpdate): 包含更新数据的传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
        """
        companion_id = Companion.get_id_by_uuid(self.db, companion_uuid)
        service_type_id = ServiceType.get_id_by_uuid(self.db, service_type_uuid)
        
        if not companion_id or not service_type_id:
            return APIResponse.not_found("未找到相关资源, 无法更新技能")
            
        companion_skill = self.db.query(CompanionSkill).filter(
            CompanionSkill.companion_id == companion_id,
            CompanionSkill.service_type_id == service_type_id
        ).first()
        
        if not companion_skill:
            return APIResponse.not_found("未找到该技能")
            
        if companion_skill_data.proficiency_level:
            companion_skill.proficiency_level = companion_skill_data.proficiency_level
            
        self.db.commit()
        self.db.refresh(companion_skill)
        
        return APIResponse.success(
            data=companion_skill.to_dict(),
            message="技能更新成功"
        )
    
    def update_compannion_skill_by_uuid(self, companion_skill_uuid: str, companion_skill_data: CompanionSkillUpdate) -> Tuple[APIResponse, int]:
        """更新指定技能的信息
        
        Args:
            companion_skill_uuid (str): 技能UUID
            companion_skill_data (CompanionSkillUpdate): 包含更新数据的传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
        """

        companion_skill = CompanionSkill.get_by_uuid(self.db, companion_skill_uuid)
        
        if not companion_skill:
            return APIResponse.not_found("未找到该技能, 请检查UUID是否正确")
            
        if companion_skill_data.proficiency_level:
            companion_skill.proficiency_level = companion_skill_data.proficiency_level
            
        self.db.commit()
        self.db.refresh(companion_skill)
        
        return APIResponse.success(
            data=companion_skill.to_dict(),
            message="技能更新成功"
        )

    def delete_companion_skill_by_uuids(self, companion_uuid: str, service_type_uuid: str) -> Tuple[APIResponse, int]:
        """从系统中永久删除指定技能
        
        Args:
            companion_uuid (str): 陪伴者UUID
            service_type_uuid (str): 服务类型UUID

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组

        Warning:
            此操作不可逆，会永久删除技能数据
        """
        companion_id = Companion.get_id_by_uuid(self.db, companion_uuid)
        service_type_id = ServiceType.get_id_by_uuid(self.db, service_type_uuid)
        
        if not companion_id or not service_type_id:
            return APIResponse.not_found("未找到相关资源, 无法删除技能")
            
        companion_skill = self.db.query(CompanionSkill).filter(
            CompanionSkill.companion_id == companion_id,
            CompanionSkill.service_type_id == service_type_id
        ).first()
        
        if not companion_skill:
            return APIResponse.not_found("未找到该技能")
            
        self.db.delete(companion_skill)
        self.db.commit()
        
        return APIResponse.success(message="技能删除成功")

    def delete_companion_skill_by_uuid(self, companion_skill_uuid: str) -> Tuple[APIResponse, int]:
        """从系统中永久删除指定技能
        
        Args:
            companion_skill_uuid (str): 技能UUID

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组

        Warning:
            此操作不可逆，会永久删除技能数据
        """
            
        companion_skill = CompanionSkill.get_by_uuid(self.db, companion_skill_uuid)
        
        if not companion_skill:
            return APIResponse.not_found("未找到该技能, 请检查UUID是否正确")
            
        self.db.delete(companion_skill)
        self.db.commit()
        
        return APIResponse.success(message="技能删除成功")