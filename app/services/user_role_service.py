# app/services/user_role_service.py
from typing import Optional, List
from sqlalchemy.orm import Session
from ..models.user_role import UserRole
from ..schemas.user_role_schema import (
    UserRoleCreate,
    UserRoleUpdate, 
    UserRoleRead,
    UserRoleResponse
)
from ..utils.response import APIResponse
from ..utils.validation import validate_user_role

class UserRoleService:
    def __init__(self, db: Session):
        self.db = db

    def create_role(self, role_data: UserRoleCreate) -> UserRoleResponse:
        """创建新用户角色
        
        Args:
            role_data: 包含角色信息的创建DTO
            
        Returns:
            包含操作结果的UserRoleResponse
        """
        # 验证角色名称是否合法
        if not validate_user_role(role_data.role_name):
            return APIResponse.validation_error("无效的角色名称")

        # 检查角色是否已存在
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
        
        return APIResponse.success(
            data=UserRoleRead.model_validate(role),
            message="角色创建成功"
        )

    def get_role_by_id(self, role_id: int) -> Optional[UserRoleResponse]:
        """根据ID获取角色信息
        
        Args:
            role_id: 角色ID
            
        Returns:
            包含角色信息的UserRoleResponse或None
        """
        role = self.db.query(UserRole).filter(UserRole.id == role_id).first()
        
        if not role:
            return APIResponse.not_found("未找到该角色")
            
        return APIResponse.success(data=UserRoleRead.model_validate(role))

    def get_all_roles(self) -> List[UserRoleRead]:
        """获取所有角色列表
        
        Returns:
            角色列表
        """
        roles = self.db.query(UserRole).all()
        return [UserRoleRead.model_validate(role) for role in roles]

    def update_role(self, role_id: int, role_data: UserRoleUpdate) -> UserRoleResponse:
        """更新角色信息
        
        Args:
            role_id: 角色ID
            role_data: 包含更新信息的DTO
            
        Returns:
            包含操作结果的UserRoleResponse
        """
        role = self.db.query(UserRole).filter(UserRole.id == role_id).first()
        
        if not role:
            return APIResponse.not_found("未找到该角色")
            
        # 验证新角色名称
        if role_data.role_name:
            if not validate_user_role(role_data.role_name):
                return APIResponse.validation_error("无效的角色名称")
                
            # 检查角色名称是否已存在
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
            data=UserRoleRead.model_validate(role),
            message="角色更新成功"
        )

    def delete_role(self, role_id: int) -> UserRoleResponse:
        """删除角色
        
        Args:
            role_id: 角色ID
            
        Returns:
            包含操作结果的UserRoleResponse
        """
        role = self.db.query(UserRole).filter(UserRole.id == role_id).first()
        
        if not role:
            return APIResponse.not_found("未找到该角色")
            
        self.db.delete(role)
        self.db.commit()
        
        return APIResponse.success(message="角色删除成功")
