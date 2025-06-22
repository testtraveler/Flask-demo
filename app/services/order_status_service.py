"""订单状态相关业务逻辑服务"""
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
from ..utils.validation import validate_service_order_status

class OrderStatusService:
    """提供订单状态相关操作的业务逻辑服务
    
    该类封装了订单状态的创建、查询、更新和删除等操作，
    通过数据库会话与持久层交互。
    """
    def __init__(self, db: Session):
        """初始化OrderStatusService实例
        
        Args:
            db (Session): SQLAlchemy数据库会话实例
        """
        self.db = db

    def create_order_status(self, status_data: OrderStatusCreate) -> Tuple[APIResponse, int]:
        """创建新订单状态
        
        Args:
            status_data (OrderStatusCreate): 包含订单状态信息的创建数据传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码(201表示成功，400表示验证错误，409表示冲突)
        """
        # 验证订单状态是否合法
        if not validate_service_order_status(status_data.status):
            return APIResponse.validation_error("无效的订单状态名称")

        # 创建新订单状态
        order_status = OrderStatus(status=status_data.status)
        
        self.db.add(order_status)
        self.db.commit()
        self.db.refresh(order_status)
        
        return APIResponse.created(
            data=order_status.to_dict(),
            message="订单状态创建成功"
        )

    def get_order_status_by_uuid(self, status_uuid: str) -> Tuple[APIResponse, int]:
        """根据订单状态UUID查询详情
        
        Args:
            status_uuid (str): 订单状态的唯一标识符

        Returns:
            Tuple[APIResponse, int]: 
                成功时返回包含订单状态详情的响应元组，
                订单状态不存在时返回404状态码
        """
        order_status_id = OrderStatus.get_id_by_uuid(self.db, status_uuid)
        if not order_status_id:
            return APIResponse.not_found("未找到该订单状态, 请检查UUID是否正确")
        
        order_status = self.db.query(OrderStatus).filter(OrderStatus.id == order_status_id).first()
        if not order_status:
            return APIResponse.not_found("未找到该订单状态")
            
        return APIResponse.success(data=order_status.to_dict())

    def get_all_order_statuses(self) -> List[OrderStatusRead]:
        """获取系统中所有订单状态列表
        
        Returns:
            List[OrderStatusRead]: 包含所有订单状态信息的列表，
                每个元素都是OrderStatusRead模式的Pydantic模型实例
        """
        order_statuses = self.db.query(OrderStatus).all()
        return [OrderStatusRead.model_validate(os) for os in order_statuses]

    def update_order_status(self, status_uuid: str, status_data: OrderStatusUpdate) -> Tuple[APIResponse, int]:
        """更新指定订单状态的信息
        
        Args:
            status_uuid (str): 要更新的订单状态UUID
            status_data (OrderStatusUpdate): 包含更新数据的传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码(200表示成功，400表示验证错误，404表示未找到，409表示冲突)
        """
        order_status_id = OrderStatus.get_id_by_uuid(self.db, status_uuid)
        if not order_status_id:
            return APIResponse.not_found("未找到该订单状态, 请检查UUID是否正确")
        
        order_status = self.db.query(OrderStatus).filter(OrderStatus.id == order_status_id).first()
        
        if not order_status:
            return APIResponse.not_found("未找到该订单状态")
            
        if status_data.status:
            if not validate_service_order_status(status_data.status):
                return APIResponse.validation_error("无效的订单状态名称")
                
            existing_status = self.db.query(OrderStatus).filter(
                OrderStatus.status == status_data.status,
                OrderStatus.id != order_status.id
            ).first()
            
            if existing_status:
                return APIResponse.conflict("该订单状态名称已被使用")
                
            order_status.status = status_data.status
            
        self.db.commit()
        self.db.refresh(order_status)
        
        return APIResponse.success(
            data=order_status.to_dict(),
            message="订单状态更新成功"
        )

    def delete_order_status(self, status_uuid: str) -> Tuple[APIResponse, int]:
        """从系统中永久删除指定订单状态
        
        Args:
            status_uuid (str): 要删除的订单状态UUID

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码(200表示成功，404表示未找到)

        Warning:
            此操作不可逆，会永久删除订单状态数据
        """
        order_status_id = OrderStatus.get_id_by_uuid(self.db, status_uuid)
        if not order_status_id:
            return APIResponse.not_found("未找到该订单状态, 请检查UUID是否正确")
        
        order_status = self.db.query(OrderStatus).filter(OrderStatus.id == order_status_id).first()
        
        if not order_status:
            return APIResponse.not_found("未找到该订单状态")
            
        self.db.delete(order_status)
        self.db.commit()
        
        return APIResponse.success(message="订单状态删除成功")
