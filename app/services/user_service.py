    # app/services/user_service.py
from typing import Optional
from sqlalchemy.orm import Session
from ..models.user import User
from ..schemas.user_schema import (
    UserCreate,
    UserUpdate,
    UserRead,
    UserResponse
)
from ..utils.auth import hash_password, verify_password
from ..utils.response import APIResponse
from ..utils.validation import validate_phone_number, validate_email
from .user_role_service import UserRoleService

class UserService:
    def __init__(self, db: Session):
        self.db = db
        self.role_service = UserRoleService(db)

    def create_user(self, user_data: UserCreate) -> UserResponse:
        """创建新用户
        
        Args:
            user_data: 包含用户信息的创建DTO
            
        Returns:
            包含操作结果的UserResponse
        """
        # 验证电话和邮箱格式
        if not validate_phone_number(user_data.phone_number):
            return APIResponse.validation_error("电话号码格式不正确")
        
        if not validate_email(user_data.email):
            return APIResponse.validation_error("邮箱格式不正确")

        # 检查用户是否已存在
        existing_user = self.db.query(User).filter(
            (User.email == user_data.email) | 
            (User.phone_number == user_data.phone_number)
        ).first()
        
        if existing_user:
            return APIResponse.conflict("该邮箱或电话已被注册")

        # 验证角色是否存在
        if user_data.user_role_id:
            role_response = self.role_service.get_role_by_id(user_data.user_role_id)
            if not role_response.success:
                return APIResponse.validation_error("指定的角色不存在")

        # 哈希密码
        hashed_password = hash_password(user_data.password)
        
        # 创建用户
        user = User(
            email=user_data.email,
            phone_number=user_data.phone_number,
            password_hash=hashed_password,
            full_name=user_data.full_name,
            user_role_id=user_data.user_role_id,
            is_active=True
        )
        
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        
        return APIResponse.success(
            data=UserRead.model_validate(user),
            message="用户创建成功"
        )

    def get_user_by_id(self, user_id: int) -> Optional[UserResponse]:
        """根据ID获取用户信息
        
        Args:
            user_id: 用户ID
            
        Returns:
            包含用户信息的UserResponse或None
        """
        user = self.db.query(User).filter(User.id == user_id).first()
        
        if not user:
            return APIResponse.not_found("未找到该用户")
            
        return APIResponse.success(data=UserRead.model_validate(user))

    def update_user(self, user_id: int, user_data: UserUpdate) -> UserResponse:
        """更新用户信息
        
        Args:
            user_id: 用户ID
            user_data: 包含更新信息的DTO
            
        Returns:
            包含操作结果的UserResponse
        """
        user = self.db.query(User).filter(User.id == user_id).first()
        
        if not user:
            return APIResponse.not_found("未找到该用户")
            
        # 更新邮箱
        if user_data.email:
            if not validate_email(user_data.email):
                return APIResponse.validation_error("邮箱格式不正确")
            user.email = user_data.email
            
        # 更新电话
        if user_data.phone_number:
            if not validate_phone_number(user_data.phone_number):
                return APIResponse.validation_error("电话号码格式不正确")
            user.phone_number = user_data.phone_number
            
        # 更新姓名
        if user_data.full_name:
            user.full_name = user_data.full_name
            
        # 更新密码
        if user_data.password:
            user.password_hash = hash_password(user_data.password)
            
        # 更新角色
        if user_data.user_role_id:
            role_response = self.role_service.get_role_by_id(user_data.user_role_id)
            if not role_response.success:
                return APIResponse.validation_error("指定的角色不存在")
            user.user_role_id = user_data.user_role_id
            
        self.db.commit()
        self.db.refresh(user)
        
        return APIResponse.success(
            data=UserRead.model_validate(user),
            message="用户信息更新成功"
        )

    def delete_user(self, user_id: int) -> UserResponse:
        """删除用户(软删除)
        
        Args:
            user_id: 用户ID
            
        Returns:
            包含操作结果的UserResponse
        """
        user = self.db.query(User).filter(User.id == user_id).first()
        
        if not user:
            return APIResponse.not_found("未找到该用户")
            
        user.is_active = False
        self.db.commit()
        
        return APIResponse.success(message="用户已停用")

    def authenticate_user(self, email: str, password: str) -> Optional[User]:
        """用户认证
        
        Args:
            email: 用户邮箱
            password: 用户密码
            
        Returns:
            认证成功的用户对象或None
        """
        user = self.db.query(User).filter(User.email == email).first()
        
        if not user or not verify_password(password, user.password_hash):
            return None
            
        return user
