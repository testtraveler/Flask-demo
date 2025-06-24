"""健康指标相关业务逻辑服务"""
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from ..models.health_metric import HealthMetric
from ..schemas.health_metric_schema import (
    HealthMetricCreateRequest,
    HealthMetricUpdateRequest, 
    HealthMetricResponse
)
from ..utils.response import APIResponse

class HealthMetricService:
    """提供健康指标相关操作的业务逻辑服务
    
    该类封装了健康指标的创建、查询、更新和删除等操作，
    通过数据库会话与持久层交互。
    """
    def __init__(self, db: Session):
        """初始化HealthMetricService实例
        
        Args:
            db (Session): SQLAlchemy数据库会话实例
        """
        self.db = db

    def create_health_metric(self, metric_data: HealthMetricCreateRequest) -> Tuple[APIResponse, int]:
        """创建新健康指标记录
        
        Args:
            metric_data (HealthMetricCreateRequest): 包含健康指标数据的创建数据传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码

        Raises:
            ValueError: 当健康指标数据验证失败时
            SQLAlchemyError: 当数据库操作失败时
        """
        try:
            # 创建健康指标实例
            metric = HealthMetric(
                user_id=metric_data.user_id,
                device_id=metric_data.device_id,
                heart_rate=metric_data.heart_rate,
                systolic_pressure=metric_data.systolic_pressure,
                diastolic_pressure=metric_data.diastolic_pressure,
                fall_detected=metric_data.fall_detected
            )
            
            self.db.add(metric)
            self.db.commit()
            self.db.refresh(metric)
            
            return APIResponse.created(
                data=HealthMetricResponse.model_validate(metric).model_dump(),
                message="健康指标记录创建成功"
            )
        except SQLAlchemyError as e:
            self.db.rollback()
            return APIResponse.server_error(message=f'数据库创建健康指标操作失败: {str(e)}')

    def get_health_metric_by_uuid(self, metric_uuid: str) -> Optional[Tuple[APIResponse, int]]:
        """根据健康指标UUID查询详情
        
        Args:
            metric_uuid (str): 健康指标的唯一标识符

        Returns:
            Optional[Tuple[APIResponse, int]]: 
                成功时返回包含健康指标详情的响应元组,
                健康指标不存在时返回None

        Note:
            当健康指标不存在时,返回的APIResponse会包含404状态码
        """
        try:
            metric_id = HealthMetric.get_id_by_uuid(self.db, metric_uuid)
            if not metric_id:
                return APIResponse.not_found("未找到该健康指标记录, 请检查UUID是否正确")
            
            metric = self.db.query(HealthMetric).filter(
                HealthMetric.id == metric_id
            ).first()
            
            if not metric:
                return APIResponse.not_found("未找到该健康指标记录")
                
            return APIResponse.success(
                data=HealthMetricResponse.model_validate(metric).model_dump()
            )
        except SQLAlchemyError as e:
            return APIResponse.server_error(message=f'数据库通过uuid获取健康指标操作失败: {str(e)}')

    def get_all_health_metrics(self) -> Optional[Tuple[APIResponse, int]]:
        """获取系统中所有健康指标记录
        
        Returns:
            Optional[Tuple[APIResponse, int]]: 
                成功时返回所有健康指标信息的响应元组,
                健康指标列表为空时返回None
                
            APIResponse: 包含操作结果的JSON响应对象
            int: HTTP状态码
        """
        try:
            metrics = self.db.query(HealthMetric).all()
            data_list = [HealthMetricResponse.model_validate(metric).model_dump() for metric in metrics]
            return APIResponse.success(data={index: value for index, value in enumerate(data_list)}) if data_list else None
        except SQLAlchemyError as e:
            return APIResponse.server_error(message=f'数据库获取所有健康指标操作失败: {str(e)}')


    def update_health_metric(self, metric_uuid: str, metric_data: HealthMetricUpdateRequest) -> Tuple[APIResponse, int]:
        """更新指定健康指标的信息
        
        Args:
            metric_uuid (str): 要更新的健康指标UUID
            metric_data (HealthMetricUpdateRequest): 包含更新数据的传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码
        """
        try:
            metric_id = HealthMetric.get_id_by_uuid(self.db, metric_uuid)
            if not metric_id:
                return APIResponse.not_found("未找到该健康指标记录, 请检查UUID是否正确")
            
            metric = self.db.query(HealthMetric).filter(
                HealthMetric.id == metric_id
            ).first()
            
            if not metric:
                return APIResponse.not_found("未找到该健康指标记录")
                
            # 更新可修改字段
            if metric_data.heart_rate is not None:
                metric.heart_rate = metric_data.heart_rate
                
            if metric_data.systolic_pressure is not None:
                metric.systolic_pressure = metric_data.systolic_pressure
                
            if metric_data.diastolic_pressure is not None:
                metric.diastolic_pressure = metric_data.diastolic_pressure
                
            if metric_data.fall_detected is not None:
                metric.fall_detected = metric_data.fall_detected
                
            self.db.commit()
            self.db.refresh(metric)
            
            return APIResponse.success(
                data=HealthMetricResponse.model_validate(metric).model_dump(),
                message="健康指标记录更新成功"
            )
        except SQLAlchemyError as e:
            self.db.rollback()
            return APIResponse.server_error(message=f'数据库更新健康指标操作失败: {str(e)}')

    def delete_health_metric(self, metric_uuid: str) -> Tuple[APIResponse, int]:
        """从系统中永久删除指定健康指标记录
        
        Args:
            metric_uuid (str): 要删除的健康指标UUID

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码

        Warning:
            此操作不可逆,会永久删除健康指标数据
        """
        try:
            metric_id = HealthMetric.get_id_by_uuid(self.db, metric_uuid)
            if not metric_id:
                return APIResponse.not_found("未找到该健康指标记录, 请检查UUID是否正确")
            
            metric = self.db.query(HealthMetric).filter(
                HealthMetric.id == metric_id
            ).first()
            
            if not metric:
                return APIResponse.not_found("未找到该健康指标记录")
                
            self.db.delete(metric)
            self.db.commit()
            
            return APIResponse.success(message="健康指标记录删除成功")
        except SQLAlchemyError as e:
            self.db.rollback()
            return APIResponse.server_error(message=f'数据库删除健康指标操作失败: {str(e)}')
