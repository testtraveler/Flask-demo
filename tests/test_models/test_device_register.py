import unittest
from app.model import engine
from app.models import Base
from app.models.device_registry import DeviceRegistry
from app.models.user import User
from app.models.user_role import UserRole
from sqlalchemy.orm import sessionmaker
from sqlalchemy import delete, inspect
from datetime import datetime

class TestDeviceRegistry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """设置测试数据库和会话"""
        cls.Session = sessionmaker(bind=engine)
        Base.metadata.drop_all(engine)
        Base.metadata.create_all(engine)

    @classmethod
    def tearDownClass(cls):
        """清理测试数据库"""
        Base.metadata.drop_all(engine)

    def setUp(self):
        """为每个测试创建新会话"""
        self.session = self.Session()

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        # 额外清理：删除所有DeviceRegistry记录（确保测试间数据隔离）
        self.session.execute(delete(DeviceRegistry))
        self.session.commit()
        self.session.close()

    def test_model_attributes(self):
        """测试DeviceRegistry是否具有正确的属性"""
        self.assertTrue(hasattr(DeviceRegistry, 'id'))
        self.assertTrue(hasattr(DeviceRegistry, 'uuid'))
        self.assertTrue(hasattr(DeviceRegistry, 'user_id'))
        self.assertTrue(hasattr(DeviceRegistry, 'device_type'))
        self.assertTrue(hasattr(DeviceRegistry, 'mac_address'))
        self.assertTrue(hasattr(DeviceRegistry, 'is_active'))
        self.assertTrue(hasattr(DeviceRegistry, 'registered_at'))
        self.assertTrue(hasattr(DeviceRegistry, 'last_active'))

    def test_field_types_and_constraints(self):
        """测试字段类型和约束"""
        columns = inspect(DeviceRegistry).columns
        
        # 验证id字段
        self.assertEqual(columns.id.type.__class__.__name__, 'BIGINT')
        self.assertTrue(columns.id.primary_key)
        self.assertTrue(columns.id.autoincrement)
        
        # 验证uuid字段
        self.assertEqual(columns.uuid.type.__class__.__name__, 'BINARY')
        self.assertEqual(columns.uuid.type.length, 16)
        self.assertTrue(columns.uuid.unique)
        
        # 验证user_id字段
        self.assertEqual(columns.user_id.type.__class__.__name__, 'BIGINT')
        self.assertFalse(columns.user_id.nullable)
        
        # 验证device_type字段
        self.assertEqual(columns.device_type.type.__class__.__name__, 'VARCHAR')
        self.assertEqual(columns.device_type.type.length, 20)
        self.assertFalse(columns.device_type.nullable)
        
        # 验证mac_address字段
        self.assertEqual(columns.mac_address.type.__class__.__name__, 'VARCHAR')
        self.assertEqual(columns.mac_address.type.length, 17)
        self.assertFalse(columns.mac_address.nullable)
        
        # 验证is_active字段
        self.assertEqual(columns.is_active.type.__class__.__name__, 'BOOLEAN')
        self.assertFalse(columns.is_active.nullable)
        
        # 验证registered_at字段
        self.assertEqual(columns.registered_at.type.__class__.__name__, 'TIMESTAMP')
        self.assertFalse(columns.registered_at.nullable)
        
        # 验证last_active字段
        self.assertEqual(columns.last_active.type.__class__.__name__, 'TIMESTAMP')
        self.assertTrue(columns.last_active.nullable)

    def test_create_device_registry(self):
        """测试创建新的DeviceRegistry"""
        # 创建一个用户角色
        role = UserRole(role_name='customer')
        self.session.add(role)
        self.session.commit()
        
        # 创建一个用户
        user = User(
            user_role_id=role.id,
            phone_number='1234567890',
            password_hash='test_hash',
            full_name='Test User'
        )
        self.session.add(user)
        self.session.commit()
        
        # 创建一个设备注册
        device_registry = DeviceRegistry(
            user_id=user.id,
            device_type='Test Device',
            mac_address='00:11:22:33:44:55'
        )
        self.session.add(device_registry)
        self.session.commit()
        
        retrieved = self.session.get(DeviceRegistry, device_registry.id)
        self.assertEqual(retrieved.device_type, 'Test Device')
        self.assertEqual(retrieved.mac_address, '00:11:22:33:44:55')
        self.assertIsNotNone(retrieved.uuid)  # 验证UUID自动生成

    def test_unique_user_id_constraint(self):
        """测试用户ID唯一性约束"""
        # 创建一个用户角色
        role = UserRole(role_name='customer')
        self.session.add(role)
        self.session.commit()
        
        # 创建一个用户
        user = User(
            user_role_id=role.id,
            phone_number='1234567890',
            password_hash='test_hash',
            full_name='Test User'
        )
        self.session.add(user)
        self.session.commit()
        
        # 创建第一个设备注册
        device_registry1 = DeviceRegistry(
            user_id=user.id,
            device_type='Test Device 1',
            mac_address='00:11:22:33:44:55'
        )
        self.session.add(device_registry1)
        self.session.commit()
        
        # 创建第二个设备注册，使用相同的user_id
        device_registry2 = DeviceRegistry(
            user_id=user.id,
            device_type='Test Device 2',
            mac_address='00:11:22:33:44:66'
        )
        self.session.add(device_registry2)
        with self.assertRaises(Exception):
            self.session.commit()
        self.session.rollback()

    def test_unique_mac_address_constraint(self):
        """测试MAC地址唯一性约束"""
        # 创建一个用户角色
        role = UserRole(role_name='customer')
        self.session.add(role)
        self.session.commit()
        
        # 创建一个用户
        user = User(
            user_role_id=role.id,
            phone_number='1234567890',
            password_hash='test_hash',
            full_name='Test User'
        )
        self.session.add(user)
        self.session.commit()
        
        # 创建第一个设备注册
        device_registry1 = DeviceRegistry(
            user_id=user.id,
            device_type='Test Device 1',
            mac_address='00:11:22:33:44:55'
        )
        self.session.add(device_registry1)
        self.session.commit()
        
        # 创建第二个设备注册，使用相同的mac_address
        device_registry2 = DeviceRegistry(
            user_id=user.id,
            device_type='Test Device 2',
            mac_address='00:11:22:33:44:55'
        )
        self.session.add(device_registry2)
        with self.assertRaises(Exception):
            self.session.commit()
        self.session.rollback()

    def test_valid_mac_address(self):
        """测试有效的MAC地址"""
        # 创建一个用户角色
        role = UserRole(role_name='customer')
        self.session.add(role)
        self.session.commit()
        
        # 创建一个用户
        user = User(
            user_role_id=role.id,
            phone_number='1234567890',
            password_hash='test_hash',
            full_name='Test User'
        )
        self.session.add(user)
        self.session.commit()
        
        # 创建一个设备注册
        device_registry = DeviceRegistry(
            user_id=user.id,
            device_type='Test Device',
            mac_address='00:11:22:33:44:55'
        )
        self.session.add(device_registry)
        self.session.commit()

    def test_invalid_mac_address(self):
        """测试无效的MAC地址"""
        # 创建一个用户角色
        role = UserRole(role_name='customer')
        self.session.add(role)
        self.session.commit()
        
        # 创建一个用户
        user = User(
            user_role_id=role.id,
            phone_number='1234567890',
            password_hash='test_hash',
            full_name='Test User'
        )
        self.session.add(user)
        self.session.commit()
        
        # 创建一个设备注册，使用无效的MAC地址
        with self.assertRaises(Exception):
            device_registry = DeviceRegistry(
                user_id=user.id,
                device_type='Test Device',
                mac_address='invalid_mac_address'
            )
            self.session.add(device_registry)
            self.session.commit()
        self.session.rollback()

    def test_repr_method(self):
        """测试__repr__方法"""
        # 创建一个用户角色
        role = UserRole(role_name='customer')
        self.session.add(role)
        self.session.commit()
        
        # 创建一个用户
        user = User(
            user_role_id=role.id,
            phone_number='1234567890',
            password_hash='test_hash',
            full_name='Test User'
        )
        self.session.add(user)
        self.session.commit()
        
        # 创建一个设备注册
        device_registry = DeviceRegistry(
            user_id=user.id,
            device_type='Test Device',
            mac_address='00:11:22:33:44:55'
        )
        self.session.add(device_registry)
        self.session.commit()
        expected_repr = (f'<Device {device_registry.id} uuid={device_registry.uuid_str}'
                        f'user_id={device_registry.user_id} device_type=Test Device'
                        f'mac_address=00:11:22:33:44:55 is_active=True'
                        f'registered_at={device_registry.registered_at} last_active={device_registry.last_active}>')
        self.assertEqual(repr(device_registry), expected_repr)

if __name__ == '__main__':
    unittest.main()