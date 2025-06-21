"""用户服务模块"""
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from ..models.user import User
from ..schemas.user_schema import (
    UserCreate,
    UserUpdate,
    UserRead,
    UserResponse
)
from ..utils.response import APIResponse
from ..utils.security import generate_salt, hash_password

class UserService:
    def __init__(self, db: Session):
        self.db = db

    def create_user(self, user_data: UserCreate) -> Tuple[UserResponse, int]:
        """创建新用户
        
        Args:
            user_data: 包含用户信息的创建DTO
            
        Returns:
            Tuple[UserResponse, int]: 包含操作结果的响应体和HTTP状态码
        """
        # 检查手机号或邮箱是否已存在
        if user_data.phone_number:
            existing_user = self.db.query(User).filter(
                User.phone_number == user_data.phone_number
            ).first()
            if existing_user:
                return APIResponse.conflict("该手机号已注册")

        if user_data.email:
            existing_user = self.db.query(User).filter(
                User.email == user_data.email
            ).first()
            if existing_user:
                return APIResponse.conflict("该邮箱已注册")

        # 创建新用户
        salt = generate_salt()
        hashed_password = hash_password(user_data.password, salt)
        user = User(
            user_role_id=user_data.user_role_id,
            phone_number=user_data.phone_number,
            email=user_data.email,
            full_name=user_data.full_name,
            password_hash=hashed_password,
            password_salt=salt
        )
        
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        
        return APIResponse.success(
            data=user.to_dict(),
            message="用户创建成功"
        )

    def get_user_by_uuid(self, user_uuid: str) -> Optional[Tuple[UserResponse, int]]:
        """根据UUID获取用户信息
        
        Args:
            user_uuid: 用户UUID字符串
            
        Returns:
            Optional[Tuple[UserResponse, int]]: 包含用户信息的响应体和HTTP状态码，如果未找到则返回None
        """
        user_id = User.get_id_by_uuid(self.db, user_uuid)
        if not user_id:
            return APIResponse.not_found("未找到该用户")
            
        user = self.db.query(User).filter(User.id == user_id).first()
        return APIResponse.success(data=user.to_dict())

    def get_all_users(self) -> List[UserRead]:
        """获取所有用户列表
        
        Returns:
            用户对象列表
        """
        users = self.db.query(User).all()
        return [UserRead.model_validate(user) for user in users]

    def update_user(self, user_uuid: str, user_data: UserUpdate) -> Tuple[UserResponse, int]:
        """更新用户信息
        
        Args:
            user_uuid: 用户UUID字符串
            user_data: 包含更新信息的DTO
            
        Returns:
            Tuple[UserResponse, int]: 包含操作结果的响应体和HTTP状态码
        """
        user_id = User.get_id_by_uuid(self.db, user_uuid)
        if not user_id:
            return APIResponse.not_found("未找到该用户")
            
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            return APIResponse.not_found("未找到该用户")
            
        if user_data.phone_number:
            # 检查新手机号是否已被其他用户使用
            existing_user = self.db.query(User).filter(
                User.phone_number == user_data.phone_number,
                User.id != user_id
            ).first()
            if existing_user:
                return APIResponse.conflict("该手机号已被使用")
            user.phone_number = user_data.phone_number
            
        if user_data.email:
            # 检查新邮箱是否已被其他用户使用
            existing_user = self.db.query(User).filter(
                User.email == user_data.email,
                User.id != user_id
            ).first()
            if existing_user:
                return APIResponse.conflict("该邮箱已被使用")
            user.email = user_data.email
            
        if user_data.full_name:
            user.full_name = user_data.full_name
            
        if user_data.is_verified is not None:
            user.is_verified = user_data.is_verified
            
        self.db.commit()
        self.db.refresh(user)
        
        return APIResponse.success(
            data=user.to_dict(),
            message="用户更新成功"
        )

    def delete_user(self, user_uuid: str) -> Tuple[UserResponse, int]:
        """删除用户
        
        Args:
            user_uuid: 用户UUID字符串
            
        Returns:
            Tuple[UserResponse, int]: 包含操作结果的响应体和HTTP状态码
        """
        user_id = User.get_id_by_uuid(self.db, user_uuid)
        if not user_id:
            return APIResponse.not_found("未找到该用户")
            
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            return APIResponse.not_found("未找到该用户")
            
        self.db.delete(user)
        self.db.commit()
        
        return APIResponse.success(message="用户删除成功")
