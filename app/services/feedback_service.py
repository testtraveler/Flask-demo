"""反馈相关业务逻辑服务"""
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from ..models.feedback import Feedback
from ..schemas.feedback_schema import (
    FeedbackCreateRequest,
    FeedbackUpdateRequest, 
    FeedbackResponse
)
from ..utils.response import APIResponse

class FeedbackService:
    """提供反馈相关操作的业务逻辑服务
    
    该类封装了反馈的创建、查询、更新和删除等操作，
    通过数据库会话与持久层交互。
    """
    def __init__(self, db: Session):
        """初始化FeedbackService实例
        
        Args:
            db (Session): SQLAlchemy数据库会话实例
        """
        self.db = db

    def create_feedback(self, feedback_data: FeedbackCreateRequest) -> Tuple[APIResponse, int]:
        """创建新反馈
        
        Args:
            feedback_data (FeedbackCreateRequest): 包含反馈数据的创建数据传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码

        Raises:
            ValueError: 当反馈数据验证失败时
            SQLAlchemyError: 当数据库操作失败时
        """
        try:            
            # 创建反馈实例
            feedback = Feedback(
                user_id=feedback_data.user_id,
                companion_id=feedback_data.companion_id,
                order_id=feedback_data.order_id,
                rating=feedback_data.rating,
                comment=feedback_data.comment
            )
            
            self.db.add(feedback)
            self.db.commit()
            self.db.refresh(feedback)
            
            return APIResponse.created(
                data=FeedbackResponse.model_validate(feedback).model_dump(),
                message="反馈创建成功"
            )
        except SQLAlchemyError as e:
            self.db.rollback()
            return APIResponse.server_error(message=f'数据库创建反馈操作失败: {str(e)}')

    def get_feedback_by_uuid(self, feedback_uuid: str) -> Optional[Tuple[APIResponse, int]]:
        """根据反馈UUID查询详情
        
        Args:
            feedback_uuid (str): 反馈的唯一标识符

        Returns:
            Optional[Tuple[APIResponse, int]]: 
                成功时返回包含反馈详情的响应元组,
                反馈不存在时返回None

        Note:
            当反馈不存在时,返回的APIResponse会包含404状态码
        """
        try:
            feedback_id = Feedback.get_id_by_uuid(self.db, feedback_uuid)
            if not feedback_id:
                return APIResponse.not_found("未找到该反馈, 请检查UUID是否正确")
            
            feedback = self.db.query(Feedback).filter(
                Feedback.id == feedback_id
            ).first()
            
            if not feedback:
                return APIResponse.not_found("未找到该反馈")
                
            return APIResponse.success(
                data=FeedbackResponse.model_validate(feedback).model_dump()
            )
        except SQLAlchemyError as e:
            return APIResponse.server_error(message=f'数据库通过uuid获取反馈操作失败: {str(e)}')

    def get_all_feedbacks(self) -> Optional[Tuple[APIResponse, int]]:
        """获取系统中所有反馈记录
        
        Returns:
            Optional[Tuple[APIResponse, int]]: 
                成功时返回所有反馈信息的响应元组,
                反馈列表为空时返回None
                
            APIResponse: 包含操作结果的JSON响应对象
            int: HTTP状态码
        """
        try:
            feedbacks = self.db.query(Feedback).all()
            data_list = [FeedbackResponse.model_validate(feedback).model_dump() for feedback in feedbacks]
            return APIResponse.success(data={index: value for index, value in enumerate(data_list)}) if data_list else None
        except SQLAlchemyError as e:
            return APIResponse.server_error(message=f'数据库获取所有反馈操作失败: {str(e)}')


    def update_feedback(self, feedback_uuid: str, feedback_data: FeedbackUpdateRequest) -> Tuple[APIResponse, int]:
        """更新指定反馈的信息
        
        Args:
            feedback_uuid (str): 要更新的反馈UUID
            feedback_data (FeedbackUpdateRequest): 包含更新数据的传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码
        """
        try:
            feedback_id = Feedback.get_id_by_uuid(self.db, feedback_uuid)
            if not feedback_id:
                return APIResponse.not_found("未找到该反馈, 请检查UUID是否正确")
            
            feedback = self.db.query(Feedback).filter(
                Feedback.id == feedback_id
            ).first()
            
            if not feedback:
                return APIResponse.not_found("未找到该反馈")
                
            # 更新可修改字段
            if feedback_data.rating is not None:
                if not (1 <= feedback_data.rating <= 5):
                    return APIResponse.validation_error("评分必须在1到5之间")
                feedback.rating = feedback_data.rating
                
            if feedback_data.comment is not None:
                feedback.comment = feedback_data.comment
                
            self.db.commit()
            self.db.refresh(feedback)
            
            return APIResponse.success(
                data=FeedbackResponse.model_validate(feedback).model_dump(),
                message="反馈更新成功"
            )
        except SQLAlchemyError as e:
            self.db.rollback()
            return APIResponse.server_error(message=f'数据库更新反馈操作失败: {str(e)}')

    def delete_feedback(self, feedback_uuid: str) -> Tuple[APIResponse, int]:
        """从系统中永久删除指定反馈
        
        Args:
            feedback_uuid (str): 要删除的反馈UUID

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码

        Warning:
            此操作不可逆,会永久删除反馈数据
        """
        try:
            feedback_id = Feedback.get_id_by_uuid(self.db, feedback_uuid)
            if not feedback_id:
                return APIResponse.not_found("未找到该反馈, 请检查UUID是否正确")
            
            feedback = self.db.query(Feedback).filter(
                Feedback.id == feedback_id
            ).first()
            
            if not feedback:
                return APIResponse.not_found("未找到该反馈")
                
            self.db.delete(feedback)
            self.db.commit()
            
            return APIResponse.success(message="反馈删除成功")
        except SQLAlchemyError as e:
            self.db.rollback()
            return APIResponse.server_error(message=f'数据库删除反馈操作失败: {str(e)}')
