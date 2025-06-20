# app/services/service_order_service.py
from datetime import datetime
from typing import Optional
from sqlalchemy.orm import Session
from ..models.service_order import ServiceOrder
from ..schemas.service_order_schema import (
    ServiceOrderCreate,
    ServiceOrderUpdate,
    ServiceOrderRead,
    ServiceOrderResponse
)
from ..utils.response import APIResponse
from .user_service import UserService
from .companion_service import CompanionService
from .pet_service import PetService

class ServiceOrderService:
    def __init__(self, db: Session):
        self.db = db
        self.user_service = UserService(db)
        self.companion_service = CompanionService(db)
        self.pet_service = PetService(db)

    def create_order(self, order_data: ServiceOrderCreate) -> ServiceOrderResponse:
        """创建新服务订单
        
        Args:
            order_data: 包含订单信息的创建DTO
            
        Returns:
            包含操作结果的ServiceOrderResponse
        """
        # 验证用户是否存在
        user_response = self.user_service.get_user_by_id(order_data.user_id)
        if not user_response.success:
            return APIResponse.validation_error("指定的用户不存在")

        # 验证陪伴者是否存在
        companion_response = self.companion_service.get_companion_by_id(order_data.companion_id)
        if not companion_response.success:
            return APIResponse.validation_error("指定的陪伴者不存在")

        # 验证宠物是否存在
        pet_response = self.pet_service.get_pet_by_id(order_data.pet_id)
        if not pet_response.success:
            return APIResponse.validation_error("指定的宠物不存在")

        # 检查时间冲突
        conflicting_order = self.db.query(ServiceOrder).filter(
            ServiceOrder.companion_id == order_data.companion_id,
            ServiceOrder.start_time < order_data.end_time,
            ServiceOrder.end_time > order_data.start_time
        ).first()

        if conflicting_order:
            return APIResponse.conflict("该时间段内陪伴者已有其他预约")

        # 创建订单
        order = ServiceOrder(
            user_id=order_data.user_id,
            companion_id=order_data.companion_id,
            pet_id=order_data.pet_id,
            service_type_id=order_data.service_type_id,
            start_time=order_data.start_time,
            end_time=order_data.end_time,
            status='pending',
            special_requests=order_data.special_requests
        )
        
        self.db.add(order)
        self.db.commit()
        self.db.refresh(order)
        
        return APIResponse.success(
            data=ServiceOrderRead.model_validate(order),
            message="服务订单创建成功"
        )

    def get_order_by_id(self, order_id: int) -> Optional[ServiceOrderResponse]:
        """根据ID获取订单信息
        
        Args:
            order_id: 订单ID
            
        Returns:
            包含订单信息的ServiceOrderResponse或None
        """
        order = self.db.query(ServiceOrder).filter(ServiceOrder.id == order_id).first()
        
        if not order:
            return APIResponse.not_found("未找到该订单")
            
        return APIResponse.success(data=ServiceOrderRead.model_validate(order))

    def update_order_status(self, order_id: int, new_status: str) -> ServiceOrderResponse:
        """更新订单状态
        
        Args:
            order_id: 订单ID
            new_status: 新状态
            
        Returns:
            包含操作结果的ServiceOrderResponse
        """
        order = self.db.query(ServiceOrder).filter(ServiceOrder.id == order_id).first()
        
        if not order:
            return APIResponse.not_found("未找到该订单")
            
        # 验证状态转换是否合法
        valid_transitions = {
            'pending': ['confirmed', 'cancelled'],
            'confirmed': ['in_progress', 'cancelled'],
            'in_progress': ['completed', 'cancelled'],
            'completed': [],
            'cancelled': []
        }
        
        if new_status not in valid_transitions.get(order.status, []):
            return APIResponse.validation_error(f"不能从{order.status}状态转换为{new_status}状态")
            
        order.status = new_status
        if new_status == 'completed':
            order.completed_at = datetime.now()
            
        self.db.commit()
        self.db.refresh(order)
        
        return APIResponse.success(
            data=ServiceOrderRead.model_validate(order),
            message="订单状态更新成功"
        )

    def get_user_orders(self, user_id: int) -> list[ServiceOrderRead]:
        """获取用户的所有订单
        
        Args:
            user_id: 用户ID
            
        Returns:
            订单列表
        """
        orders = self.db.query(ServiceOrder).filter(
            ServiceOrder.user_id == user_id
        ).order_by(ServiceOrder.start_time.desc()).all()
        
        return [ServiceOrderRead.model_validate(order) for order in orders]

    def get_companion_orders(self, companion_id: int) -> list[ServiceOrderRead]:
        """获取陪伴者的所有订单
        
        Args:
            companion_id: 陪伴者ID
            
        Returns:
            订单列表
        """
        orders = self.db.query(ServiceOrder).filter(
            ServiceOrder.companion_id == companion_id
        ).order_by(ServiceOrder.start_time.desc()).all()
        
        return [ServiceOrderRead.model_validate(order) for order in orders]
