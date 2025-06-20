# app/services/pet_service.py
from typing import Optional
from sqlalchemy.orm import Session
from ..models.pet import Pet
from ..schemas.pet_schema import (
    PetCreate,
    PetUpdate,
    PetRead,
    PetResponse
)
from ..utils.response import APIResponse
from .user_service import UserService

class PetService:
    def __init__(self, db: Session):
        self.db = db
        self.user_service = UserService(db)

    def create_pet(self, pet_data: PetCreate) -> PetResponse:
        """创建新宠物
        
        Args:
            pet_data: 包含宠物信息的创建DTO
            
        Returns:
            包含操作结果的PetResponse
        """
        # 验证用户是否存在
        user_response = self.user_service.get_user_by_id(pet_data.owner_id)
        if not user_response.success:
            return APIResponse.validation_error("指定的用户不存在")

        # 创建宠物
        pet = Pet(
            name=pet_data.name,
            animal_type=pet_data.animal_type,
            breed=pet_data.breed,
            age=pet_data.age,
            weight=pet_data.weight,
            owner_id=pet_data.owner_id,
            health_notes=pet_data.health_notes
        )
        
        self.db.add(pet)
        self.db.commit()
        self.db.refresh(pet)
        
        return APIResponse.success(
            data=PetRead.model_validate(pet),
            message="宠物创建成功"
        )

    def get_pet_by_id(self, pet_id: int) -> Optional[PetResponse]:
        """根据ID获取宠物信息
        
        Args:
            pet_id: 宠物ID
            
        Returns:
            包含宠物信息的PetResponse或None
        """
        pet = self.db.query(Pet).filter(Pet.id == pet_id).first()
        
        if not pet:
            return APIResponse.not_found("未找到该宠物")
            
        return APIResponse.success(data=PetRead.model_validate(pet))

    def update_pet(self, pet_id: int, pet_data: PetUpdate) -> PetResponse:
        """更新宠物信息
        
        Args:
            pet_id: 宠物ID
            pet_data: 包含更新信息的DTO
            
        Returns:
            包含操作结果的PetResponse
        """
        pet = self.db.query(Pet).filter(Pet.id == pet_id).first()
        
        if not pet:
            return APIResponse.not_found("未找到该宠物")
            
        # 更新名称
        if pet_data.name:
            pet.name = pet_data.name
            
        # 更新类型
        if pet_data.animal_type:
            pet.animal_type = pet_data.animal_type
            
        # 更新品种
        if pet_data.breed:
            pet.breed = pet_data.breed
            
        # 更新年龄
        if pet_data.age is not None:
            pet.age = pet_data.age
            
        # 更新体重
        if pet_data.weight is not None:
            pet.weight = pet_data.weight
            
        # 更新健康备注
        if pet_data.health_notes:
            pet.health_notes = pet_data.health_notes
            
        self.db.commit()
        self.db.refresh(pet)
        
        return APIResponse.success(
            data=PetRead.model_validate(pet),
            message="宠物信息更新成功"
        )

    def delete_pet(self, pet_id: int) -> PetResponse:
        """删除宠物
        
        Args:
            pet_id: 宠物ID
            
        Returns:
            包含操作结果的PetResponse
        """
        pet = self.db.query(Pet).filter(Pet.id == pet_id).first()
        
        if not pet:
            return APIResponse.not_found("未找到该宠物")
            
        self.db.delete(pet)
        self.db.commit()
        
        return APIResponse.success(message="宠物已删除")

    def get_pets_by_owner(self, owner_id: int) -> list[PetRead]:
        """获取用户的所有宠物
        
        Args:
            owner_id: 用户ID
            
        Returns:
            宠物列表
        """
        pets = self.db.query(Pet).filter(Pet.owner_id == owner_id).all()
        return [PetRead.model_validate(pet) for pet in pets]
