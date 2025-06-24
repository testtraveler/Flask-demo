"""陪伴者相关业务逻辑服务"""
from decimal import Decimal
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from ..models.companion import Companion
from ..schemas.companion_schema import (
    CompanionCreateRequest,
    CompanionUpdateRequest, 
    CompanionResponse
)
from ..utils.response import APIResponse

class CompanionService:
    """提供陪伴者相关操作的业务逻辑服务
    
    该类封装了陪伴者的创建、查询、更新和删除等操作，
    通过数据库会话与持久层交互。
    """
    def __init__(self, db: Session):
        """初始化CompanionService实例
        
        Args:
            db (Session): SQLAlchemy数据库会话实例
        """
        self.db = db

    def create_companion(self, companion_data: CompanionCreateRequest) -> Tuple[APIResponse, int]:
        """创建新陪伴者
        
        Args:
            companion_data (CompanionCreateRequest): 包含陪伴者信息的创建数据传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码

        Raises:
            ValueError: 当必要字段验证失败时
            SQLAlchemyError: 当数据库操作失败时
        """
        try:
            # 检查是否已存在
            existing = self.db.query(Companion).filter(
                Companion.id == companion_data.user_id
            ).first()
            if existing:
                return APIResponse.conflict("该用户已是陪伴者")

            # 创建新陪伴者
            companion = Companion(
                user_id=companion_data.user_id,
                certification_id=companion_data.certification_id
            )
            
            self.db.add(companion)
            self.db.commit()
            self.db.refresh(companion)
            
            return APIResponse.created(
                data=CompanionResponse.model_validate(companion).model_dump(),
                message="陪伴者创建成功"
            )
        except SQLAlchemyError as e:
            self.db.rollback()
            return APIResponse.server_error(message=f'数据库创建陪伴者操作失败: {str(e)}')

    def get_companion_by_uuid(self, companion_uuid: str) -> Optional[Tuple[APIResponse, int]]:
        """根据陪伴者UUID查询陪伴者详情
        
        Args:
            companion_uuid (str): 陪伴者的唯一标识符

        Returns:
            Optional[Tuple[APIResponse, int]]: 
                成功时返回包含陪伴者详情的响应元组,
                陪伴者不存在时返回None

        Note:
            当陪伴者不存在时,返回的APIResponse会包含404状态码
        """
        try:
            companion_id = Companion.get_id_by_uuid(self.db, companion_uuid)
            if not companion_id:
                return APIResponse.not_found("未找到该陪伴者, 请检查UUID是否正确")
            
            companion = self.db.query(Companion).filter(
                Companion.id == companion_id
            ).first()
            
            if not companion:
                return APIResponse.not_found("未找到该陪伴者")
                
            return APIResponse.success(
                data=CompanionResponse.model_validate(companion).model_dump()
            )
        except SQLAlchemyError as e:
            return APIResponse.server_error(message=f'数据库通过uuid获取陪伴者操作失败: {str(e)}')

    def get_all_companions(self) -> Optional[Tuple[APIResponse, int]]:
        """获取系统中所有陪伴者信息
        
        Returns:
            Optional[Tuple[APIResponse, int]]: 
                成功时返回所有陪伴者信息的响应元组,
                陪伴者列表为空时返回None
                
            APIResponse: 包含操作结果的JSON响应对象
            int: HTTP状态码
        """
        try:
            companions = self.db.query(Companion).all()
            data_list = [CompanionResponse.model_validate(comp).model_dump() for comp in companions]
            return APIResponse.success(data={index: value for index, value in enumerate(data_list)}) if data_list else None
        except SQLAlchemyError as e:
            return APIResponse.server_error(message=f'数据库获取所有陪伴者操作失败: {str(e)}')


    def update_companion(self, companion_uuid: str, companion_data: CompanionUpdateRequest) -> Tuple[APIResponse, int]:
        """更新指定陪伴者的信息
        
        Args:
            companion_uuid (str): 陪伴者的唯一标识符
            companion_data (CompanionUpdateRequest): 包含更新数据的传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码
        """
        try:
            companion_id = Companion.get_id_by_uuid(self.db, companion_uuid)
            if not companion_id:
                return APIResponse.not_found("未找到该陪伴者, 请检查UUID是否正确")
            
            companion = self.db.query(Companion).filter(
                Companion.id == companion_id
            ).first()
            
            if not companion:
                return APIResponse.not_found("未找到该陪伴者")
                
            if companion_data.certification_id is not None:
                companion.certification_id = companion_data.certification_id
                
            self.db.commit()
            self.db.refresh(companion)
            
            return APIResponse.success(
                data=CompanionResponse.model_validate(companion).model_dump(),
                message="陪伴者更新成功"
            )
        except SQLAlchemyError as e:
            self.db.rollback()
            return APIResponse.server_error(message=f'数据库更新陪伴者操作失败: {str(e)}')

    def delete_companion(self, companion_uuid: str) -> Tuple[APIResponse, int]:
        """从系统中永久删除指定陪伴者
        
        Args:
            companion_uuid (str): 要删除的陪伴者的唯一标识符

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码

        Warning:
            此操作不可逆,会永久删除陪伴者数据
        """
        try:
            companion_id = Companion.get_id_by_uuid(self.db, companion_uuid)
            if not companion_id:
                return APIResponse.not_found("未找到该陪伴者, 请检查UUID是否正确")
            
            companion = self.db.query(Companion).filter(
                Companion.id == companion_id
            ).first()
            
            if not companion:
                return APIResponse.not_found("未找到该陪伴者")
                
            self.db.delete(companion)
            self.db.commit()
            
            return APIResponse.success(message="陪伴者删除成功")
        except SQLAlchemyError as e:
            self.db.rollback()
            return APIResponse.server_error(message=f'数据库删除陪伴者操作失败: {str(e)}')

    def update_companion_stats(self, companion_uuid: str, rating: Optional[float] = None) -> Tuple[APIResponse, int]:
        """更新陪伴者统计数据(服务次数和平均评分)
        
        Args:
            companion_uuid (str): 陪伴者的唯一标识符
            rating (Optional[float]): 新评分(可选)

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码

        Raises:
            SQLAlchemyError: 当数据库操作失败时
        """
        try:
            companion_id = Companion.get_id_by_uuid(self.db, companion_uuid)
            if not companion_id:
                return APIResponse.not_found("未找到该陪伴者, 请检查UUID是否正确")
            
            companion = self.db.query(Companion).filter(
                Companion.id == companion_id
            ).first()
            
            if not companion:
                return APIResponse.not_found("未找到该陪伴者")

            # 更新服务次数
            companion.service_count += 1

            # 更新平均评分
            if rating is not None:
                total_rating = companion.avg_rating * (companion.service_count - 1)
                companion.avg_rating = (total_rating + Decimal(str(rating))) / companion.service_count
                
            self.db.commit()
            self.db.refresh(companion)
            
            return APIResponse.success(
                data=CompanionResponse.model_validate(companion).model_dump(),
                message="陪伴者统计数据更新成功"
            )
        except SQLAlchemyError as e:
            self.db.rollback()
            return APIResponse.server_error(message=f'数据库更新陪伴者统计数据操作失败: {str(e)}')
