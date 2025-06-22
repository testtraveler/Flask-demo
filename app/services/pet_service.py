"""宠物相关业务逻辑服务"""
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from ..models.pet import Pet
from ..schemas.pet_schema import (
    PetCreate,
    PetUpdate, 
    PetRead,
    PetResponse
)
from ..utils.response import APIResponse

class PetService:
    """提供宠物相关操作的业务逻辑服务
    
    该类封装了宠物的创建、查询、更新和删除等操作，
    通过数据库会话与持久层交互。
    """
    def __init__(self, db: Session):
        """初始化PetService实例
        
        Args:
            db (Session): SQLAlchemy数据库会话实例
        """
        self.db = db

    def create_pet(self, pet_data: PetCreate) -> Tuple[APIResponse, int]:
        """创建新宠物
        
        Args:
            pet_data (PetCreate): 包含宠物信息的创建数据传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码(201表示成功，400表示验证错误)
        """
        # 创建新宠物
        pet = Pet(
            owner_id=pet_data.owner_id,
            name=pet_data.name,
            pet_type=pet_data.pet_type,
            special_notes=pet_data.special_notes
        )
        
        self.db.add(pet)
        self.db.commit()
        self.db.refresh(pet)
        
        return APIResponse.created(
            data=pet.to_dict(),
            message="宠物创建成功"
        )

    def get_pet_by_uuid(self, pet_uuid: str) -> Tuple[APIResponse, int]:
        """根据宠物UUID查询宠物详情
        
        Args:
            pet_uuid (str): 宠物的唯一标识符

        Returns:
            Tuple[APIResponse, int]: 
                成功时返回包含宠物详情的响应元组，
                宠物不存在时返回404状态码
        """
        pet_id = Pet.get_id_by_uuid(self.db, pet_uuid)
        if not pet_id:
            return APIResponse.not_found("未找到该宠物, 请检查UUID是否正确")
        
        pet = self.db.query(Pet).filter(Pet.id == pet_id).first()
        if not pet:
            return APIResponse.not_found("未找到该宠物")
            
        return APIResponse.success(data=pet.to_dict())

    def get_all_pets(self) -> List[PetRead]:
        """获取系统中所有宠物列表
        
        Returns:
            List[PetRead]: 包含所有宠物信息的列表，
                每个元素都是PetRead模式的Pydantic模型实例
        """
        pets = self.db.query(Pet).all()
        return [PetRead.model_validate(pet) for pet in pets]

    def update_pet(self, pet_uuid: str, pet_data: PetUpdate) -> Tuple[APIResponse, int]:
        """更新指定宠物的信息
        
        Args:
            pet_uuid (str): 要更新的宠物UUID
            pet_data (PetUpdate): 包含更新数据的传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码(200表示成功，404表示未找到)
        """
        pet_id = Pet.get_id_by_uuid(self.db, pet_uuid)
        
        
        if not pet_id:
            return APIResponse.not_found("未找到该宠物, 请检查UUID是否正确")
        
        pet = self.db.query(Pet).filter(Pet.id == pet_id).first()
        if not pet:
            return APIResponse.not_found("未找到该宠物")
            
        if pet_data.name:
            pet.name = pet_data.name
            
        if pet_data.pet_type:
            pet.pet_type = pet_data.pet_type
            
        if pet_data.special_notes is not None:
            pet.special_notes = pet_data.special_notes
            
        self.db.commit()
        self.db.refresh(pet)
        
        return APIResponse.success(
            data=pet.to_dict(),
            message="宠物更新成功"
        )

    def delete_pet(self, pet_uuid: str) -> Tuple[APIResponse, int]:
        """从系统中永久删除指定宠物
        
        Args:
            pet_uuid (str): 要删除的宠物UUID

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码(200表示成功，404表示未找到)

        Warning:
            此操作不可逆，会永久删除宠物数据
        """
        pet_id = Pet.get_id_by_uuid(self.db, pet_uuid)
        
        if not pet_id:
            return APIResponse.not_found("未找到该宠物, 请检查UUID是否正确")
        
        pet = self.db.query(Pet).filter(Pet.id == pet_id).first()
        if not pet:
            return APIResponse.not_found("未找到该宠物")
            
        self.db.delete(pet)
        self.db.commit()
        
        return APIResponse.success(message="宠物删除成功")
