# app/services/service_order_service.py
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from ..models.service_order import ServiceOrder
from ..schemas.service_order_schema import (
    ServiceOrderCreateRequest,
    ServiceOrderUpdateRequest, 
    ServiceOrderResponse
)
from ..utils.response import APIResponse

class ServiceOrderService:
    """提供服务订单相关操作的业务逻辑服务
    
    该类封装了服务订单的创建、查询、更新和删除等操作，
    通过数据库会话与持久层交互。
    """
    def __init__(self, db: Session):
        """初始化ServiceOrderService实例
        
        Args:
            db (Session): SQLAlchemy数据库会话实例
        """
        self.db = db

    def create_service_order(self, service_order_data: ServiceOrderCreateRequest) -> Tuple[APIResponse, int]:
        """创建新服务订单
        
        Args:
            service_order_data (ServiceOrderCreateRequest): 包含订单数据的创建数据传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码

        Raises:
            SQLAlchemyError: 当数据库操作失败时
        """
        try:
            # 创建订单实例
            order = ServiceOrder(
                customer_id=service_order_data.customer_id,
                companion_id=service_order_data.companion_id,
                service_type_id=service_order_data.service_type_id,
                order_status_id=service_order_data.order_status_id,
                scheduled_time=service_order_data.scheduled_time,
                duration_minutes=service_order_data.duration_minutes,
                address=service_order_data.address
            )
            
            self.db.add(order)
            self.db.commit()
            self.db.refresh(order)
            
            return APIResponse.created(
                data=ServiceOrderResponse.model_validate(order).model_dump(),
                message="订单创建成功"
            )
        except SQLAlchemyError as e:
            self.db.rollback()
            return APIResponse.server_error(message=f'数据库创建服务订单操作失败: {str(e)}')

    def get_service_order_by_uuid(self, service_order_uuid: str) -> Optional[Tuple[APIResponse, int]]:
        """根据订单UUID查询订单详情
        
        Args:
            service_order_uuid (str): 订单的唯一标识符

        Returns:
            Optional[Tuple[APIResponse, int]]: 
                成功时返回包含订单详情的响应元组,
                订单不存在时返回None

        Note:
            当订单不存在时,返回的APIResponse会包含404状态码
        """
        try:
            service_order_id = ServiceOrder.get_id_by_uuid(self.db, service_order_uuid)
            if not service_order_id:
                return APIResponse.not_found("未找到该订单, 请检查UUID是否正确")
            
            service_order = self.db.query(ServiceOrder).filter(
                ServiceOrder.id == service_order_id
            ).first()
            
            if not service_order:
                return APIResponse.not_found("未找到该订单")
                
            return APIResponse.success(
                data=ServiceOrderResponse.model_validate(service_order).model_dump()
            )
        except SQLAlchemyError as e:
            return APIResponse.server_error(message=f'数据库通过uuid获取服务订单操作失败: {str(e)}')

    def get_all_service_orders(self) -> Optional[Tuple[APIResponse, int]]:
        """获取系统中所有订单信息
        
        Returns:
            Optional[Tuple[APIResponse, int]]: 
                成功时返回包含所有订单信息的响应元组,
                订单列表为空时返回None
        """
        try:
            service_orders = self.db.query(ServiceOrder).all()
            data_list = [ServiceOrderResponse.model_validate(service_order).model_dump() for service_order in service_orders]
            return APIResponse.success(data={index: value for index, value in enumerate(data_list)}) if data_list else None
        except SQLAlchemyError as e:
            return APIResponse.server_error(message=f'数据库获取所有服务订单操作失败: {str(e)}')


    def update_service_order(self, service_order_uuid: str, service_order_data: ServiceOrderUpdateRequest) -> Tuple[APIResponse, int]:
        """更新指定订单的信息
        
        Args:
            service_order_uuid (str): 要更新的订单UUID
            service_order_data (ServiceOrderUpdateRequest): 包含更新数据的传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码
        """
        try:
            service_order_id = ServiceOrder.get_id_by_uuid(self.db, service_order_uuid)
            if not service_order_id:
                return APIResponse.not_found("未找到该订单, 请检查UUID是否正确")
            
            service_order = self.db.query(ServiceOrder).filter(
                ServiceOrder.id == service_order_id
            ).first()
            
            if not service_order:
                return APIResponse.not_found("未找到该订单")
                
            # 更新可修改字段
            if service_order_data.duration_minutes is not None:
                service_order.duration_minutes = service_order_data.duration_minutes
                
            if service_order_data.address is not None:
                service_order.address = service_order_data.address
                
            if service_order_data.companion_id is not None:
                service_order.companion_id = service_order_data.companion_id
                
            if service_order_data.service_type_id is not None:
                service_order.service_type_id = service_order_data.service_type_id
                
            if service_order_data.order_status_id is not None:
                service_order.order_status_id = service_order_data.order_status_id
                
            self.db.commit()
            self.db.refresh(service_order)
            
            return APIResponse.success(
                data=ServiceOrderResponse.model_validate(service_order).model_dump(),
                message="订单更新成功"
            )
        except SQLAlchemyError as e:
            self.db.rollback()
            return APIResponse.server_error(message=f'数据库更新服务订单操作失败: {str(e)}')

    def delete_service_order(self, service_order_uuid: str) -> Tuple[APIResponse, int]:
        """从系统中永久删除指定订单
        
        Args:
            service_order_uuid (str): 要删除的订单UUID

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码

        Warning:
            此操作不可逆,会永久删除订单数据
        """
        try:
            service_order_id = ServiceOrder.get_id_by_uuid(self.db, service_order_uuid)
            if not service_order_id:
                return APIResponse.not_found("未找到该订单, 请检查UUID是否正确")
            
            service_order = self.db.query(ServiceOrder).filter(
                ServiceOrder.id == service_order_id
            ).first()
            
            if not service_order:
                return APIResponse.not_found("未找到该订单")
                
            self.db.delete(service_order)
            self.db.commit()
            
            return APIResponse.success(message="订单删除成功")
        except SQLAlchemyError as e:
            self.db.rollback()
            return APIResponse.server_error(message=f'数据库删除服务订单操作失败: {str(e)}')
