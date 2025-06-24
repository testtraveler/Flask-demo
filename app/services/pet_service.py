"""宠物相关业务逻辑服务"""
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from ..models.pet import Pet
from ..schemas.pet_schema import (
    PetCreateRequest,
    PetUpdateRequest, 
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

    def create_pet(self, pet_data: PetCreateRequest) -> Tuple[APIResponse, int]:
        """创建新宠物
        
        Args:
            pet_data (PetCreateRequest): 包含宠物信息的创建数据传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码

        Raises:
            SQLAlchemyError: 当数据库操作失败时
        """
        try:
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
                data=PetResponse.model_validate(pet).model_dump(),
                message="宠物创建成功"
            )
        except SQLAlchemyError as e:
            self.db.rollback()
            return APIResponse.server_error(message=f'数据库创建宠物操作失败: {str(e)}')

    def get_pet_by_uuid(self, pet_uuid: str) -> Optional[Tuple[APIResponse, int]]:
        """根据宠物UUID查询宠物详情
        
        Args:
            pet_uuid (str): 宠物的唯一标识符

        Returns:
            Optional[Tuple[APIResponse, int]]: 
                成功时返回包含宠物详情的响应元组,
                宠物不存在时返回None

        Note:
            当宠物不存在时,返回的APIResponse会包含404状态码
        """
        try:
            pet_id = Pet.get_id_by_uuid(self.db, pet_uuid)
            if not pet_id:
                return APIResponse.not_found("未找到该宠物, 请检查UUID是否正确")
            
            pet = self.db.query(Pet).filter(Pet.id == pet_id).first()
            if not pet:
                return APIResponse.not_found("未找到该宠物")
                
            return APIResponse.success(data=PetResponse.model_validate(pet).model_dump())
        except SQLAlchemyError as e:
            return APIResponse.server_error(message=f'数据库通过uuid获取宠物操作失败: {str(e)}')

    def get_all_pets(self) -> Optional[Tuple[APIResponse, int]]:
        """获取系统中所有宠物信息
        
        Returns:
            Optional[Tuple[APIResponse, int]]: 
                成功时返回包含所有宠物信息的响应元组,
                宠物列表为空时返回None
        """
        try:
            pets = self.db.query(Pet).all()
            data_list = [PetResponse.model_validate(pet).model_dump() for pet in pets]
            return APIResponse.success(data={index: value for index, value in enumerate(data_list)}) if data_list else None
        except SQLAlchemyError as e:
            return APIResponse.server_error(message=f'数据库获取所有宠物操作失败: {str(e)}')


    def update_pet(self, pet_uuid: str, pet_data: PetUpdateRequest) -> Tuple[APIResponse, int]:
        """更新指定宠物的信息
        
        Args:
            pet_uuid (str): 要更新的宠物UUID
            pet_data (PetUpdateRequest): 包含更新数据的传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码
        """
        try:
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
                data=PetResponse.model_validate(pet).model_dump(),
                message="宠物更新成功"
            )
        except SQLAlchemyError as e:
            self.db.rollback()
            return APIResponse.server_error(message=f'数据库更新宠物操作失败: {str(e)}')

    def delete_pet(self, pet_uuid: str) -> Tuple[APIResponse, int]:
        """从系统中永久删除指定宠物
        
        Args:
            pet_uuid (str): 要删除的宠物UUID

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码

        Warning:
            此操作不可逆,会永久删除宠物数据
        """
        try:
            pet_id = Pet.get_id_by_uuid(self.db, pet_uuid)
            if not pet_id:
                return APIResponse.not_found("未找到该宠物, 请检查UUID是否正确")
            
            pet = self.db.query(Pet).filter(Pet.id == pet_id).first()
            if not pet:
                return APIResponse.not_found("未找到该宠物")
                
            self.db.delete(pet)
            self.db.commit()
            
            return APIResponse.success(message="宠物删除成功")
        except SQLAlchemyError as e:
            self.db.rollback()
            return APIResponse.server_error(message=f'数据库删除宠物操作失败: {str(e)}')
