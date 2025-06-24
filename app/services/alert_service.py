"""告警服务模块"""
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from ..models.alert import Alert
from ..schemas.alert_schema import (
    AlertCreateRequest,
    AlertUpdateRequest,
    AlertResponse
)
from ..utils.response import APIResponse

class AlertService:
    """告警服务类
    
    该类封装了告警的创建、查询、更新和删除等操作，
    通过数据库会话与持久层交互。
    """
    
    def __init__(self, db: Session):
        """初始化AlertService实例
        
        Args:
            db (Session): SQLAlchemy数据库会话实例
        """
        self.db = db

    def create_alert(self, alert_data: AlertCreateRequest) -> Tuple[APIResponse, int]:
        """创建新告警
        
        Args:
            alert_data (AlertCreateRequest): 包含告警数据的创建数据传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码

        Raises:
            ValueError: 当告警数据验证失败时
            SQLAlchemyError: 当数据库操作失败时
        """
        try:            
            # 创建告警实例
            alert = Alert(
                user_id=alert_data.user_id,
                service_order_id=alert_data.service_order_id,
                alert_type=alert_data.alert_type,
                message=alert_data.message,
                severity=alert_data.severity
            )
            
            self.db.add(alert)
            self.db.commit()
            self.db.refresh(alert)
            
            return APIResponse.created(
                data=AlertResponse.model_validate(alert).model_dump(),
                message="告警创建成功"
            )
        except SQLAlchemyError as e:
            self.db.rollback()
            return APIResponse.server_error(message=f'数据库创建告警操作失败: {str(e)}')

    def get_alert_by_uuid(self, alert_uuid: str) -> Optional[Tuple[APIResponse, int]]:
        """根据告警UUID查询告警详情
        
        Args:
            alert_uuid (str): 告警的唯一标识符

        Returns:
            Optional[Tuple[APIResponse, int]]: 
                成功时返回包含告警详情的响应元组,
                告警不存在时返回None

        Note:
            当告警不存在时,返回的APIResponse会包含404状态码
        """
        try:
            alert_id = Alert.get_id_by_uuid(self.db, alert_uuid)
            if not alert_id:
                return APIResponse.not_found("未找到该告警, 请检查UUID是否正确")
            
            alert = self.db.query(Alert).filter(
                Alert.id == alert_id
            ).first()
            
            if not alert:
                return APIResponse.not_found("未找到该告警")
                
            return APIResponse.success(
                data=AlertResponse.model_validate(alert).model_dump()
            )
        except SQLAlchemyError as e:
            return APIResponse.server_error(message=f'数据库通过uuid获取告警操作失败: {str(e)}')

    def get_all_alerts(self) -> Optional[Tuple[APIResponse, int]]:
        """获取系统中所有告警信息
        
        Returns:
            Optional[Tuple[APIResponse, int]]: 
                成功时返回所有告警信息的响应元组,
                告警列表为空时返回None
                
            APIResponse: 包含操作结果的JSON响应对象
            int: HTTP状态码
        """
        try:
            alerts = self.db.query(Alert).all()
            data_list = [AlertResponse.model_validate(alert).model_dump() for alert in alerts]
            return APIResponse.success(data={index: value for index, value in enumerate(data_list)}) if data_list else None
        except SQLAlchemyError as e:
            return APIResponse.server_error(message=f'数据库获取所有告警操作失败: {str(e)}')


    def update_alert(self, alert_uuid: str, alert_data: AlertUpdateRequest) -> Tuple[APIResponse, int]:
        """更新指定告警的信息
        
        Args:
            alert_uuid (str): 要更新的告警UUID
            alert_data (AlertUpdateRequest): 包含更新数据的传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码
        """
        try:
            alert_id = Alert.get_id_by_uuid(self.db, alert_uuid)
            if not alert_id:
                return APIResponse.not_found("未找到该告警, 请检查UUID是否正确")
            
            alert = self.db.query(Alert).filter(
                Alert.id == alert_id
            ).first()
            
            if not alert:
                return APIResponse.not_found("未找到该告警")
                
            # 更新可修改字段
            if alert_data.message is not None:
                alert.message = alert_data.message
                
            if alert_data.severity is not None:
                alert.severity = alert_data.severity
                
            if alert_data.alert_type is not None:
                alert.alert_type = alert_data.alert_type
                
            if alert_data.resolved_at is not None:
                alert.resolved_at = alert_data.resolved_at
                
            self.db.commit()
            self.db.refresh(alert)
            
            return APIResponse.success(
                data=AlertResponse.model_validate(alert).model_dump(),
                message="告警更新成功"
            )
        except SQLAlchemyError as e:
            self.db.rollback()
            return APIResponse.server_error(message=f'数据库更新告警操作失败: {str(e)}')

    def delete_alert(self, alert_uuid: str) -> Tuple[APIResponse, int]:
        """从系统中永久删除指定告警
        
        Args:
            alert_uuid (str): 要删除的告警UUID

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码

        Warning:
            此操作不可逆,会永久删除告警数据
        """
        try:
            alert_id = Alert.get_id_by_uuid(self.db, alert_uuid)
            if not alert_id:
                return APIResponse.not_found("未找到该告警, 请检查UUID是否正确")
            
            alert = self.db.query(Alert).filter(
                Alert.id == alert_id
            ).first()
            
            if not alert:
                return APIResponse.not_found("未找到该告警")
                
            self.db.delete(alert)
            self.db.commit()
            
            return APIResponse.success(message="告警删除成功")
        except SQLAlchemyError as e:
            self.db.rollback()
            return APIResponse.server_error(message=f'数据库删除告警操作失败: {str(e)}')
