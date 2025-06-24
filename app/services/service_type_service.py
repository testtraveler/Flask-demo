"""服务类型相关业务逻辑服务"""
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from ..models.service_type import ServiceType
from ..schemas.service_type_schema import (
    ServiceTypeCreateRequest,
    ServiceTypeUpdateRequest, 
    ServiceTypeResponse
)
from ..utils.response import APIResponse
from ..utils.validation import validate_service_type

class ServiceTypeService:
    """提供服务类型相关操作的业务逻辑服务
    
    该类封装了服务类型的创建、查询、更新和删除等操作，
    通过数据库会话与持久层交互。
    """
    def __init__(self, db: Session):
        """初始化ServiceTypeService实例
        
        Args:
            db (Session): SQLAlchemy数据库会话实例
        """
        self.db = db

    def create_service_type(self, service_type_data: ServiceTypeCreateRequest) -> Tuple[APIResponse, int]:
        """创建新服务类型
        
        Args:
            service_type_data (ServiceTypeCreateRequest): 包含服务类型信息的创建数据传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码

        Raises:
            ValueError: 当服务类型名称验证失败时
        """
        try:
            # 验证服务类型是否合法
            if not validate_service_type(service_type_data.name):
                return APIResponse.validation_error("无效的服务类型名称")

            # 检查服务类型是否已存在
            existing_type = self.db.query(ServiceType).filter(
                ServiceType.name == service_type_data.name
            ).first()
            
            if existing_type:
                return APIResponse.conflict("该服务类型已存在")

            # 创建新服务类型
            service_type = ServiceType(name=service_type_data.name, description=service_type_data.description)
            
            self.db.add(service_type)
            self.db.commit()
            self.db.refresh(service_type)
            
            return APIResponse.created(
                data=ServiceTypeResponse.model_validate(service_type).model_dump(),
                message="服务类型创建成功"
            )
        except SQLAlchemyError as e:
            self.db.rollback()
            return APIResponse.server_error(message=f'数据库创建服务类型操作失败: {str(e)}')

    def get_service_type_by_uuid(self, type_uuid: str) -> Optional[Tuple[APIResponse, int]]:
        """根据服务类型UUID查询详情
        
        Args:
            type_uuid (str): 服务类型的唯一标识符

        Returns:
            Optional[Tuple[APIResponse, int]]: 
                成功时返回包含服务类型详情的响应元组,
                服务类型不存在时返回None

        Note:
            当服务类型不存在时,返回的APIResponse会包含404状态码
        """
        try:
            service_type_id = ServiceType.get_id_by_uuid(self.db, type_uuid)
            if not service_type_id:
                return APIResponse.not_found("未找到该服务类型, 请检查UUID是否正确")
                
            service_type = self.db.query(ServiceType).filter(
                ServiceType.id == service_type_id
            ).first()
            
            if not service_type:
                return APIResponse.not_found("未找到该服务类型")
                
            return APIResponse.success(data=ServiceTypeResponse.model_validate(service_type).model_dump())
        except SQLAlchemyError as e:
            return APIResponse.server_error(message=f'数据库通过uuid获取服务类型操作失败: {str(e)}')

    def get_all_service_types(self) -> Optional[Tuple[APIResponse, int]]:
        """获取系统中所有服务类型信息
        
        Returns:
            Optional[Tuple[APIResponse, int]]: 
                成功时返回包含所有服务类型信息的响应元组,
                服务类型列表为空时返回None
        """
        try:
            service_types = self.db.query(ServiceType).all()
            data_list = [ServiceTypeResponse.model_validate(st).model_dump() for st in service_types]
            return APIResponse.success(data={index: value for index, value in enumerate(data_list)}) if data_list else None
        except SQLAlchemyError as e:
            return APIResponse.server_error(message=f'数据库获取所有服务类型操作失败: {str(e)}')

    def update_service_type(self, type_uuid: str, type_data: ServiceTypeUpdateRequest) -> Tuple[APIResponse, int]:
        """更新指定服务类型的信息
        
        Args:
            type_uuid (str): 要更新的服务类型UUID
            type_data (ServiceTypeUpdateRequest): 包含更新数据的传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码
        """
        try:
            service_type_id = ServiceType.get_id_by_uuid(self.db, type_uuid)
            if not service_type_id:
                return APIResponse.not_found("未找到该服务类型, 请检查UUID是否正确")
                
            service_type = self.db.query(ServiceType).filter(
                ServiceType.id == service_type_id
            ).first()
            
            if not service_type:
                return APIResponse.not_found("未找到该服务类型")
                
            if type_data.name:
                if not validate_service_type(type_data.name):
                    return APIResponse.validation_error("无效的服务类型名称")
                    
                existing_type = self.db.query(ServiceType).filter(
                    ServiceType.name == type_data.name,
                    ServiceType.id != service_type_id
                ).first()
                
                if existing_type:
                    return APIResponse.conflict("该服务类型名称已被使用")
                    
                service_type.name = type_data.name
                service_type.description = type_data.description
                
            self.db.commit()
            self.db.refresh(service_type)
            
            return APIResponse.success(
                data=ServiceTypeResponse.model_validate(service_type).model_dump(),
                message="服务类型更新成功"
            )
        except SQLAlchemyError as e:
            self.db.rollback()
            return APIResponse.server_error(message=f'数据库更新服务类型操作失败: {str(e)}')

    def delete_service_type(self, type_uuid: str) -> Tuple[APIResponse, int]:
        """从系统中永久删除指定服务类型
        
        Args:
            type_uuid (str): 要删除的服务类型UUID

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码

        Warning:
            此操作不可逆,会永久删除服务类型数据
        """
        try:
            service_type_id = ServiceType.get_id_by_uuid(self.db, type_uuid)
            if not service_type_id:
                return APIResponse.not_found("未找到该服务类型, 请检查UUID是否正确")
                
            service_type = self.db.query(ServiceType).filter(
                ServiceType.id == service_type_id
            ).first()
            
            if not service_type:
                return APIResponse.not_found("未找到该服务类型")
                
            self.db.delete(service_type)
            self.db.commit()
            
            return APIResponse.success(message="服务类型删除成功")
        except SQLAlchemyError as e:
            self.db.rollback()
            return APIResponse.server_error(message=f'数据库删除服务类型操作失败: {str(e)}')
