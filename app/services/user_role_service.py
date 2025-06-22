# app/services/user_role_service.py
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from ..models.user_role import UserRole
from ..schemas.user_role_schema import (
    UserRoleCreate,
    UserRoleUpdate, 
    UserRoleRead
)
from ..utils.response import APIResponse
from ..utils.validation import validate_user_role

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

    def create_role(self, role_data: UserRoleCreate) -> Tuple[APIResponse, int]:
        """创建新用户角色
        
        Args:
            role_data (UserRoleCreate): 包含角色名称的创建数据传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码(200表示成功,400表示验证错误,409表示冲突)

        Raises:
            ValueError: 当角色名称验证失败时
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
        
        return APIResponse.created(
            data=role.to_dict(),
            message="角色创建成功"
        )

    def get_role_by_uuid(self, role_uuid: str) -> Optional[Tuple[APIResponse, int]]:
        """根据角色UUID查询角色详情
        
        Args:
            role_uuid (str): 角色的唯一标识符

        Returns:
            Optional[Tuple[APIResponse, int]]: 
                成功时返回包含角色详情的响应元组,
                角色不存在时返回None

        Note:
            当角色不存在时,返回的APIResponse会包含404状态码
        """
        role_id = UserRole.get_id_by_uuid(self.db, role_uuid)
        if not role_id:
            return APIResponse.not_found("未找到该角色, 请检查UUID是否正确")
            
        role = self.db.query(UserRole).filter(UserRole.id == role_id).first()
        return APIResponse.success(data=role.to_dict())

    def get_all_roles(self) -> List[UserRoleRead]:
        """获取系统中所有角色列表
        
        Returns:
            List[UserRoleRead]: 包含所有角色信息的列表,
                每个元素都是UserRoleRead模式的Pydantic模型实例
        """
        roles = self.db.query(UserRole).all()
        return [UserRoleRead.model_validate(role) for role in roles]

    def update_role(self, role_uuid: str, role_data: UserRoleUpdate) -> Tuple[APIResponse, int]:
        """更新指定角色的信息
        
        Args:
            role_uuid (str): 要更新的角色UUID
            role_data (UserRoleUpdate): 包含更新数据的传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码(200表示成功,400表示验证错误,404表示未找到,409表示冲突)
        """
        role_id = UserRole.get_id_by_uuid(self.db, role_uuid)
        if not role_id:
            return APIResponse.not_found("未找到该角色, 请检查UUID是否正确")
            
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

    def delete_role(self, role_uuid: str) -> Tuple[APIResponse, int]:
        """从系统中永久删除指定角色
        
        Args:
            role_uuid (str): 要删除的角色UUID

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码(200表示成功,404表示未找到)

        Warning:
            此操作不可逆,会永久删除角色数据
        """
        role_id = UserRole.get_id_by_uuid(self.db, role_uuid)
        if not role_id:
            return APIResponse.not_found("未找到该角色, 请检查UUID是否正确")
            
        role = self.db.query(UserRole).filter(UserRole.id == role_id).first()
        if not role:
            return APIResponse.not_found("未找到该角色")
            
        self.db.delete(role)
        self.db.commit()
        
        return APIResponse.success(message="角色删除成功")
