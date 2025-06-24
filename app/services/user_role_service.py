# app/services/user_role_service.py
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from ..models.user_role import UserRole
from ..schemas.user_role_schema import (
    UserRoleCreateRequest,
    UserRoleUpdateRequest, 
    UserRoleResponse
)
from ..utils.response import APIResponse

class UserRoleService:
    """提供用户角色相关操作的业务逻辑服务
    
    该类封装了用户角色的创建、查询、更新和删除等操作,
    通过数据库会话与持久层交互。
    """
    def __init__(self, db: Session):
        """初始化UserRoleService实例
        
        Args:
            db (Session): SQLAlchemy数据库会话实例
        """
        self.db = db

    def create_role(self, role_data: UserRoleCreateRequest) -> Tuple[APIResponse, int]:
        """创建新用户角色
        
        Args:
            role_data (UserRoleCreateRequest): 已经通过Pydantic验证的角色创建数据

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
        """
        try:
            # 检查角色名称唯一性
            existing_role = self.db.query(UserRole).filter(
                UserRole.role_name == role_data.role_name
            ).first()
            
            if existing_role:
                return APIResponse.conflict("该角色已存在")

            # 创建新角色
            role = UserRole(role_name=role_data.role_name)
            
            self.db.add(role)
            self.db.commit()
            self.db.refresh(role)
            
            return APIResponse.created(
                data=UserRoleResponse.model_validate(role).model_dump(),
                message="角色创建成功"
            )
        except SQLAlchemyError as e:
            self.db.rollback()
            return APIResponse.server_error(message=f'数据库创建用户角色操作失败: {str(e)}')

    def get_role_by_uuid(self, role_uuid: str) -> Optional[Tuple[APIResponse, int]]:
        """根据角色UUID查询角色详情
        
        Args:
            role_uuid (str): 角色的唯一标识符

        Returns:
            Optional[Tuple[APIResponse, int]]: 
                成功时返回包含角色详情的响应元组,
                角色不存在时返回404响应
        """
        try:
            role_id = UserRole.get_id_by_uuid(self.db, role_uuid)
            if not role_id:
                return APIResponse.not_found("未找到该角色, 请检查UUID是否正确")
                
            role = self.db.query(UserRole).filter(UserRole.id == role_id).first()
            return APIResponse.success(data=UserRoleResponse.model_validate(role).model_dump())
        except SQLAlchemyError as e:
            return APIResponse.server_error(message=f'数据库通过uuid获取用户角色操作失败: {str(e)}')

    def get_all_roles(self) ->Optional[Tuple[APIResponse, int]]:
        """获取系统中所有角色信息
        
        Returns:
            Optional[Tuple[APIResponse, int]]: 
                成功时返回包含所有角色信息的响应元组,
                角色列表为空时返回None
        """
        try:
            roles = self.db.query(UserRole).all()
            data_list = [UserRoleResponse.model_validate(role).model_dump() for role in roles]
            return APIResponse.success(data={index: value for index, value in enumerate(data_list)}) if data_list else None
        except SQLAlchemyError as e:
            return APIResponse.server_error(message=f'数据库获取所有用户角色操作失败: {str(e)}')
        

    def update_role(self, role_uuid: str, role_data: UserRoleUpdateRequest) -> Tuple[APIResponse, int]:
        """更新指定角色的信息
        
        Args:
            role_uuid (str): 要更新的角色UUID
            role_data (UserRoleUpdateRequest): 已经通过Pydantic验证的更新数据

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
        """
        try:
            role_id = UserRole.get_id_by_uuid(self.db, role_uuid)
            if not role_id:
                return APIResponse.not_found("未找到该角色, 请检查UUID是否正确")
                
            role = self.db.query(UserRole).filter(UserRole.id == role_id).first()
            if not role:
                return APIResponse.not_found("未找到该角色")
                
            # 检查角色名称唯一性
            if role_data.role_name:
                existing_role = self.db.query(UserRole).filter(
                    UserRole.role_name == role_data.role_name,
                    UserRole.id != role_id
                ).first()
                
                if existing_role:
                    return APIResponse.conflict("该角色名称已被使用")
                    
                role.role_name = role_data.role_name
                
            self.db.commit()
            self.db.refresh(role)
            
            return APIResponse.success(
                data=UserRoleResponse.model_validate(role).model_dump(),
                message="角色更新成功"
            )
        except SQLAlchemyError as e:
            self.db.rollback()
            return APIResponse.server_error(message=f'数据库更新用户角色操作失败: {str(e)}')

    def delete_role(self, role_uuid: str) -> Tuple[APIResponse, int]:
        """从系统中永久删除指定角色
        
        Args:
            role_uuid (str): 要删除的角色UUID

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
        """
        try:
            role_id = UserRole.get_id_by_uuid(self.db, role_uuid)
            if not role_id:
                return APIResponse.not_found("未找到该角色, 请检查UUID是否正确")
                
            role = self.db.query(UserRole).filter(UserRole.id == role_id).first()
            if not role:
                return APIResponse.not_found("未找到该角色")
                
            self.db.delete(role)
            self.db.commit()
            
            return APIResponse.success(message="角色删除成功")
        except SQLAlchemyError as e:
            self.db.rollback()
            return APIResponse.server_error(message=f'数据库删除用户角色操作失败: {str(e)}')
