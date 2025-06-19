from sqlalchemy.orm import DeclarativeBase
from sqlalchemy import select
from uuid_extensions import uuid7, uuid7str
from uuid import UUID
from typing import Optional, TypeVar, Type

T = TypeVar('T', bound='Base')
# 声明式基类
class Base(DeclarativeBase):
    """所有Model的基类，添加UUID与ID转换功能"""
    
    @classmethod
    def get_by_uuid(cls: Type[T], session, uuid_val: str | bytes) -> Optional[T]:
        """
        通过UUID获取实例 (支持字符串或bytes格式)
        示例: User.get_by_uuid(session, "550e8400-e29b-41d4-a716-446655440000")
        """
        if isinstance(uuid_val, str):
            try:
                uuid_bytes = UUID(uuid_val).bytes
            except ValueError:
                return None
        else:
            uuid_bytes = uuid_val
            
        stmt = select(cls).where(cls.uuid == uuid_bytes)  # type: ignore
        result = session.execute(stmt)
        return result.scalars().first()

    @classmethod
    def get_uuid_str_by_id(cls: Type[T], session, id_val: int) -> Optional[str]:
        """
        通过ID获取UUID字符串
        示例: User.get_uuid_by_id(session, 123)
        """
        stmt = select(cls.uuid).where(cls.id == id_val)  # type: ignore
        result = session.execute(stmt)
        if uuid_bytes := result.scalar_one_or_none():
            return str(UUID(bytes=uuid_bytes))
        return None
    
    @classmethod
    def get_id_by_uuid_str(cls: Type[T], session, uuid_str_val: str) -> Optional[int]:
        """
        通过UUID字符串获取ID
        示例: User.get_id_by_uuid_str(session, "550e8400-e29b-41d4-a716-446655440000")
        """
        try:
            uuid_bytes = UUID(uuid_str_val).bytes
        except ValueError:
            return None
            
        stmt = select(cls.id).where(cls.uuid == uuid_bytes)  # type: ignore
        result = session.execute(stmt)
        return result.scalar_one_or_none()
    
    @classmethod
    def get_uuid_by_id(cls: Type[T], session, id_val: int) -> Optional[bytes]:
        """
        通过ID获取UUID
        示例: User.get_uuid_by_id(session, 123)
        """
        stmt = select(cls.uuid).where(cls.id == id_val)  # type: ignore
        result = session.execute(stmt)
        return result.scalar_one_or_none()
    
    @classmethod
    def get_id_by_uuid(cls: Type[T], session, uuid_val: bytes) -> Optional[int]:
        """
        通过UUID获取ID
        示例: User.get_id_by_uuid(session, b'\x55\x0e\x84\x00\xe2\x9b\x41\xd4\xa7\x16\x44\x66\x55\x44\x00\x00')
        """
        stmt = select(cls.id).where(cls.uuid == uuid_val)  # type: ignore
        result = session.execute(stmt)
        return result.scalar_one_or_none()

    @property
    def uuid_str(self) -> str:
        """将二进制UUID转为字符串 (用于API响应)"""
        return str(UUID(bytes=self.uuid))

    def to_dict(self, exclude: list[str] = None) -> dict:
        """序列化方法，自动将uuid转为字符串"""
        exclude = exclude or []
        if 'uuid' not in exclude:
            exclude.append('uuid')
            
        data = {
            c.name: getattr(self, c.name)
            for c in self.__table__.columns  # type: ignore
            if c.name not in exclude
        }
        data['uuid'] = self.uuid_str  # 确保uuid以字符串形式输出
        return data


from .user_role import UserRole
from .service_type import ServiceType
from .order_status import OrderStatus
from .certification import Certification
from .user import User
from .companion import Companion
from .companion_skill import CompanionSkill
from .pet import Pet
from .service_order import ServiceOrder
from .feedback import Feedback
from .alert import Alert
from .device_registry import DeviceRegistry
from .health_metric import HealthMetric
from .location import Location

__all__ = [
    'Alert',
    'Companion',
    'CompanionSkill',
    'DeviceRegistry',
    'Feedback',
    'HealthMetric',
    'Location',
    'OrderStatus',
    'Pet',
    'ServiceOrder',
    'ServiceType',
    'UserRole',
    'User',
    'Certification',
]