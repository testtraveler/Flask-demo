# tests/test_models/test_health_metric.py
import unittest
from app.model import engine
from app.models import Base
from app.models.health_metric import HealthMetric
from app.models.user import User
from app.models.user_role import UserRole
from app.models.device_registry import DeviceRegistry
from sqlalchemy.orm import sessionmaker
from sqlalchemy import delete
from sqlalchemy.exc import IntegrityError
from datetime import datetime

class TestHealthMetric(unittest.TestCase):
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
        """为每个测试创建新会话和前置数据"""
        self.session = self.Session()
        
        # 创建前置用户角色
        self.user_role = UserRole(
            role_name="客户"
        )
        self.session.add(self.user_role)
        self.session.commit()
        
        # 创建前置用户
        self.test_user = User(
            phone_number="13800138000",
            password_hash="securehash",
            full_name="测试用户",
            user_role_id=self.user_role.id
        )
        
        # 创建前置设备
        self.test_device = DeviceRegistry(
            mac_address="00:1A:2B:3C:4D:5E",
            device_type="智能手环",
            user_id=self.test_user.id
        )
        
        self.session.add_all([self.test_user, self.test_device])
        self.session.commit()

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        # 清理顺序：HealthMetric -> DeviceRegistry -> User -> UserRole
        self.session.execute(delete(HealthMetric))
        self.session.execute(delete(DeviceRegistry))
        self.session.execute(delete(User))
        self.session.execute(delete(UserRole))
        self.session.commit()
        self.session.close()

    def test_model_attributes(self):
        """测试HealthMetric是否具有正确的属性"""
        required_attrs = [
            'id', 'user_id', 'device_id', 'heart_rate',
            'blood_pressure', 'fall_detected', 'recorded_at',
            'user', 'device'
        ]
        for attr in required_attrs:
            self.assertTrue(hasattr(HealthMetric, attr), f"缺少属性 {attr}")

    def test_health_metric_creation(self):
        """测试健康指标创建和持久化"""
        test_metric = HealthMetric(
            user_id=self.test_user.id,
            device_id=self.test_device.id,
            heart_rate=72,
            blood_pressure="120/80",
            fall_detected=False
        )
        self.session.add(test_metric)
        self.session.commit()
        
        # 验证数据持久化
        retrieved = self.session.get(HealthMetric, test_metric.id)
        self.assertEqual(retrieved.heart_rate, 72)
        self.assertEqual(retrieved.blood_pressure, "120/80")
        self.assertEqual(retrieved.fall_detected, False)
        self.assertEqual(retrieved.user_id, self.test_user.id)
        self.assertEqual(retrieved.device_id, self.test_device.id)
        self.assertIsNotNone(retrieved.recorded_at)

    def test_required_fields(self):
        """测试必填字段约束"""
        required_fields = ['user_id', 'device_id']
        test_base = {
            'user_id': self.test_user.id,
            'device_id': self.test_device.id,
            'heart_rate': 72,
            'blood_pressure': "120/80",
            'fall_detected': False
        }
        
        for field in required_fields:
            invalid_data = test_base.copy()
            invalid_data[field] = None
            with self.subTest(field=field):
                invalid_metric = HealthMetric(**invalid_data)
                self.session.add(invalid_metric)
                with self.assertRaises(IntegrityError):
                    self.session.commit()
                self.session.rollback()

    def test_default_values(self):
        """测试默认值设置"""
        test_metric = HealthMetric(
            user_id=self.test_user.id,
            device_id=self.test_device.id,
            heart_rate=None,
            blood_pressure=None,
            fall_detected=None  # 不设置fall_detected
        )
        self.session.add(test_metric)
        self.session.commit()
        
        # 验证默认值
        self.assertEqual(test_metric.fall_detected, False)
        self.assertIsNotNone(test_metric.recorded_at)

    def test_relationships(self):
        """测试模型关系"""
        test_metric = HealthMetric(
            user_id=self.test_user.id,
            device_id=self.test_device.id,
            heart_rate=72,
            blood_pressure="120/80",
            fall_detected=False
        )
        self.session.add(test_metric)
        self.session.commit()
        
        # 验证关系
        self.assertEqual(test_metric.user.id, self.test_user.id)
        self.assertEqual(test_metric.device.id, self.test_device.id)
        self.assertEqual(test_metric.device.user.id, self.test_user.id)  # 验证设备与用户的关系
        self.assertIn(test_metric, self.test_user.health_metrics)
        self.assertIn(test_metric, self.test_device.health_metrics)

if __name__ == '__main__':
    unittest.main()
