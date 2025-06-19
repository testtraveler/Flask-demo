# tests/test_models/test_device_register.py
import unittest
from app.model import engine
from app.models import Base
from app.models.device_registry import DeviceRegistry
from app.models.user import User
from sqlalchemy.orm import sessionmaker
from sqlalchemy import delete
from sqlalchemy.exc import IntegrityError
from datetime import datetime, timezone
import uuid

class TestDeviceRegistry(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """设置测试数据库和会话"""
        cls.Session = sessionmaker(bind=engine)
        Base.metadata.create_all(engine)

    @classmethod
    def tearDownClass(cls):
        """清理测试数据库"""
        Base.metadata.drop_all(engine)

    def setUp(self):
        """为每个测试创建新会话和前置用户"""
        self.session = self.Session()
        
        # 创建前置用户
        self.test_user = User(
            phone_number="13800138000",
            password_hash="securehash",
            full_name="测试用户",
            user_role_id=1  # 假设存在角色ID
        )
        self.session.add(self.test_user)
        self.session.commit()

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        # 清理顺序：先DeviceRegistry后User
        self.session.execute(delete(DeviceRegistry))
        self.session.execute(delete(User))
        self.session.commit()
        self.session.close()

    def test_model_attributes(self):
        """测试DeviceRegistry是否具有正确的属性"""
        required_attrs = [
            'id', 'user_id', 'device_type', 'mac_address',
            'is_active', 'registered_at', 'last_active',
            'user', 'health_metrics'
        ]
        for attr in required_attrs:
            self.assertTrue(hasattr(DeviceRegistry, attr), f"缺少属性 {attr}")

    def test_device_registration(self):
        """测试设备注册和持久化"""
        test_device = DeviceRegistry(
            user_id=self.test_user.id,
            device_type="智能手表",
            mac_address="00:1A:2B:3C:4D:5E"
        )
        self.session.add(test_device)
        self.session.commit()
        
        # 验证数据持久化
        retrieved = self.session.get(DeviceRegistry, test_device.id)
        self.assertEqual(retrieved.device_type, "智能手表")
        self.assertEqual(retrieved.mac_address, "00:1A:2B:3C:4D:5E")
        self.assertTrue(retrieved.is_active)
        self.assertIsInstance(retrieved.registered_at, datetime)

    def test_unique_mac_address_constraint(self):
        """测试MAC地址唯一性约束"""
        # 创建第一个设备
        device1 = DeviceRegistry(
            user_id=self.test_user.id,
            device_type="血压计",
            mac_address="00:1A:2B:3C:4D:5F"
        )
        self.session.add(device1)
        self.session.commit()
        
        # 尝试创建相同MAC地址的设备
        device2 = DeviceRegistry(
            user_id=self.test_user.id,
            device_type="血糖仪",
            mac_address="00:1A:2B:3C:4D:5F"  # 相同MAC地址
        )
        self.session.add(device2)
        with self.assertRaises(IntegrityError):
            self.session.commit()

    def test_required_fields(self):
        """测试必填字段约束"""
        required_fields = ['user_id', 'device_type', 'mac_address']
        test_base = {
            'user_id': self.test_user.id,
            'device_type': "智能手环",
            'mac_address': "00:1A:2B:3C:4D:60"
        }
        
        for field in required_fields:
            invalid_data = test_base.copy()
            invalid_data[field] = None
            with self.subTest(field=field):
                invalid_device = DeviceRegistry(**invalid_data)
                self.session.add(invalid_device)
                with self.assertRaises(IntegrityError):
                    self.session.commit()
                self.session.rollback()

    def test_default_values(self):
        """测试默认值设置"""
        test_device = DeviceRegistry(
            user_id=self.test_user.id,
            device_type="体温计",
            mac_address="00:1A:2B:3C:4D:61"
        )
        self.session.add(test_device)
        self.session.commit()
        
        # 验证默认值
        self.assertTrue(test_device.is_active)
        self.assertIsNotNone(test_device.registered_at)
        self.assertIsNone(test_device.last_active)

    def test_relationships(self):
        """测试模型关系"""
        test_device = DeviceRegistry(
            user_id=self.test_user.id,
            device_type="智能体重秤",
            mac_address="00:1A:2B:3C:4D:62"
        )
        self.session.add(test_device)
        self.session.commit()
        
        # 验证与User的关系
        self.assertEqual(test_device.user.id, self.test_user.id)
        self.assertIn(test_device, self.test_user.devices)
        
        # 验证与HealthMetric的关系
        self.assertTrue(hasattr(test_device, 'health_metrics'))
        self.assertEqual(len(test_device.health_metrics), 0)

if __name__ == '__main__':
    unittest.main()
