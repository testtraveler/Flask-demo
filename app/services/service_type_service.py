"""服务类型服务模块"""
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from ..models.service_type import ServiceType
from ..schemas.service_type_schema import (
    ServiceTypeCreate,
    ServiceTypeUpdate,
    ServiceTypeRead,
    ServiceTypeResponse
)
from ..utils.response import APIResponse

class ServiceTypeService:
    def __init__(self, db: Session):
        self.db = db

    def create_service_type(self, type_data: ServiceTypeCreate) -> Tuple[ServiceTypeResponse, int]:
        """创建新服务类型
        
        Args:
            type_data: 包含服务类型信息的创建DTO
            
        Returns:
            Tuple[ServiceTypeResponse, int]: 包含操作结果的响应体和HTTP状态码
        """
        # 检查服务类型名称是否已存在
        existing_type = self.db.query(ServiceType).filter(
            ServiceType.name == type_data.name
        ).first()
        
        if existing_type:
            return APIResponse.conflict("该服务类型名称已存在")

        # 创建新服务类型
        service_type = ServiceType(
            name=type_data.name,
            description=type_data.description
        )
        
        self.db.add(service_type)
        self.db.commit()
        self.db.refresh(service_type)
        
        return APIResponse.success(
            data=service_type.to_dict(),
            message="服务类型创建成功"
        )

    def get_service_type_by_uuid(self, type_uuid: str) -> Optional[Tuple[ServiceTypeResponse, int]]:
        """根据UUID获取服务类型信息
        
        Args:
            type_uuid: 服务类型UUID字符串
            
        Returns:
            Optional[Tuple[ServiceTypeResponse, int]]: 包含服务类型信息的响应体和HTTP状态码，如果未找到则返回None
        """
        type_id = ServiceType.get_id_by_uuid(self.db, type_uuid)
        if not type_id:
            return APIResponse.not_found("未找到该服务类型")
            
        service_type = self.db.query(ServiceType).filter(ServiceType.id == type_id).first()
        return APIResponse.success(data=service_type.to_dict())

    def get_all_service_types(self) -> List[ServiceTypeRead]:
        """获取所有服务类型列表
        
        Returns:
            服务类型对象列表
        """
        service_types = self.db.query(ServiceType).all()
        return [ServiceTypeRead.model_validate(st) for st in service_types]

    def update_service_type(self, type_uuid: str, type_data: ServiceTypeUpdate) -> Tuple[ServiceTypeResponse, int]:
        """更新服务类型信息
        
        Args:
            type_uuid: 服务类型UUID字符串
            type_data: 包含更新信息的DTO
            
        Returns:
            Tuple[ServiceTypeResponse, int]: 包含操作结果的响应体和HTTP状态码
        """
        type_id = ServiceType.get_id_by_uuid(self.db, type_uuid)
        if not type_id:
            return APIResponse.not_found("未找到该服务类型")
            
        service_type = self.db.query(ServiceType).filter(ServiceType.id == type_id).first()
        if not service_type:
            return APIResponse.not_found("未找到该服务类型")
            
        if type_data.name:
            # 检查新名称是否已被其他服务类型使用
            existing_type = self.db.query(ServiceType).filter(
                ServiceType.name == type_data.name,
                ServiceType.id != type_id
            ).first()
            
            if existing_type:
                return APIResponse.conflict("该服务类型名称已被使用")
                
            service_type.name = type_data.name
            
        if type_data.description:
            service_type.description = type_data.description
            
        self.db.commit()
        self.db.refresh(service_type)
        
        return APIResponse.success(
            data=service_type.to_dict(),
            message="服务类型更新成功"
        )

    def delete_service_type(self, type_uuid: str) -> Tuple[ServiceTypeResponse, int]:
        """删除服务类型
        
        Args:
            type_uuid: 服务类型UUID字符串
            
        Returns:
            Tuple[ServiceTypeResponse, int]: 包含操作结果的响应体和HTTP状态码
        """
        type_id = ServiceType.get_id_by_uuid(self.db, type_uuid)
        if not type_id:
            return APIResponse.not_found("未找到该服务类型")
            
        service_type = self.db.query(ServiceType).filter(ServiceType.id == type_id).first()
        if not service_type:
            return APIResponse.not_found("未找到该服务类型")
            
        self.db.delete(service_type)
        self.db.commit()
        
        return APIResponse.success(message="服务类型删除成功")
