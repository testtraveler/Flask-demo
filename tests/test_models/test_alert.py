import unittest
from app.db import engine
from app.models import Base
from app.models.alert import Alert
from app.models.user import User
from app.models.service_order import ServiceOrder
from app.models.user_role import UserRole
from sqlalchemy.orm import sessionmaker
from sqlalchemy import inspect, delete
from datetime import datetime
from uuid_extensions import uuid7

class TestAlert(unittest.TestCase):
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
        # 额外清理：删除所有Alert记录（确保测试间数据隔离）
        self.session.execute(delete(Alert))
        self.session.commit()
        self.session.close()

    def test_model_attributes(self):
        """测试Alert是否具有正确的属性"""
        self.assertTrue(hasattr(Alert, 'id'))
        self.assertTrue(hasattr(Alert, 'uuid'))
        self.assertTrue(hasattr(Alert, 'user_id'))
        self.assertTrue(hasattr(Alert, 'service_order_id'))
        self.assertTrue(hasattr(Alert, 'alert_type'))
        self.assertTrue(hasattr(Alert, 'message'))
        self.assertTrue(hasattr(Alert, 'severity'))
        self.assertTrue(hasattr(Alert, 'triggered_at'))
        self.assertTrue(hasattr(Alert, 'resolved_at'))

    def test_field_types_and_constraints(self):
        """测试字段类型和约束"""
        columns = inspect(Alert).columns
        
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
        
        # 验证service_order_id字段
        self.assertEqual(columns.service_order_id.type.__class__.__name__, 'BIGINT')
        self.assertTrue(columns.service_order_id.nullable)
        
        # 验证alert_type字段
        self.assertEqual(columns.alert_type.type.__class__.__name__, 'ENUM')
        self.assertFalse(columns.alert_type.nullable)
        
        # 验证message字段
        self.assertEqual(columns.message.type.__class__.__name__, 'VARCHAR')
        self.assertEqual(columns.message.type.length, 512)
        self.assertFalse(columns.message.nullable)
        
        # 验证severity字段
        self.assertEqual(columns.severity.type.__class__.__name__, 'ENUM')
        self.assertFalse(columns.severity.nullable)
        self.assertEqual(columns.severity.default.arg, 'Medium')
        
        # 验证triggered_at字段
        self.assertEqual(columns.triggered_at.type.__class__.__name__, 'TIMESTAMP')
        self.assertFalse(columns.triggered_at.nullable)
        
        # 验证resolved_at字段
        self.assertEqual(columns.resolved_at.type.__class__.__name__, 'TIMESTAMP')
        self.assertTrue(columns.resolved_at.nullable)

    def test_create_alert(self):
        """测试创建新的Alert"""
        # 创建一个用户角色
        user_role = UserRole(role_name='Test Role')
        self.session.add(user_role)
        self.session.commit()

        # 创建一个用户
        user = User(
            full_name='Test User',
            email='test@example.com',
            password_hash='test_hash',
            phone_number='1234567890',
            user_role_id=user_role.id
        )
        self.session.add(user)
        self.session.commit()

        # 创建一个服务订单
        service_order = ServiceOrder(order_number='12345', user_id=user.id)
        self.session.add(service_order)
        self.session.commit()

        # 创建一个告警
        alert = Alert(
            user_id=user.id,
            service_order_id=service_order.id,
            alert_type='System',
            message='这是一个系统告警',
            severity='High'
        )
        self.session.add(alert)
        self.session.commit()

        retrieved = self.session.get(Alert, alert.id)
        self.assertEqual(retrieved.user_id, user.id)
        self.assertEqual(retrieved.service_order_id, service_order.id)
        self.assertEqual(retrieved.alert_type, 'System')
        self.assertEqual(retrieved.message, '这是一个系统告警')
        self.assertEqual(retrieved.severity, 'High')
        self.assertIsNotNone(retrieved.uuid)  # 验证UUID自动生成
        self.assertIsNotNone(retrieved.triggered_at)  # 验证触发时间自动生成

    def test_unique_uuid_constraint(self):
        """测试UUID的唯一性约束"""
        # 创建一个用户角色
        user_role = UserRole(role_name='Test Role')
        self.session.add(user_role)
        self.session.commit()

        # 创建一个用户
        user = User(
            full_name='Test User',
            email='test@example.com',
            password_hash='test_hash',
            phone_number='1234567890',
            user_role_id=user_role.id
        )
        self.session.add(user)
        self.session.commit()

        # 创建一个服务订单
        service_order = ServiceOrder(order_number='12345', user_id=user.id)
        self.session.add(service_order)
        self.session.commit()

        # 创建第一个告警
        alert1 = Alert(
            user_id=user.id,
            service_order_id=service_order.id,
            alert_type='System',
            message='这是一个系统告警',
            severity='High'
        )
        self.session.add(alert1)
        self.session.commit()

        # 创建第二个告警，使用相同的UUID
        alert2 = Alert(
            user_id=user.id,
            service_order_id=service_order.id,
            alert_type='System',
            message='这是另一个系统告警',
            severity='High',
            uuid=alert1.uuid
        )
        self.session.add(alert2)
        with self.assertRaises(Exception):
            self.session.commit()
        self.session.rollback()

    def test_required_fields(self):
        """测试必填字段约束"""
        with self.assertRaises(Exception):
            alert = Alert(
                service_order_id=1,
                alert_type='System',
                message='这是一个系统告警',
                severity='High'
            )
            self.session.add(alert)
            self.session.commit()
        self.session.rollback()

    def test_valid_alert_type(self):
        """测试有效的告警类型"""
        valid_types = ['System', 'Service', 'Billing', 'Security']
        for alert_type in valid_types:
            # 创建一个用户角色
            user_role = UserRole(role_name='Test Role')
            self.session.add(user_role)
            self.session.commit()

            # 创建一个用户
            user = User(
                full_name='Test User',
                email='test@example.com',
                password_hash='test_hash',
                phone_number='1234567890',
                user_role_id=user_role.id
            )
            self.session.add(user)
            self.session.commit()

            # 创建一个服务订单
            service_order = ServiceOrder(order_number='12345', user_id=user.id)
            self.session.add(service_order)
            self.session.commit()

            # 创建一个告警
            alert = Alert(
                user_id=user.id,
                service_order_id=service_order.id,
                alert_type=alert_type,
                message='这是一个系统告警',
                severity='High'
            )
            self.session.add(alert)
            self.session.commit()
            self.session.delete(alert)
            self.session.commit()

    def test_invalid_alert_type(self):
        """测试无效的告警类型"""
        invalid_type = 'InvalidType'
        with self.assertRaises(Exception):
            # 创建一个用户角色
            user_role = UserRole(role_name='Test Role')
            self.session.add(user_role)
            self.session.commit()

            # 创建一个用户
            user = User(
                full_name='Test User',
                email='test@example.com',
                password_hash='test_hash',
                phone_number='1234567890',
                user_role_id=user_role.id
            )
            self.session.add(user)
            self.session.commit()

            # 创建一个服务订单
            service_order = ServiceOrder(order_number='12345', user_id=user.id)
            self.session.add(service_order)
            self.session.commit()

            # 创建一个告警，使用无效的告警类型
            alert = Alert(
                user_id=user.id,
                service_order_id=service_order.id,
                alert_type=invalid_type,
                message='这是一个系统告警',
                severity='High'
            )
            self.session.add(alert)
            self.session.commit()
        self.session.rollback()

    def test_repr_method(self):
        """测试__repr__方法"""
        # 创建一个用户角色
        user_role = UserRole(role_name='Test Role')
        self.session.add(user_role)
        self.session.commit()

        # 创建一个用户
        user = User(
            full_name='Test User',
            email='test@example.com',
            password_hash='test_hash',
            phone_number='1234567890',
            user_role_id=user_role.id
        )
        self.session.add(user)
        self.session.commit()

        # 创建一个服务订单
        service_order = ServiceOrder(order_number='12345', user_id=user.id)
        self.session.add(service_order)
        self.session.commit()

        # 创建一个告警
        alert = Alert(
            user_id=user.id,
            service_order_id=service_order.id,
            alert_type='System',
            message='这是一个系统告警',
            severity='High'
        )
        self.session.add(alert)
        self.session.commit()

        expected_repr = (f'<Alert id={alert.id} uuid={alert.uuid.hex} user_id={alert.user_id} '
                        f'service_order_id={alert.service_order_id} alert_type=System '
                        f'severity=High triggered_at={alert.triggered_at} '
                        f'resolved_at={alert.resolved_at} message="这是一个系统告警">')
        self.assertEqual(repr(alert), expected_repr)

if __name__ == '__main__':
    unittest.main()