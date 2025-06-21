# app/services/user_role_service.py
from typing import Optional, List, Tuple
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

    def create_role(self, role_data: UserRoleCreate) -> Tuple[UserRoleResponse, int]:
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
            data=role.to_dict(),
            message="角色创建成功"
        )

    def get_role_by_uuid(self, role_uuid: str) -> Optional[Tuple[UserRoleResponse, int]]:
        """根据UUID获取角色信息
        
        Args:
            role_uuid: 角色UUID字符串
            
        Returns:
            包含角色信息的UserRoleResponse或None
        """
        role_id = UserRole.get_id_by_uuid(self.db, role_uuid)
        if not role_id:
            return APIResponse.not_found("未找到该角色")
            
        role = self.db.query(UserRole).filter(UserRole.id == role_id).first()
        return APIResponse.success(data=role.to_dict())

    def get_all_roles(self) -> List[UserRoleRead]:
        """获取所有角色列表
        
        Returns:
            角色对象列表
        """
        roles = self.db.query(UserRole).all()
        return [UserRoleRead.model_validate(role) for role in roles]

    def update_role(self, role_uuid: str, role_data: UserRoleUpdate) -> Tuple[UserRoleResponse, int]:
        """更新角色信息
        
        Args:
            role_uuid: 角色UUID字符串
            role_data: 包含更新信息的DTO
            
        Returns:
            包含操作结果的UserRoleResponse
        """
        role_id = UserRole.get_id_by_uuid(self.db, role_uuid)
        if not role_id:
            return APIResponse.not_found("未找到该角色")
            
        role = self.db.query(UserRole).filter(UserRole.id == role_id).first()
        if not role:
            return APIResponse.not_found("未找到该角色")
            
        if role_data.role_name:
            if not validate_user_role(role_data.role_name):
                return APIResponse.validation_error("无效的角色名称")
                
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
            data=role.to_dict(),
            message="角色更新成功"
        )

    def delete_role(self, role_uuid: str) -> Tuple[UserRoleResponse, int]:
        """删除角色
        
        Args:
            role_uuid: 角色UUID字符串
            
        Returns:
            包含操作结果的UserRoleResponse
        """
        role_id = UserRole.get_id_by_uuid(self.db, role_uuid)
        if not role_id:
            return APIResponse.not_found("未找到该角色")
            
        role = self.db.query(UserRole).filter(UserRole.id == role_id).first()
        if not role:
            return APIResponse.not_found("未找到该角色")
            
        self.db.delete(role)
        self.db.commit()
        
        return APIResponse.success(message="角色删除成功")
