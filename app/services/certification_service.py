"""证书相关业务逻辑服务"""
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from ..models.certification import Certification
from ..schemas.certification_schema import (
    CertificationCreateRequest,
    CertificationUpdateRequest, 
    CertificationResponse
)
from ..utils.response import APIResponse

class CertificationService:
    """提供证书相关操作的业务逻辑服务
    
    该类封装了证书的创建、查询、更新和删除等操作，
    通过数据库会话与持久层交互。
    """
    def __init__(self, db: Session):
        """初始化CertificationService实例
        
        Args:
            db (Session): SQLAlchemy数据库会话实例
        """
        self.db = db

    def create_certification(self, cert_data: CertificationCreateRequest) -> Tuple[APIResponse, int]:
        """创建新证书
        
        Args:
            cert_data (CertificationCreateRequest): 包含证书信息的创建数据传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码

        Raises:
            ValueError: 当证书名称验证失败时
            SQLAlchemyError: 当数据库操作失败时
        """
        try:
            # 检查证书是否已存在
            existing_cert = self.db.query(Certification).filter(
                Certification.name == cert_data.name
            ).first()
            
            if existing_cert:
                return APIResponse.conflict("该证书名称已存在")

            # 创建新证书
            certification = Certification(
                name=cert_data.name,
                description=cert_data.description
            )
            
            self.db.add(certification)
            self.db.commit()
            self.db.refresh(certification)
            
            return APIResponse.created(
                data=CertificationResponse.model_validate(certification).model_dump(),
                message="证书创建成功"
            )
        except SQLAlchemyError as e:
            self.db.rollback()
            return APIResponse.server_error(message=f'数据库创建证书操作失败: {str(e)}')

    def get_certification_by_uuid(self, cert_uuid: str) -> Optional[Tuple[APIResponse, int]]:
        """根据证书UUID查询详情
        
        Args:
            cert_uuid (str): 证书的唯一标识符

        Returns:
            Optional[Tuple[APIResponse, int]]: 
                成功时返回包含证书详情的响应元组,
                证书不存在时返回None

        Note:
            当证书不存在时,返回的APIResponse会包含404状态码
        """
        try:
            certification_id = Certification.get_id_by_uuid(self.db, cert_uuid)
            if not certification_id:
                return APIResponse.not_found("未找到该证书, 请检查UUID是否正确")
            
            certification = self.db.query(Certification).filter(
                Certification.id == certification_id
            ).first()
            
            if not certification:
                return APIResponse.not_found("未找到该证书")
                
            return APIResponse.success(data=CertificationResponse.model_validate(certification).model_dump())
        except SQLAlchemyError as e:
            return APIResponse.server_error(message=f'数据库通过uuid获取证书操作失败: {str(e)}')

    def get_all_certifications(self) -> Optional[Tuple[APIResponse, int]]:
        """获取系统中所有证书信息
        
        Returns:
            Optional[Tuple[APIResponse, int]]: 
                成功时返回所有证书信息的响应元组,
                证书列表为空时返回None
                
            APIResponse: 包含操作结果的JSON响应对象
            int: HTTP状态码
        """
        try:
            certifications = self.db.query(Certification).all()
            data_list = [CertificationResponse.model_validate(cert).model_dump() for cert in certifications]
            return APIResponse.success(data={index: value for index, value in enumerate(data_list)}) if data_list else None
        except SQLAlchemyError as e:
            return APIResponse.server_error(message=f'数据库获取所有证书操作失败: {str(e)}')


    def update_certification(self, cert_uuid: str, cert_data: CertificationUpdateRequest) -> Tuple[APIResponse, int]:
        """更新指定证书的信息
        
        Args:
            cert_uuid (str): 要更新的证书UUID
            cert_data (CertificationUpdateRequest): 包含更新数据的传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码
        """
        try:
            certification_id = Certification.get_id_by_uuid(self.db, cert_uuid)
            if not certification_id:
                return APIResponse.not_found("未找到该证书, 请检查UUID是否正确")
            
            certification = self.db.query(Certification).filter(
                Certification.id == certification_id
            ).first()
            
            if not certification:
                return APIResponse.not_found("未找到该证书")
                
            if cert_data.name:
                if not cert_data.name:
                    return APIResponse.validation_error("证书名称不能为空")
                    
                existing_cert = self.db.query(Certification).filter(
                    Certification.name == cert_data.name,
                    Certification.id != certification_id
                ).first()
                
                if existing_cert:
                    return APIResponse.conflict("该证书名称已被使用")
                    
                certification.name = cert_data.name
                
            if cert_data.description is not None:
                certification.description = cert_data.description
                
            self.db.commit()
            self.db.refresh(certification)
            
            return APIResponse.success(
                data=CertificationResponse.model_validate(certification).model_dump(),
                message="证书更新成功"
            )
        except SQLAlchemyError as e:
            self.db.rollback()
            return APIResponse.server_error(message=f'数据库更新证书操作失败: {str(e)}')

    def delete_certification(self, cert_uuid: str) -> Tuple[APIResponse, int]:
        """从系统中永久删除指定证书
        
        Args:
            cert_uuid (str): 要删除的证书UUID

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码

        Warning:
            此操作不可逆,会永久删除证书数据
        """
        try:
            certification_id = Certification.get_id_by_uuid(self.db, cert_uuid)
            if not certification_id:
                return APIResponse.not_found("未找到该证书, 请检查UUID是否正确")
            
            certification = self.db.query(Certification).filter(
                Certification.id == certification_id
            ).first()
            
            if not certification:
                return APIResponse.not_found("未找到该证书")
                
            self.db.delete(certification)
            self.db.commit()
            
            return APIResponse.success(message="证书删除成功")
        except SQLAlchemyError as e:
            self.db.rollback()
            return APIResponse.server_error(message=f'数据库删除证书操作失败: {str(e)}')
