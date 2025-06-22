"""认证相关业务逻辑服务"""
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from ..models.certification import Certification
from ..schemas.certification_schema import (
    CertificationCreate,
    CertificationUpdate, 
    CertificationRead,
    CertificationResponse
)
from ..utils.response import APIResponse

class CertificationService:
    """提供认证相关操作的业务逻辑服务
    
    该类封装了认证的创建、查询、更新和删除等操作，
    通过数据库会话与持久层交互。
    """
    def __init__(self, db: Session):
        """初始化CertificationService实例
        
        Args:
            db (Session): SQLAlchemy数据库会话实例
        """
        self.db = db

    def create_certification(self, cert_data: CertificationCreate) -> Tuple[APIResponse, int]:
        """创建新认证
        
        Args:
            cert_data (CertificationCreate): 包含认证信息的创建数据传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码(201表示成功，400表示验证错误)
        """
        # 基本非空检查
        if not cert_data.name:
            return APIResponse.validation_error("认证名称不能为空")

        # 创建新认证
        certification = Certification(
            name=cert_data.name,
            description=cert_data.description
        )
        
        try:
            self.db.add(certification)
            self.db.commit()
            self.db.refresh(certification)
        except Exception:
            self.db.rollback()
            return APIResponse.server_error("创建认证时发生错误")
        
        return APIResponse.created(
            data=certification.to_dict(),
            message="认证创建成功"
        )

    def get_certification_by_uuid(self, cert_uuid: str) -> Tuple[APIResponse, int]:
        """根据认证UUID查询详情
        
        Args:
            cert_uuid (str): 认证的唯一标识符

        Returns:
            Tuple[APIResponse, int]: 
                成功时返回包含认证详情的响应元组，
                认证不存在时返回404状态码
        """
        certification_id = Certification.get_id_by_uuid(self.db, cert_uuid)
        if not certification_id:
            return APIResponse.not_found("未找到该认证, 请检查UUID是否正确")
        
        certification = self.db.query(Certification).filter(Certification.id == certification_id).first()
        
        if not certification:
            return APIResponse.not_found("未找到该认证")
            
        return APIResponse.success(data=certification.to_dict())

    def get_all_certifications(self) -> List[CertificationRead]:
        """获取系统中所有认证列表
        
        Returns:
            List[CertificationRead]: 包含所有认证信息的列表，
                每个元素都是CertificationRead模式的Pydantic模型实例
        """
        certifications = self.db.query(Certification).all()
        return [CertificationRead.model_validate(cert) for cert in certifications]

    def update_certification(self, cert_uuid: str, cert_data: CertificationUpdate) -> Tuple[APIResponse, int]:
        """更新指定认证的信息
        
        Args:
            cert_uuid (str): 要更新的认证UUID
            cert_data (CertificationUpdate): 包含更新数据的传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码(200表示成功，400表示验证错误，404表示未找到)
        """
        certification_id = Certification.get_id_by_uuid(self.db, cert_uuid)
        if not certification_id:
            return APIResponse.not_found("未找到该认证, 请检查UUID是否正确")
        
        certification = self.db.query(Certification).filter(Certification.id == certification_id).first()
        
        if not certification:
            return APIResponse.not_found("未找到该认证")
            
        if cert_data.name:
            if not cert_data.name:
                return APIResponse.validation_error("认证名称不能为空")
            certification.name = cert_data.name
            
        if cert_data.description is not None:
            certification.description = cert_data.description
            
        try:
            self.db.commit()
            self.db.refresh(certification)
        except Exception:
            self.db.rollback()
            return APIResponse.server_error("更新认证时发生错误")
        
        return APIResponse.success(
            data=certification.to_dict(),
            message="认证更新成功"
        )

    def delete_certification(self, cert_uuid: str) -> Tuple[APIResponse, int]:
        """从系统中永久删除指定认证
        
        Args:
            cert_uuid (str): 要删除的认证UUID

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码(200表示成功，404表示未找到)

        Warning:
            此操作不可逆，会永久删除认证数据
        """
        certification_id = Certification.get_id_by_uuid(self.db, cert_uuid)
        if not certification_id:
            return APIResponse.not_found("未找到该认证, 请检查UUID是否正确")
        
        certification = self.db.query(Certification).filter(Certification.id == certification_id).first()
        
        if not certification:
            return APIResponse.not_found("未找到该认证")
            
        self.db.delete(certification)
        self.db.commit()
        
        return APIResponse.success(message="认证删除成功")
