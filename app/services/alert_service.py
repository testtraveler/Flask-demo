"""告警服务模块"""
from typing import Optional, Tuple
from sqlalchemy.orm import Session
from ..models.alert import Alert
from ..schemas.alert_schema import (
    AlertCreate,
    AlertUpdate,
    AlertRead,
    AlertResponse
)
from ..utils.response import APIResponse

class AlertService:
    """告警服务类"""
    
    def __init__(self, db: Session):
        """初始化AlertService实例
        
        Args:
            db (Session): SQLAlchemy数据库会话实例
        """
        self.db = db

    def create_alert(self, alert_data: AlertCreate) -> Tuple[APIResponse, int]:
        """创建新告警
        
        Args:
            alert_data (AlertCreate): 包含告警数据的创建数据传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
        """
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
            data=alert.to_dict(),
            message="告警创建成功"
        )

    def get_alert_by_uuid(self, alert_uuid: str) -> Optional[Tuple[APIResponse, int]]:
        """根据告警UUID查询告警详情
        
        Args:
            alert_uuid (str): 告警的唯一标识符

        Returns:
            Optional[Tuple[APIResponse, int]]: 
                成功时返回包含告警详情的响应元组，
                告警不存在时返回None
        """
        alert_id = Alert.get_id_by_uuid(self.db, alert_uuid)
        if not alert_id:
            return APIResponse.not_found("未找到该告警, 请检查UUID是否正确")
        
        alert = self.db.query(Alert).filter(Alert.id == alert_id).first()
        if not alert:
            return APIResponse.not_found("未找到该告警")
            
        return APIResponse.success(data=alert.to_dict())

    def get_all_alerts(self) -> list[AlertRead]:
        """获取系统中所有告警列表
        
        Returns:
            list[AlertRead]: 包含所有告警信息的列表，
                每个元素都是AlertRead模式的Pydantic模型实例
        """
        alerts = self.db.query(Alert).all()
        return [AlertRead.model_validate(alert) for alert in alerts]

    def update_alert(self, alert_uuid: str, alert_data: AlertUpdate) -> Tuple[APIResponse, int]:
        """更新指定告警的信息
        
        Args:
            alert_uuid (str): 要更新的告警UUID
            alert_data (AlertUpdate): 包含更新数据的传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
        """
        alert_id = Alert.get_id_by_uuid(self.db, alert_uuid)
        if not alert_id:
            return APIResponse.not_found("未找到该告警, 请检查UUID是否正确")
        
        alert = self.db.query(Alert).filter(Alert.id == alert_id).first()
        if not alert:
            return APIResponse.not_found("未找到该告警")
            
        if alert_data.message:
            alert.message = alert_data.message
            
        if alert_data.severity:
            alert.severity = alert_data.severity
            
        if alert_data.alert_type:
            alert.alert_type = alert_data.alert_type
            
        if alert_data.resolved_at:
            alert.resolved_at = alert_data.resolved_at
            
        self.db.commit()
        self.db.refresh(alert)
        
        return APIResponse.success(
            data=alert.to_dict(),
            message="告警更新成功"
        )

    def delete_alert(self, alert_uuid: str) -> Tuple[APIResponse, int]:
        """从系统中永久删除指定告警
        
        Args:
            alert_uuid (str): 要删除的告警UUID

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
        """
        alert_id = Alert.get_id_by_uuid(self.db, alert_uuid)
        if not alert_id:
            return APIResponse.not_found("未找到该告警, 请检查UUID是否正确")
        
        alert = self.db.query(Alert).filter(Alert.id == alert_id).first()
        if not alert:
            return APIResponse.not_found("未找到该告警")
            
        self.db.delete(alert)
        self.db.commit()
        
        return APIResponse.success(message="告警删除成功")
