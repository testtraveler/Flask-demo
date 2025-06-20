import unittest
from app.model import engine
from app.models import Base
from app.models.alert import Alert
from app.models.user import User
from app.models.service_order import ServiceOrder
from sqlalchemy.orm import sessionmaker
from sqlalchemy import delete, inspect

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
        self.session.execute(delete(ServiceOrder))
        self.session.execute(delete(User))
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
        
        # 验证message字段
        self.assertEqual(columns.message.type.__class__.__name__, 'VARCHAR')
        self.assertEqual(columns.message.type.length, 512)
        self.assertFalse(columns.message.nullable)
        
        # 验证timestamp字段
        self.assertEqual(columns.triggered_at.type.__class__.__name__, 'TIMESTAMP')
        self.assertFalse(columns.triggered_at.nullable)

    def test_create_alert(self):
        """测试创建新的Alert"""
        # 插入测试用户
        user = User(
            user_role_id=1,
            phone_number='1234567890',
            password_hash='test_hash',
            full_name='Test User'
        )
        self.session.add(user)
        self.session.commit()
        
        # 插入测试服务订单
        service_order = ServiceOrder(customer_id=user.id, service_type_id=1, order_status_id=1)
        self.session.add(service_order)
        self.session.commit()
        
        # 创建Alert
        alert = Alert(
            user_id=user.id,
            service_order_id=service_order.id,
            alert_type='System',
            message='test_alert',
            severity='Low'
        )
        self.session.add(alert)
        self.session.commit()
        
        retrieved = self.session.get(Alert, alert.id)
        self.assertEqual(retrieved.message, 'test_alert')
        self.assertEqual(len(retrieved.uuid), 16)  # 验证UUID自动生成

    def test_base_methods(self):
        """测试Base类提供的方法"""
        # 插入测试用户
        user = User(
            user_role_id=1,
            phone_number='1234567890',
            password_hash='test_hash',
            full_name='Test User'
        )
        self.session.add(user)
        self.session.commit()
        
        # 插入测试服务订单
        service_order = ServiceOrder(customer_id=user.id, service_type_id=1, order_status_id=1)
        self.session.add(service_order)
        self.session.commit()
        
        # 创建Alert
        alert = Alert(
            user_id=user.id,
            service_order_id=service_order.id,
            alert_type='System',
            message='test_base_methods',
            severity='Low'
        )
        self.session.add(alert)
        self.session.commit()
        
        # 测试get_by_uuid
        retrieved = Alert.get_by_uuid(self.session, alert.uuid)
        self.assertEqual(retrieved.id, alert.id)
        
        # 测试get_uuid_str_by_id
        uuid_str = Alert.get_uuid_str_by_id(self.session, alert.id)
        self.assertIsInstance(uuid_str, str)
        self.assertEqual(len(uuid_str), 36)  # UUID字符串长度
        
        # 测试get_id_by_uuid_str
        retrieved_id = Alert.get_id_by_uuid_str(self.session, alert.uuid_str)
        self.assertEqual(retrieved_id, alert.id)
        
        # 测试get_uuid_by_id (返回bytes)
        uuid_bytes = Alert.get_uuid_by_id(self.session, alert.id)
        self.assertIsInstance(uuid_bytes, bytes)
        self.assertEqual(len(uuid_bytes), 16)
        
        # 测试get_id_by_uuid
        retrieved_id = Alert.get_id_by_uuid(self.session, alert.uuid)
        self.assertEqual(retrieved_id, alert.id)
        
        # 测试to_dict方法
        alert_dict = alert.to_dict()
        self.assertEqual(alert_dict['message'], 'test_base_methods')
        self.assertEqual(alert_dict['uuid'], alert.uuid_str)

    def test_unique_uuid_constraint(self):
        """测试UUID唯一性约束"""
        # 插入测试用户
        user = User(
            user_role_id=1,
            phone_number='1234567890',
            password_hash='test_hash',
            full_name='Test User'
        )
        self.session.add(user)
        self.session.commit()
        
        # 插入测试服务订单
        service_order = ServiceOrder(customer_id=user.id, service_type_id=1, order_status_id=1)
        self.session.add(service_order)
        self.session.commit()
        
        # 创建第一个Alert
        alert1 = Alert(
            user_id=user.id,
            service_order_id=service_order.id,
            alert_type='System',
            message='alert1',
            severity='Low'
        )
        self.session.add(alert1)
        self.session.commit()
        
        # 创建第二个Alert，使用相同的UUID
        alert2 = Alert(
            user_id=user.id,
            service_order_id=service_order.id,
            alert_type='System',
            message='alert2',
            severity='Low',
            uuid=alert1.uuid  # 相同UUID
        )
        self.session.add(alert2)
        with self.assertRaises(Exception):
            self.session.commit()
        self.session.rollback()

    def test_required_fields(self):
        """测试必填字段约束"""
        with self.assertRaises(Exception):
            alert = Alert(
                user_id=None,
                service_order_id=1,
                alert_type='System',
                message='test_alert',
                severity='Low'
            )
            self.session.add(alert)
            self.session.commit()
        self.session.rollback()

    def test_boundary_conditions(self):
        """测试边界条件"""
        # 插入测试用户
        user = User(
            user_role_id=1,
            phone_number='1234567890',
            password_hash='test_hash',
            full_name='Test User'
        )
        self.session.add(user)
        self.session.commit()
        
        # 插入测试服务订单
        service_order = ServiceOrder(customer_id=user.id, service_type_id=1, order_status_id=1)
        self.session.add(service_order)
        self.session.commit()
        
        # 测试最大长度
        max_length_message = 'a' * 512
        alert = Alert(
            user_id=user.id,
            service_order_id=service_order.id,
            alert_type='System',
            message=max_length_message,
            severity='Low'
        )
        self.session.add(alert)
        self.session.commit()
        
        # 测试超过最大长度
        with self.assertRaises(Exception):
            alert = Alert(
                user_id=user.id,
                service_order_id=service_order.id,
                alert_type='System',
                message='a' * 513,  # 超过最大长度
                severity='Low'
            )
            self.session.add(alert)
            self.session.commit()
        self.session.rollback()
        
        # 测试特殊字符
        special_chars_message = '测试消息@#$%'
        alert = Alert(
            user_id=user.id,
            service_order_id=service_order.id,
            alert_type='System',
            message=special_chars_message,
            severity='Low'
        )
        self.session.add(alert)
        self.session.commit()

    def test_repr_method(self):
        """测试__repr__方法"""
        # 插入测试用户
        user = User(
            user_role_id=1,
            phone_number='1234567890',
            password_hash='test_hash',
            full_name='Test User'
        )
        self.session.add(user)
        self.session.commit()
        
        # 插入测试服务订单
        service_order = ServiceOrder(customer_id=user.id, service_type_id=1, order_status_id=1)
        self.session.add(service_order)
        self.session.commit()
        
        # 创建Alert
        alert = Alert(
            user_id=user.id,
            service_order_id=service_order.id,
            alert_type='System',
            message='test_repr',
            severity='Low'
        )
        self.session.add(alert)
        self.session.commit()
        expected_repr = (f'<Alert id={alert.id} uuid={alert.uuid_str} user_id={alert.user_id} '
                        f'service_order_id={alert.service_order_id} alert_type={alert.alert_type} '
                        f'severity={alert.severity} triggered_at={alert.triggered_at} '
                        f'resolved_at={alert.resolved_at} message="{alert.message}">')
        self.assertEqual(repr(alert), expected_repr)

if __name__ == '__main__':
    unittest.main()