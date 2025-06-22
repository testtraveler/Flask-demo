"""用户相关业务逻辑服务"""
from typing import Optional, List, Tuple, Dict
from sqlalchemy.orm import Session
from ..models.user import User
from ..schemas.user_schema import (
    UserCreate,
    UserUpdate, 
    UserRead,
    UserResponse,
    UserPasswordReset
)
from ..utils.response import APIResponse
from ..utils.security import hash_password, generate_salt
from ..utils.validation import (
    validate_phone_number,
    validate_email,
    validate_password,
    validate_user_uniqueness
)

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

    def create_user(self, user_data: UserCreate) -> Tuple[APIResponse, int]:
        """创建新用户
        
        Args:
            user_data (UserCreate): 包含用户信息的创建数据传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码(201表示成功, 400表示验证错误, 409表示冲突)
        """
        # 验证手机号格式
        if user_data.phone_number and not validate_phone_number(user_data.phone_number):
            return APIResponse.validation_error("无效的手机号格式")

        # 验证邮箱格式
        if user_data.email and not validate_email(user_data.email):
            return APIResponse.validation_error("无效的邮箱格式")

        # 验证密码强度
        if not validate_password(user_data.password):
            return APIResponse.validation_error("密码强度不足")

        # 检查手机号或邮箱是否唯一
        if not validate_user_uniqueness(
            self.db,
            user_data.phone_number,
            user_data.email
        ):
            return APIResponse.conflict("手机号或邮箱已被注册")

        # 生成密码盐和哈希
        salt = generate_salt()
        password_hash = hash_password(user_data.password, salt)

        # 创建新用户
        user = User(
            user_role_id=user_data.user_role_id,
            phone_number=user_data.phone_number,
            email=user_data.email,
            password_hash=password_hash,
            password_salt=salt,
            full_name=user_data.full_name
        )
        
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        
        return APIResponse.created(
            data=user.to_dict(),
            message="用户创建成功"
        )

    def get_user_by_uuid(self, user_uuid: str) -> Tuple[APIResponse, int]:
        """根据用户UUID查询用户详情
        
        Args:
            user_uuid (str): 用户的唯一标识符

        Returns:
            Tuple[APIResponse, int]: 
                成功时返回包含用户详情的响应元组, 
                用户不存在时返回404状态码
        """
        user_id = User.get_id_by_uuid(self.db, user_uuid)
        if not user_id:
            return APIResponse.not_found("未找到该用户, 请检查UUID是否正确")
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            return APIResponse.not_found("未找到该用户")
            
        return APIResponse.success(data=user.to_dict())

    def get_all_users(self) -> List[UserRead]:
        """获取系统中所有用户列表
        
        Returns:
            List[UserRead]: 包含所有用户信息的列表, 
                每个元素都是UserRead模式的Pydantic模型实例
        """
        users = self.db.query(User).all()
        return [UserRead.model_validate(user) for user in users]

    def update_user(self, user_uuid: str, user_data: UserUpdate) -> Tuple[APIResponse, int]:
        """更新指定用户的信息
        
        Args:
            user_uuid (str): 要更新的用户UUID
            user_data (UserUpdate): 包含更新数据的传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码(200表示成功, 400表示验证错误, 404表示未找到, 409表示冲突)
        """
        user_id = User.get_id_by_uuid(self.db, user_uuid)
        if not user_id:
            return APIResponse.not_found("未找到该用户, 请检查UUID是否正确")
            
        user = self.db.query(User).filter(User.id == user_id).first()
        
        if not user:
            return APIResponse.not_found("未找到该用户")
            
        if user_data.phone_number:
            if not validate_phone_number(user_data.phone_number):
                return APIResponse.validation_error("无效的手机号格式")
                
            # 检查手机号是否已被其他用户使用
            existing_user = self.db.query(User).filter(
                User.phone_number == user_data.phone_number,
                User.id != user.id
            ).first()
            
            if existing_user:
                return APIResponse.conflict("手机号已被其他用户使用")
                
            user.phone_number = user_data.phone_number
            
        if user_data.email:
            if not validate_email(user_data.email):
                return APIResponse.validation_error("无效的邮箱格式")
                
            # 检查邮箱是否已被其他用户使用
            existing_user = self.db.query(User).filter(
                User.email == user_data.email,
                User.id != user.id
            ).first()
            
            if existing_user:
                return APIResponse.conflict("邮箱已被其他用户使用")
                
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

    def delete_user(self, user_uuid: str) -> Tuple[APIResponse, int]:
        """从系统中永久删除指定用户
        
        Args:
            user_uuid (str): 要删除的用户UUID

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码(200表示成功, 404表示未找到)

        Warning:
            此操作不可逆, 会永久删除用户数据
        """
        user_id = User.get_id_by_uuid(self.db, user_uuid)
        if not user_id:
            return APIResponse.not_found("未找到该用户, 请检查UUID是否正确")
        
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            return APIResponse.not_found("未找到该用户")
            
        self.db.delete(user)
        self.db.commit()
        
        return APIResponse.success(message="用户删除成功")

    def reset_password(self, user_uuid: str, password_data: UserPasswordReset) -> Tuple[APIResponse, int]:
        """重置用户密码
        
        Args:
            user_uuid (str): 要重置密码的用户UUID
            password_data (UserPasswordReset): 包含密码信息的传输对象

        Returns:
            Tuple[APIResponse, int]: 包含JSON响应数据和HTTP状态码的元组
                APIResponse: 包含操作结果的JSON响应对象
                int: HTTP状态码(200表示成功, 400表示验证错误, 404表示未找到)
        """
        user_id = User.get_id_by_uuid(self.db, user_uuid)
        if not user_id:
            return APIResponse.not_found("未找到该用户, 请检查UUID是否正确")
            
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            return APIResponse.not_found("未找到该用户")

        # 验证新密码强度
        if not validate_password(password_data.new_password):
            return APIResponse.validation_error("新密码强度不足")

        # 验证当前密码是否正确
        current_hash = hash_password(password_data.current_password, user.password_salt)
        if current_hash != user.password_hash:
            return APIResponse.validation_error("当前密码不正确")

        # 生成新密码盐和哈希
        new_salt = generate_salt()
        new_hash = hash_password(password_data.new_password, new_salt)

        # 更新密码
        user.password_hash = new_hash
        user.password_salt = new_salt
        
        self.db.commit()
        
        return APIResponse.success(message="密码重置成功")
