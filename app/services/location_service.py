"""位置相关业务逻辑服务"""
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from ..models.location import Location
from ..schemas.location_schema import (
    LocationCreate,
    LocationUpdate, 
    LocationRead,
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

    def create_location(self, location_data: LocationCreate) -> Tuple[APIResponse, int]:
        """创建新位置记录
        
        Args:
            location_data (LocationCreate): 包含位置数据的创建数据传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码
        """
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
            data=location.to_dict(),
            message="位置记录创建成功"
        )

    def get_location_by_uuid(self, location_uuid: str) -> Tuple[APIResponse, int]:
        """根据位置UUID查询位置详情
        
        Args:
            location_uuid (str): 位置的唯一标识符

        Returns:
            Tuple[APIResponse, int]: 
                成功时返回包含位置详情的响应元组，
                位置不存在时返回None
        """
        location_id = Location.get_id_by_uuid(self.db, location_uuid)
        if not location_id:
            return APIResponse.not_found("未找到该位置记录, 请检查UUID是否正确")
        
        location = self.db.query(Location).filter(Location.id == location_id).first()
        if not location:
            return APIResponse.not_found("未找到该位置记录")
            
        return APIResponse.success(data=location.to_dict())

    def get_all_locations(self) -> List[LocationRead]:
        """获取系统中所有位置记录
        
        Returns:
            List[LocationRead]: 包含所有位置信息的列表，
                每个元素都是LocationRead模式的Pydantic模型实例
        """
        locations = self.db.query(Location).all()
        return [LocationRead.model_validate(location) for location in locations]

    def update_location(self, location_uuid: str, location_data: LocationUpdate) -> Tuple[APIResponse, int]:
        """更新指定位置的信息
        
        Args:
            location_uuid (str): 要更新的位置UUID
            location_data (LocationUpdate): 包含更新数据的传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码
        """
        location_id = Location.get_id_by_uuid(self.db, location_uuid)
        if not location_id:
            return APIResponse.not_found("未找到该位置记录, 请检查UUID是否正确")
        
        location = self.db.query(Location).filter(Location.id == location_id).first()
        
        if not location:
            return APIResponse.not_found("未找到该位置记录")
            
        if location_data.latitude is not None:
            location.latitude = location_data.latitude
            
        if location_data.longitude is not None:
            location.longitude = location_data.longitude
            
        self.db.commit()
        self.db.refresh(location)
        
        return APIResponse.success(
            data=location.to_dict(),
            message="位置记录更新成功"
        )

    def delete_location(self, location_uuid: str) -> Tuple[APIResponse, int]:
        """从系统中永久删除指定位置记录
        
        Args:
            location_uuid (str): 要删除的位置UUID

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码

        Warning:
            此操作不可逆，会永久删除位置数据
        """
        location_id = Location.get_id_by_uuid(self.db, location_uuid)
        if not location_id:
            return APIResponse.not_found("未找到该位置记录, 请检查UUID是否正确")
        
        location = self.db.query(Location).filter(Location.id == location_id).first()
        if not location:
            return APIResponse.not_found("未找到该位置记录")
            
        self.db.delete(location)
        self.db.commit()
        
        return APIResponse.success(message="位置记录删除成功")
