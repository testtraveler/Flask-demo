import unittest
from app.model import engine
from app.models import Base
from app.models.health_metric import HealthMetric
from app.models.user import User
from app.models.user_role import UserRole
from app.models.device_registry import DeviceRegistry
from sqlalchemy.orm import sessionmaker
from sqlalchemy import delete, inspect
from datetime import datetime

class TestHealthMetric(unittest.TestCase):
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
        # 额外清理：删除所有HealthMetric记录（确保测试间数据隔离）
        self.session.execute(delete(HealthMetric))
        self.session.commit()
        self.session.close()

    def test_model_attributes(self):
        """测试HealthMetric是否具有正确的属性"""
        self.assertTrue(hasattr(HealthMetric, 'id'))
        self.assertTrue(hasattr(HealthMetric, 'uuid'))
        self.assertTrue(hasattr(HealthMetric, 'user_id'))
        self.assertTrue(hasattr(HealthMetric, 'device_id'))
        self.assertTrue(hasattr(HealthMetric, 'heart_rate'))
        self.assertTrue(hasattr(HealthMetric, 'systolic_pressure'))
        self.assertTrue(hasattr(HealthMetric, 'diastolic_pressure'))
        self.assertTrue(hasattr(HealthMetric, 'fall_detected'))
        self.assertTrue(hasattr(HealthMetric, 'recorded_at'))

    def test_field_types_and_constraints(self):
        """测试字段类型和约束"""
        columns = inspect(HealthMetric).columns
        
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
        
        # 验证device_id字段
        self.assertEqual(columns.device_id.type.__class__.__name__, 'BIGINT')
        self.assertFalse(columns.device_id.nullable)
        
        # 验证heart_rate字段
        self.assertEqual(columns.heart_rate.type.__class__.__name__, 'SMALLINT')
        self.assertFalse(columns.heart_rate.nullable)
        
        # 验证systolic_pressure字段
        self.assertEqual(columns.systolic_pressure.type.__class__.__name__, 'SMALLINT')
        self.assertFalse(columns.systolic_pressure.nullable)
        
        # 验证diastolic_pressure字段
        self.assertEqual(columns.diastolic_pressure.type.__class__.__name__, 'SMALLINT')
        self.assertFalse(columns.diastolic_pressure.nullable)
        
        # 验证fall_detected字段
        self.assertEqual(columns.fall_detected.type.__class__.__name__, 'BOOLEAN')
        self.assertFalse(columns.fall_detected.nullable)
        
        # 验证recorded_at字段
        self.assertEqual(columns.recorded_at.type.__class__.__name__, 'TIMESTAMP')
        self.assertFalse(columns.recorded_at.nullable)

    def test_create_health_metric(self):
        """测试创建新的HealthMetric"""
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
        
        # 创建一个设备
        device = DeviceRegistry(
            user_id=user.id,
            device_type='Test Device',
            mac_address='00:11:22:33:44:55'
        )
        self.session.add(device)
        self.session.commit()
        
        # 创建一个健康监测记录
        health_metric = HealthMetric(
            user_id=user.id,
            device_id=device.id,
            heart_rate=70,
            systolic_pressure=120,
            diastolic_pressure=80,
            fall_detected=False
        )
        self.session.add(health_metric)
        self.session.commit()
        
        retrieved = self.session.get(HealthMetric, health_metric.id)
        self.assertEqual(retrieved.heart_rate, 70)
        self.assertEqual(retrieved.systolic_pressure, 120)
        self.assertEqual(retrieved.diastolic_pressure, 80)
        self.assertFalse(retrieved.fall_detected)
        self.assertIsNotNone(retrieved.uuid)  # 验证UUID自动生成

    def test_required_fields(self):
        """测试必填字段约束"""
        with self.assertRaises(Exception):
            health_metric = HealthMetric(
                user_id=None,
                device_id=None,
                heart_rate=None,
                systolic_pressure=None,
                diastolic_pressure=None,
                fall_detected=None
            )
            self.session.add(health_metric)
            self.session.commit()
        self.session.rollback()

    def test_boundary_conditions(self):
        """测试边界条件"""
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
        
        # 创建一个设备
        device = DeviceRegistry(
            user_id=user.id,
            device_type='Test Device',
            mac_address='00:11:22:33:44:55'
        )
        self.session.add(device)
        self.session.commit()
        
        # 测试心率的最大值
        max_heart_rate = 200
        health_metric = HealthMetric(
            user_id=user.id,
            device_id=device.id,
            heart_rate=max_heart_rate,
            systolic_pressure=120,
            diastolic_pressure=80,
            fall_detected=False
        )
        self.session.add(health_metric)
        self.session.commit()
        
        # 测试超过心率的最大值
        with self.assertRaises(Exception):
            health_metric = HealthMetric(
                user_id=user.id,
                device_id=device.id,
                heart_rate=max_heart_rate + 1,
                systolic_pressure=120,
                diastolic_pressure=80,
                fall_detected=False
            )
            self.session.add(health_metric)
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
        
        # 创建一个设备
        device = DeviceRegistry(
            user_id=user.id,
            device_type='Test Device',
            mac_address='00:11:22:33:44:55'
        )
        self.session.add(device)
        self.session.commit()
        
        # 创建一个健康监测记录
        health_metric = HealthMetric(
            user_id=user.id,
            device_id=device.id,
            heart_rate=70,
            systolic_pressure=120,
            diastolic_pressure=80,
            fall_detected=False
        )
        self.session.add(health_metric)
        self.session.commit()
        expected_repr = (f'<HealthMetric {health_metric.id} uuid={health_metric.uuid_str}'
                        f' user_id={health_metric.user_id} device_id={health_metric.device_id}'
                        f' systolic_pressure=120 diastolic_pressure=80'
                        f' heart_rate=70 fall_detected=False'
                        f' recorded_at={health_metric.recorded_at}>')
        self.assertEqual(repr(health_metric), expected_repr)

if __name__ == '__main__':
    unittest.main()