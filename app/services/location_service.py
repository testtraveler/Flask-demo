"""位置相关业务逻辑服务"""
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from ..models.location import Location
from ..schemas.location_schema import (
    LocationCreateRequest,
    LocationUpdateRequest, 
    LocationResponse
)
from ..utils.response import APIResponse

class LocationService:
    """提供位置相关操作的业务逻辑服务
    
    该类封装了位置的创建、查询、更新和删除等操作，
    通过数据库会话与持久层交互。
    """
    def __init__(self, db: Session):
        """初始化LocationService实例
        
        Args:
            db (Session): SQLAlchemy数据库会话实例
        """
        self.db = db

    def create_location(self, location_data: LocationCreateRequest) -> Tuple[APIResponse, int]:
        """创建新位置记录
        
        Args:
            location_data (LocationCreateRequest): 包含位置数据的创建数据传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码

        Raises:
            ValueError: 当位置数据验证失败时
            SQLAlchemyError: 当数据库操作失败时
        """
        try:
            # 创建位置实例
            location = Location(
                user_id=location_data.user_id,
                order_id=location_data.order_id,
                latitude=location_data.latitude,
                longitude=location_data.longitude
            )
            
            self.db.add(location)
            self.db.commit()
            self.db.refresh(location)
            
            return APIResponse.created(
                data=LocationResponse.model_validate(location).model_dump(),
                message="位置记录创建成功"
            )
        except SQLAlchemyError as e:
            self.db.rollback()
            return APIResponse.server_error(message=f'数据库创建位置记录操作失败: {str(e)}')

    def get_location_by_uuid(self, location_uuid: str) -> Optional[Tuple[APIResponse, int]]:
        """根据位置UUID查询位置详情
        
        Args:
            location_uuid (str): 位置的唯一标识符

        Returns:
            Optional[Tuple[APIResponse, int]]: 
                成功时返回包含位置详情的响应元组,
                位置不存在时返回None

        Note:
            当位置不存在时,返回的APIResponse会包含404状态码
        """
        try:
            location_id = Location.get_id_by_uuid(self.db, location_uuid)
            if not location_id:
                return APIResponse.not_found("未找到该位置记录, 请检查UUID是否正确")
            
            location = self.db.query(Location).filter(
                Location.id == location_id
            ).first()
            
            if not location:
                return APIResponse.not_found("未找到该位置记录")
                
            return APIResponse.success(
                data=LocationResponse.model_validate(location).model_dump()
            )
        except SQLAlchemyError as e:
            return APIResponse.server_error(message=f'数据库通过uuid获取位置记录操作失败: {str(e)}')

    def get_all_locations(self) -> Optional[Tuple[APIResponse, int]]:
        """获取系统中所有位置记录
        
        Returns:
            Optional[Tuple[APIResponse, int]]: 
                成功时返回所有位置信息的响应元组,
                位置列表为空时返回None
                
            APIResponse: 包含操作结果的JSON响应对象
            int: HTTP状态码
        """
        try:
            locations = self.db.query(Location).all()
            data_list = [LocationResponse.model_validate(loc).model_dump() for loc in locations]
            return APIResponse.success(data={index: value for index, value in enumerate(data_list)}) if data_list else None
        except SQLAlchemyError as e:
            return APIResponse.server_error(message=f'数据库获取所有位置记录操作失败: {str(e)}')


    def update_location(self, location_uuid: str, location_data: LocationUpdateRequest) -> Tuple[APIResponse, int]:
        """更新指定位置的信息
        
        Args:
            location_uuid (str): 要更新的位置UUID
            location_data (LocationUpdateRequest): 包含更新数据的传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码
        """
        try:
            location_id = Location.get_id_by_uuid(self.db, location_uuid)
            if not location_id:
                return APIResponse.not_found("未找到该位置记录, 请检查UUID是否正确")
            
            location = self.db.query(Location).filter(
                Location.id == location_id
            ).first()
            
            if not location:
                return APIResponse.not_found("未找到该位置记录")
                
            # 更新可修改字段
            if location_data.latitude is not None:
                location.latitude = location_data.latitude
                
            if location_data.longitude is not None:
                location.longitude = location_data.longitude
                
            self.db.commit()
            self.db.refresh(location)
            
            return APIResponse.success(
                data=LocationResponse.model_validate(location).model_dump(),
                message="位置记录更新成功"
            )
        except SQLAlchemyError as e:
            self.db.rollback()
            return APIResponse.server_error(message=f'数据库更新位置记录操作失败: {str(e)}')

    def delete_location(self, location_uuid: str) -> Tuple[APIResponse, int]:
        """从系统中永久删除指定位置记录
        
        Args:
            location_uuid (str): 要删除的位置UUID

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码

        Warning:
            此操作不可逆,会永久删除位置数据
        """
        try:
            location_id = Location.get_id_by_uuid(self.db, location_uuid)
            if not location_id:
                return APIResponse.not_found("未找到该位置记录, 请检查UUID是否正确")
            
            location = self.db.query(Location).filter(
                Location.id == location_id
            ).first()
            
            if not location:
                return APIResponse.not_found("未找到该位置记录")
                
            self.db.delete(location)
            self.db.commit()
            
            return APIResponse.success(message="位置记录删除成功")
        except SQLAlchemyError as e:
            self.db.rollback()
            return APIResponse.server_error(message=f'数据库删除位置记录操作失败: {str(e)}')
