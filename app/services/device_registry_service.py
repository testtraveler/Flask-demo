"""设备注册相关业务逻辑服务"""
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from ..models.device_registry import DeviceRegistry
from ..schemas.device_registry_schema import (
    DeviceRegistryCreate,
    DeviceRegistryUpdate, 
    DeviceRegistryRead,
    DeviceRegistryResponse
)
from ..utils.response import APIResponse

class DeviceRegistryService:
    """提供设备注册相关操作的业务逻辑服务
    
    该类封装了设备的创建、查询、更新和删除等操作，
    通过数据库会话与持久层交互。
    """
    def __init__(self, db: Session):
        """初始化DeviceRegistryService实例
        
        Args:
            db (Session): SQLAlchemy数据库会话实例
        """
        self.db = db

    def create_device(self, device_data: DeviceRegistryCreate) -> Tuple[APIResponse, int]:
        """注册新设备
        
        Args:
            device_data (DeviceRegistryCreate): 包含设备数据的创建数据传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码
        """
        # 创建设备实例
        device = DeviceRegistry(
            user_id=device_data.user_id,
            device_type=device_data.device_type,
            mac_address=device_data.mac_address
        )
        
        self.db.add(device)
        self.db.commit()
        self.db.refresh(device)
        
        return APIResponse.created(
            data=device.to_dict(),
            message="设备注册成功"
        )

    def get_device_by_uuid(self, device_uuid: str) -> Tuple[APIResponse, int]:
        """根据设备UUID查询详情
        
        Args:
            device_uuid (str): 设备的唯一标识符

        Returns:
            Tuple[APIResponse, int]: 
                成功时返回包含设备详情的响应元组，
                设备不存在时返回None
        """
        device_id = DeviceRegistry.get_id_by_uuid(self.db, device_uuid)
        if not device_id:
            return APIResponse.not_found("未找到该设备, 请检查UUID是否正确")
        
        device = self.db.query(DeviceRegistry).filter(DeviceRegistry.id == device_id).first()
        if not device:
            return APIResponse.not_found("未找到该设备")
            
        return APIResponse.success(data=device.to_dict())

    def get_all_devices(self) -> List[DeviceRegistryRead]:
        """获取系统中所有设备
        
        Returns:
            List[DeviceRegistryRead]: 包含所有设备信息的列表，
                每个元素都是DeviceRegistryRead模式的Pydantic模型实例
        """
        devices = self.db.query(DeviceRegistry).all()
        return [DeviceRegistryRead.model_validate(device) for device in devices]

    def update_device(self, device_uuid: str, device_data: DeviceRegistryUpdate) -> Tuple[APIResponse, int]:
        """更新指定设备的信息
        
        Args:
            device_uuid (str): 要更新的设备UUID
            device_data (DeviceRegistryUpdate): 包含更新数据的传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码
        """
        device_id = DeviceRegistry.get_id_by_uuid(self.db, device_uuid)
        if not device_id:
            return APIResponse.not_found("未找到该设备, 请检查UUID是否正确")
        
        device = self.db.query(DeviceRegistry).filter(DeviceRegistry.id == device_id).first()
        
        if not device:
            return APIResponse.not_found("未找到该设备")
            
        if device_data.device_type is not None:
            device.device_type = device_data.device_type
            
        if device_data.is_active is not None:
            device.is_active = device_data.is_active
            
        self.db.commit()
        self.db.refresh(device)
        
        return APIResponse.success(
            data=device.to_dict(),
            message="设备信息更新成功"
        )

    def delete_device(self, device_uuid: str) -> Tuple[APIResponse, int]:
        """从系统中永久删除指定设备
        
        Args:
            device_uuid (str): 要删除的设备UUID

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码

        Warning:
            此操作不可逆，会永久删除设备数据
        """
        device_id = DeviceRegistry.get_id_by_uuid(self.db, device_uuid)
        if not device_id:
            return APIResponse.not_found("未找到该设备, 请检查UUID是否正确")
        
        device = self.db.query(DeviceRegistry).filter(DeviceRegistry.id == device_id).first()
        if not device:
            return APIResponse.not_found("未找到该设备")
            
        self.db.delete(device)
        self.db.commit()
        
        return APIResponse.success(message="设备删除成功")
