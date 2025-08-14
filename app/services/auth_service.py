"""认证相关业务逻辑服务"""
from flask import current_app
from flask_login import login_user
from typing import Tuple, Optional
from datetime import datetime, timedelta, timezone
import jwt
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError, IntegrityError
from ..models.user import User
from ..models.user_role import UserRole
from ..schemas.auth_schema import LoginRequest, RegisterRequest, TokenResponse
from ..schemas.user_schema import UserResponse
from ..utils.response import APIResponse
from ..utils.security import verify_password, generate_salt, hash_password

class AuthService:
    """提供认证相关操作的业务逻辑服务
    
    该类封装了用户的登录、注册和令牌验证等认证相关操作，
    通过数据库会话与持久层交互。
    """
    
    def __init__(self, db: Session):
        """初始化AuthService实例
        
        Args:
            db (Session): SQLAlchemy数据库会话实例
        """
        self.db = db
        self.token_blacklist = set()  # 简单的内存黑名单

    def create_access_token(self, user_id: int) -> str:
        """生成JWT访问令牌
        
        Args:
            user_id (int): 用户ID

        Returns:
            str: JWT访问令牌
        """
        user = self.db.query(User).filter(User.id == user_id).first()
        if not user:
            raise ValueError("未找到该用户, 请检查ID是否正确")
        expire_minutes = current_app.config['JWT_ACCESS_TOKEN_EXPIRES']
        expires_delta = timedelta(minutes=expire_minutes)
        to_encode = {
            "sub": user.id,
            "exp": datetime.now(timezone.utc) + (expires_delta or timedelta(minutes=expire_minutes))
        }
        return jwt.encode(
            to_encode,
            current_app.config['JWT_SECRET_KEY'],
            algorithm=current_app.config['ALGORITHM']
        )

    def authenticate(self, login_data: LoginRequest) -> Tuple[APIResponse, int]:
        """验证用户凭据并返回访问令牌
        
        Args:
            login_data (LoginRequest): 包含登录信息的请求模型

        Returns:
            Tuple[APIResponse, int]: 
                成功时返回包含用户信息和令牌的响应元组,
                验证失败时返回相应的错误响应
        """
        try:
            user = self.db.query(User).filter(User.full_name == login_data.full_name).first()
            if not user:
                return APIResponse.not_found("用户不存在，请检查用户名是否正确")
            
            if not verify_password(login_data.password, user.password_salt, user.password_hash):
                return APIResponse.unauthorized("密码错误")
            
            # 更新用户验证状态并记录
            user.is_verified = True
            self.db.commit()
            current_app.logger.info(f"用户验证状态更新: {user.full_name} is_verified=True")
            
            access_token = self.create_access_token(user_id=user.id)
            
            user_data = UserResponse.model_validate(user).model_dump()
            user_data['is_verified'] = True  # 确保包含验证状态
            
            return APIResponse.success(
                data={
                    "user": user_data,
                    "token": TokenResponse(
                        access_token=access_token,
                        token_type="bearer"
                    ).model_dump(),
                    "verification_status": True
                },
                message="登录成功，账户已验证"
            )
        except SQLAlchemyError as e:
            self.db.rollback()
            return APIResponse.server_error(message=f'数据库认证操作失败: {str(e)}')

    def register(self, user_role_uuid: str | bytes ,register_data: RegisterRequest) -> Tuple[APIResponse, int]:
        """注册新用户并返回访问令牌
        
        Args:
            user_role_uuid (str | bytes): 用户角色UUID
            register_data (RegisterRequest): 包含注册信息的请求模型

        Returns:
            Tuple[APIResponse, int]: 
                成功时返回包含用户信息和令牌的响应元组,
                验证失败时返回相应的错误响应
        """
        try:
            user_role_id = UserRole.get_id_by_uuid(self.db, user_role_uuid)
            if not user_role_id:
                return APIResponse.not_found("未找到该用户角色, 请检查UUID是否正确")
            
            if self.db.query(User).filter(User.email == register_data.email).first():
                return APIResponse.conflict("该邮箱已被注册")
            
            if register_data.phone_number and self.db.query(User).filter(
                User.phone_number == register_data.phone_number
            ).first():
                return APIResponse.conflict("该手机号已被注册")
            
            current_app.logger.info(f"开始创建用户: {register_data.email}")
            password_salt = generate_salt()
            password_hash = hash_password(register_data.password, password_salt)
            
            new_user = User(
                user_role_id=user_role_id,
                phone_number=register_data.phone_number,
                email=register_data.email,
                password_hash=password_hash,
                password_salt=password_salt,
                full_name=register_data.full_name,
                gender=register_data.gender
            )
            
            self.db.add(new_user)
            self.db.commit()
            current_app.logger.info(f"用户创建成功: {new_user.id}")

            current_app.logger.info("生成访问令牌")
            access_token = self.create_access_token(user_id=new_user.id)
            current_app.logger.info(f"令牌生成完成: {new_user.id}")
            
            # 验证token类型
            if not isinstance(access_token, str):
                current_app.logger.error(f"无效的令牌类型: {type(access_token)}")
                return APIResponse.server_error("令牌生成失败")
            
            try:
                response_data = {
                    "user": UserResponse.model_validate(new_user).model_dump(),
                    "token": {
                        "access_token": str(access_token),
                        "token_type": "bearer"
                    },
                    "redirect": "/auth/login"
                }
                return APIResponse.created(
                    data=response_data,
                    message="注册成功，请登录"
                )
            except Exception as e:
                current_app.logger.error(f"构建响应失败: {str(e)}")
                return APIResponse.server_error("注册处理失败")
        except IntegrityError as e:
            self.db.rollback()
            return APIResponse.conflict(message=f"注册失败: {str(e)}")
        except SQLAlchemyError as e:
            self.db.rollback()
            return APIResponse.server_error(message=f'数据库注册操作失败: {str(e)}')

    def verify_token(self, token: str) -> Tuple[Optional[User], Optional[str]]:
        """验证JWT令牌并返回关联的用户
        
        Args:
            token (str): JWT访问令牌
            
        Returns:
            Tuple[Optional[User], Optional[str]]: 
                成功时返回(用户对象, None),
                失败时返回(None, 错误信息)
        """
        try:
            # 检查令牌是否在黑名单中
            if token in self.token_blacklist:
                return None, "令牌已失效"
            
            payload = jwt.decode(
                token,
                current_app.config['JWT_SECRET_KEY'],
                algorithms=[current_app.config['ALGORITHM']]
            )
            user_id: int = payload.get("sub")
            if not user_id:
                return None, "无效的令牌"

            user = self.db.query(User).filter(User.id == user_id).first()
            if not user:
                return None, "用户不存在"
            
            return user, None
            
        except jwt.ExpiredSignatureError:
            return None, "令牌已过期"
        except jwt.InvalidTokenError:
            return None, "无效的令牌"

    def invalidate_token(self, token: str) -> Tuple[APIResponse, int]:
        try:
            # 验证令牌
            payload = jwt.decode(
                token,
                current_app.config['JWT_SECRET_KEY'],
                algorithms=[current_app.config['ALGORITHM']],
                options={'verify_exp': False}  # 允许过期令牌加入黑名单
            )
            
            # 获取用户ID并更新验证状态
            user_id = payload.get("sub")
            if user_id:
                user = self.db.query(User).filter(User.id == user_id).first()
                if user:
                    user.is_verified = False
                    self.db.commit()
                    current_app.logger.info(f"用户验证状态更新: {user.full_name} is_verified=False")
            
            # 将令牌加入黑名单
            self.token_blacklist.add(token)
            
            return APIResponse.success(
                data={
                    "verification_status": False
                },
                message="登出成功，账户验证状态已重置"
            )
        except jwt.InvalidTokenError:
            return APIResponse.unauthorized("无效的令牌")
        except Exception as e:
            current_app.logger.error(f"登出异常: {str(e)}")
            return APIResponse.server_error("登出处理失败")



