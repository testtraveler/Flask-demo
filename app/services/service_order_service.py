# app/services/service_order_service.py
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from ..models.service_order import ServiceOrder
from ..schemas.service_order_schema import (
    ServiceOrderCreate,
    ServiceOrderUpdate, 
    ServiceOrderRead,
    ServiceOrderResponse
)
from ..utils.response import APIResponse
from ..utils.validation import validate_service_order_time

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

    def create_service_order(self, service_order_data: ServiceOrderCreate) -> Tuple[APIResponse, int]:
        """创建新服务订单
        
        Args:
            service_order_data (ServiceOrderCreate): 包含订单数据的创建数据传输对象

        Returns:
            Tuple[ServiceOrderResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                ServiceOrderResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码(201表示成功，400表示验证错误，409表示冲突)
        """
        # 先创建订单实例(获取created_at)
        order = ServiceOrder(
            customer_id=service_order_data.customer_id,
            companion_id=service_order_data.companion_id,
            service_type_id=service_order_data.service_type_id,
            order_status_id=service_order_data.order_status_id,
            scheduled_time=service_order_data.scheduled_time,
            duration_minutes=service_order_data.duration_minutes,
            address=service_order_data.address
        )

        # 验证订单时间是否合法(使用created_at作为start_time)
        if not validate_service_order_time(order.created_at, service_order_data.scheduled_time):
            return APIResponse.validation_error("预定时间必须晚于创建时间")
        
        self.db.add(order)
        self.db.commit()
        self.db.refresh(order)
        
        return APIResponse.created(
            data=order.to_dict(),
            message="订单创建成功"
        ), 201

    def get_service_order_by_uuid(self, service_order_uuid: str) -> Optional[Tuple[APIResponse, int]]:
        """根据订单UUID查询订单详情
        
        Args:
            service_order_uuid (str): 订单的唯一标识符

        Returns:
            Optional[Tuple[ServiceOrderResponse, int]]: 
                成功时返回包含订单详情的响应元组，
                订单不存在时返回None
        """
        service_order = self.db.query(ServiceOrder).filter(ServiceOrder.uuid == service_order_uuid).first()
        if not service_order:
            return APIResponse.not_found("未找到该订单")
            
        return APIResponse.success(data=service_order.to_dict())

    def get_all_service_orders(self) -> List[ServiceOrderRead]:
        """获取系统中所有订单列表
        
        Returns:
            List[ServiceOrderRead]: 包含所有订单信息的列表，
                每个元素都是ServiceOrderRead模式的Pydantic模型实例
        """
        service_orders = self.db.query(ServiceOrder).all()
        return [ServiceOrderRead.model_validate(service_order) for service_order in service_orders]

    def update_service_order(self, service_order_uuid: str, service_order_data: ServiceOrderUpdate) -> Tuple[APIResponse, int]:
        """更新指定订单的信息
        
        Args:
            service_order_uuid (str): 要更新的订单UUID
            service_order_data (ServiceOrderUpdate): 包含更新数据的传输对象

        Returns:
            Tuple[ServiceOrderResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                ServiceOrderResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码(200表示成功，400表示验证错误，404表示未找到，409表示冲突)
        """
        service_order = self.db.query(ServiceOrder).filter(ServiceOrder.uuid == service_order_uuid).first()
        if not service_order:
            return APIResponse.not_found("未找到该订单")
            
        if service_order_data.scheduled_time:
            if not validate_service_order_time(service_order.created_at, service_order_data.scheduled_time):
                return APIResponse.validation_error("预定时间必须晚于创建时间")
            service_order.scheduled_time = service_order_data.scheduled_time
            
        if service_order_data.duration_minutes:
            service_order.duration_minutes = service_order_data.duration_minutes
            
        if service_order_data.address:
            service_order.address = service_order_data.address
            
        if service_order_data.companion_id:
            service_order.companion_id = service_order_data.companion_id
            
        if service_order_data.service_type_id:
            service_order.service_type_id = service_order_data.service_type_id
            
        if service_order_data.order_status_id:
            service_order.order_status_id = service_order_data.order_status_id
            
        self.db.commit()
        self.db.refresh(service_order)
        
        return APIResponse.success(
            data=service_order.to_dict(),
            message="订单更新成功"
        ), 200

    def delete_service_order(self, service_order_uuid: str) -> Tuple[APIResponse, int]:
        """从系统中永久删除指定订单
        
        Args:
            service_order_uuid (str): 要删除的订单UUID

        Returns:
            Tuple[ServiceOrderResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                ServiceOrderResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码(200表示成功，404表示未找到)

        Warning:
            此操作不可逆，会永久删除订单数据
        """
        service_order = self.db.query(ServiceOrder).filter(ServiceOrder.uuid == service_order_uuid).first()
        if not service_order:
            return APIResponse.not_found("未找到该订单")
            
        self.db.delete(service_order)
        self.db.commit()
        
        return APIResponse.success(message="订单删除成功")
