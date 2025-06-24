"""用户相关业务逻辑服务"""
from typing import Optional, List, Tuple
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError
from ..models.user import User
from ..schemas.user_schema import (
    UserCreateRequest,
    UserUpdateRequest,
    UserPasswordResetRequest,
    UserResponse
)
from ..utils.response import APIResponse
from ..utils.security import verify_password, generate_salt, hash_password


class UserService:
    """提供用户相关操作的业务逻辑服务
    
    该类封装了用户的创建、查询、更新和删除等操作, 
    通过数据库会话与持久层交互。
    """
    def __init__(self, db: Session):
        """初始化UserService实例
        
        Args:
            db (Session): SQLAlchemy数据库会话实例
        """
        self.db = db

    def create_user(self, user_data: UserCreateRequest) -> Tuple[APIResponse, int]:
        """创建新用户
        
        Args:
            user_data (UserCreateRequest): 包含用户信息的创建请求模型

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码
        """
        try:
            # 检查手机号或邮箱是否唯一
            if self.db.query(User).filter(
                (User.phone_number == user_data.phone_number) | 
                (User.email == user_data.email)
            ).first():
                return APIResponse.conflict("手机号或邮箱已被注册")

            # 生成密码盐值和哈希
            salt = generate_salt()
            password_hash = hash_password(user_data.password, salt)

            # 创建新用户
            user = User(
                user_role_id=user_data.user_role_id,
                phone_number=user_data.phone_number,
                email=user_data.email,
                password_hash=password_hash,
                password_salt=salt,
                full_name=user_data.full_name,
                gender=user_data.gender
            )
            
            self.db.add(user)
            self.db.commit()
            self.db.refresh(user)
            
            return APIResponse.created(
                data=UserResponse.model_validate(user).model_dump(),
                message="用户创建成功"
            )
        except SQLAlchemyError as e:
            self.db.rollback()
            return APIResponse.server_error(message=f'数据库创建用户操作失败: {str(e)}')

    def get_user_by_uuid(self, user_uuid: str) -> Tuple[APIResponse, int]:
        """根据用户UUID查询用户详情
        
        Args:
            user_uuid (str): 用户的唯一标识符

        Returns:
            Tuple[APIResponse, int]: 
                成功时返回包含用户详情的响应元组, 
                用户不存在时返回404状态码
        """
        try:
            user_id = User.get_id_by_uuid(self.db, user_uuid)
            if not user_id:
                return APIResponse.not_found("未找到该用户, 请检查UUID是否正确")
                
            user = self.db.query(User).filter(User.id == user_id).first()
            if not user:
                return APIResponse.not_found("未找到该用户")
                
            return APIResponse.success(data=UserResponse.model_validate(user).model_dump())
        except SQLAlchemyError as e:
            return APIResponse.server_error(message=f'数据库通过UUID获取用户操作失败: {str(e)}')

    def get_all_users(self) -> Tuple[APIResponse, int]:
        """获取系统中所有用户信息
        
        Returns:
            Tuple[APIResponse, int]: 
                成功时返回包含所有用户信息的响应元组,
        """
        try:
            users = self.db.query(User).all()
            data_list = [UserResponse.model_validate(user).model_dump() for user in users]
            return APIResponse.success(data={index: value for index, value in enumerate(data_list)})
        except SQLAlchemyError as e:
            return APIResponse.server_error(message=f'数据库获取所有用户操作失败: {str(e)}')


    def update_user(self, user_uuid: str, user_data: UserUpdateRequest) -> Tuple[APIResponse, int]:
        """更新指定用户的信息
        
        Args:
            user_uuid (str): 要更新的用户UUID
            user_data (UserUpdateRequest): 包含更新数据的请求模型

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码
        """
        try:
            user_id = User.get_id_by_uuid(self.db, user_uuid)
            if not user_id:
                return APIResponse.not_found("未找到该用户, 请检查UUID是否正确")
                
            user = self.db.query(User).filter(User.id == user_id).first()
            if not user:
                return APIResponse.not_found("未找到该用户")
            
            if user_data.user_role_id:
                # 检查角色是否存在
                if not self.db.query(User).filter(User.id == user_data.user_role_id).first():
                    return APIResponse.not_found("未找到该角色")
                user.user_role_id = user_data.user_role_id
                
            if user_data.phone_number:
                # 检查手机号是否已被其他用户使用
                if self.db.query(User).filter(
                    User.phone_number == user_data.phone_number,
                    User.id != user_id
                ).first():
                    return APIResponse.conflict("手机号已被其他用户使用")
                user.phone_number = user_data.phone_number
                
            if user_data.email:
                # 检查邮箱是否已被其他用户使用
                if self.db.query(User).filter(
                    User.email == user_data.email,
                    User.id != user_id
                ).first():
                    return APIResponse.conflict("邮箱已被其他用户使用")
                user.email = user_data.email
                
            if user_data.full_name is not None:
                user.full_name = user_data.full_name
                
            if user_data.is_verified is not None:
                user.is_verified = user_data.is_verified
                
            if user_data.gender is not None:
                user.gender = user_data.gender
                
            self.db.commit()
            self.db.refresh(user)
            
            return APIResponse.success(
                data=UserResponse.model_validate(user).model_dump(),
                message="用户更新成功"
            )
        except SQLAlchemyError as e:
            self.db.rollback()
            return APIResponse.server_error(message=f'数据库更新用户操作失败: {str(e)}')

    def delete_user(self, user_uuid: str) -> Tuple[APIResponse, int]:
        """从系统中永久删除指定用户
        
        Args:
            user_uuid (str): 要删除的用户UUID

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码

        Warning:
            此操作不可逆, 会永久删除用户数据
        """
        try:
            # 将uuid转换为id
            user_id = User.get_id_by_uuid(self.db, user_uuid)
            if not user_id:
                return APIResponse.not_found("未找到该用户, 请检查UUID是否正确")
                
            user = self.db.query(User).filter(User.id == user_id).first()
            if not user:
                return APIResponse.not_found("未找到该用户")
                
            self.db.delete(user)
            self.db.commit()
            
            return APIResponse.success(message="用户删除成功")
        except SQLAlchemyError as e:
            self.db.rollback()
            return APIResponse.server_error(message=f'数据库删除用户操作失败: {str(e)}')

    def reset_password(self, user_uuid: str, password_data: UserPasswordResetRequest) -> Tuple[APIResponse, int]:
        """重置用户密码
        
        Args:
            password_data (UserPasswordResetRequest): 包含密码信息的请求模型

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码
        """
        try:
            user_id = User.get_id_by_uuid(self.db, user_uuid)
            
            user = self.db.query(User).filter(User.id == user_id).first()
            if not user:
                return APIResponse.not_found("未找到该用户")

            # 验证当前密码
            if not verify_password(password_data.current_password, user.password_salt, user.password_hash):
                return APIResponse.unauthorized("当前密码不正确")

            # 生成新密码盐值和哈希
            new_salt = generate_salt()
            new_password_hash = hash_password(password_data.new_password, new_salt)

            # 更新密码
            user.password_hash = new_password_hash
            user.password_salt = new_salt
            
            self.db.commit()
            
            return APIResponse.success(message="密码重置成功")
        except SQLAlchemyError as e:
            self.db.rollback()
            return APIResponse.server_error(message=f'数据库重置密码操作失败: {str(e)}')
