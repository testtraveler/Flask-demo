"""订单状态服务模块"""
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from ..models.order_status import OrderStatus
from ..schemas.order_status_schema import (
    OrderStatusCreate,
    OrderStatusUpdate,
    OrderStatusRead,
    OrderStatusResponse
)
from ..utils.response import APIResponse

class OrderStatusService:
    def __init__(self, db: Session):
        self.db = db

    def create_order_status(self, status_data: OrderStatusCreate) -> Tuple[OrderStatusResponse, int]:
        """创建新订单状态
        
        Args:
            status_data: 包含状态信息的创建DTO
            
        Returns:
            Tuple[OrderStatusResponse, int]: 包含操作结果的响应体和HTTP状态码
        """
        # 创建新状态
        order_status = OrderStatus(status=status_data.status)
        
        self.db.add(order_status)
        self.db.commit()
        self.db.refresh(order_status)
        
        return APIResponse.success(
            data=order_status.to_dict(),
            message="状态创建成功"
        )

    def get_order_status_by_uuid(self, status_uuid: str) -> Optional[Tuple[OrderStatusResponse, int]]:
        """根据UUID获取订单状态信息
        
        Args:
            status_uuid: 状态UUID字符串
            
        Returns:
            Optional[Tuple[OrderStatusResponse, int]]: 包含状态信息的响应体和HTTP状态码，如果未找到则返回None
        """
        status_id = OrderStatus.get_id_by_uuid(self.db, status_uuid)
        if not status_id:
            return APIResponse.not_found("未找到该状态")
            
        order_status = self.db.query(OrderStatus).filter(OrderStatus.id == status_id).first()
        return APIResponse.success(data=order_status.to_dict())

    def get_all_order_statuses(self) -> List[OrderStatusRead]:
        """获取所有订单状态列表
        
        Returns:
            状态对象列表
        """
        statuses = self.db.query(OrderStatus).all()
        return [OrderStatusRead.model_validate(status) for status in statuses]

    def update_order_status(self, status_uuid: str, status_data: OrderStatusUpdate) -> Tuple[OrderStatusResponse, int]:
        """更新订单状态信息
        
        Args:
            status_uuid: 状态UUID字符串
            status_data: 包含更新信息的DTO
            
        Returns:
            Tuple[OrderStatusResponse, int]: 包含操作结果的响应体和HTTP状态码
        """
        status_id = OrderStatus.get_id_by_uuid(self.db, status_uuid)
        if not status_id:
            return APIResponse.not_found("未找到该状态")
            
        order_status = self.db.query(OrderStatus).filter(OrderStatus.id == status_id).first()
        if not order_status:
            return APIResponse.not_found("未找到该状态")
            
        if status_data.status:
            order_status.status = status_data.status
            
        self.db.commit()
        self.db.refresh(order_status)
        
        return APIResponse.success(
            data=order_status.to_dict(),
            message="状态更新成功"
        )

    def delete_order_status(self, status_uuid: str) -> Tuple[OrderStatusResponse, int]:
        """删除订单状态
        
        Args:
            status_uuid: 状态UUID字符串
            
        Returns:
            Tuple[OrderStatusResponse, int]: 包含操作结果的响应体和HTTP状态码
        """
        status_id = OrderStatus.get_id_by_uuid(self.db, status_uuid)
        if not status_id:
            return APIResponse.not_found("未找到该状态")
            
        order_status = self.db.query(OrderStatus).filter(OrderStatus.id == status_id).first()
        if not order_status:
            return APIResponse.not_found("未找到该状态")
            
        self.db.delete(order_status)
        self.db.commit()
        
        return APIResponse.success(message="状态删除成功")
