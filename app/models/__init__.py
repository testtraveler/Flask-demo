from sqlalchemy.orm import DeclarativeBase, Mapped
from sqlalchemy import select
from uuid_extensions import uuid7, uuid7str
from typing import Optional, TypeVar, Type

T = TypeVar('T', bound='Base')
# 声明式基类
class Base(DeclarativeBase):
    """所有Model的基类，添加UUID与ID转换功能"""
    
    @classmethod
    async def get_by_uuid(cls: Type[T], session, uuid_val: str | bytes) -> Optional[T]:
        """
        通过UUID获取实例 (支持字符串或bytes格式)
        示例: await User.get_by_uuid(session, "550e8400-e29b-41d4-a716-446655440000")
        """
        if isinstance(uuid_val, str):
            try:
                uuid_bytes = uuid7(uuid_val).bytes
            except ValueError:
                return None
        else:
            uuid_bytes = uuid_val
            
        stmt = select(cls).where(cls.uuid == uuid_bytes)  # type: ignore
        result = await session.execute(stmt)
        return result.scalars().first()

    @classmethod
    async def get_uuid_by_id(cls: Type[T], session, id_val: int) -> Optional[str]:
        """
        通过ID获取UUID字符串
        示例: await User.get_uuid_by_id(session, 123)
        """
        stmt = select(cls.uuid).where(cls.id == id_val)  # type: ignore
        result = await session.execute(stmt)
        if uuid_bytes := result.scalar_one_or_none():
            return uuid7str(uuid_bytes)
        return None

    @property
    def uuid_str(self) -> str:
        """将二进制UUID转为字符串 (用于API响应)"""
        return uuid7str(self.uuid)  # type: ignore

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


from .alert import Alert
from .companion import Companion
from .companion_skill import CompanionSkill
from .device_registry import DeviceRegistry
from .feedback import Feedback
from .health_metric import HealthMetric
from .location import Location
from .order_status import OrderStatus
from .pet import Pet
from .service_order import ServiceOrder
from .service_type import ServiceType
from .user_role import UserRole
from .user import User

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
    'User'
]