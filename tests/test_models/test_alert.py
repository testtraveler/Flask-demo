import unittest
from datetime import datetime, timedelta
from app import create_app
from app.db import init_db, drop_db, get_db_session
from app.models.alert import Alert
from app.models.user import User
from app.models.service_order import ServiceOrder
from app.models.user_role import UserRole
from app.models.service_type import ServiceType
from app.models.order_status import OrderStatus
from app.models.companion import Companion
from app.models.certification import Certification
from sqlalchemy import delete, inspect, select

class TestAlert(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """设置测试应用和数据库"""
        cls.app = create_app('testing')
        cls.app_context = cls.app.app_context()
        cls.app_context.push()
        init_db(cls.app)
        cls.session = get_db_session()

        # 预先创建必要的测试数据
        cls._create_prerequisite_data()

    @classmethod
    def _create_prerequisite_data(cls):
        """创建测试所需的基础数据"""
        # 创建用户角色
        cls.customer_role = UserRole(role_name='customer')
        cls.companion_role = UserRole(role_name='companion')
        cls.session.add_all([cls.customer_role, cls.companion_role])
        cls.session.commit()

        # 创建认证
        cls.certification = Certification(
            name='基础认证',
            description='基础陪伴服务认证'
        )
        cls.session.add(cls.certification)
        cls.session.commit()

        # 创建服务类型
        cls.service_type = ServiceType(
            name='陪伴服务',
            description='基础陪伴服务'
        )
        cls.session.add(cls.service_type)
        cls.session.commit()

        # 创建订单状态
        cls.order_status = OrderStatus(status='pending')
        cls.session.add(cls.order_status)
        cls.session.commit()

    @classmethod
    def tearDownClass(cls):
        """清理测试数据库"""
        cls.session.close()
        drop_db(cls.app)
        cls.app_context.pop()

    def setUp(self):
        """为每个测试创建新会话并清理数据"""
        self.session = get_db_session()
        # 重新查询角色以确保它们绑定到当前会话
        self.customer_role = self.session.get(UserRole, self.customer_role.id)
        self.companion_role = self.session.get(UserRole, self.companion_role.id)
        self._cleanup_test_data()

    def _cleanup_test_data(self):
        """清理测试数据"""
        # 注意清理顺序，先清理有外键约束的表
        tables = [Alert, ServiceOrder, Companion, User]
        for table in tables:
            self.session.execute(delete(table))
        self.session.commit()

    def tearDown(self):
        """回滚并关闭会话"""
        self.session.rollback()
        self.session.close()

    def _create_test_data(self):
        """创建测试所需的用户和服务订单"""
        # 创建客户用户
        customer = User(
            full_name='测试客户',
            email='customer@test.com',
            password_hash='test_hash',
            password_salt='test_salt',
            phone_number='13800138001',
            user_role_id=self.customer_role.id
        )
        self.session.add(customer)
        self.session.commit()
        
        # 创建陪伴者用户
        companion_user = User(
            full_name='测试陪伴者',
            email='companion@test.com',
            password_hash='test_hash',
            password_salt='test_salt',
            phone_number='13800138002',
            user_role_id=self.companion_role.id
        )
        self.session.add(companion_user)
        self.session.commit()

        # 创建陪伴者记录
        companion = Companion(
            user_id=companion_user.id,
            certification_id=self.certification.id
        )
        self.session.add(companion)
        self.session.commit()

        # 创建服务订单
        service_order = ServiceOrder(
            customer_id=customer.id,
            companion_id=companion.id,
            service_type_id=self.service_type.id,
            order_status_id=self.order_status.id,
            scheduled_time=datetime.now() + timedelta(days=1),
            duration_minutes=60,
            address='测试地址'
        )
        self.session.add(service_order)
        self.session.commit()

        return customer, companion_user, service_order

    def test_model_attributes(self):
        """测试Alert是否具有正确的属性"""
        attrs = ['id', 'uuid', 'user_id', 'service_order_id', 
                'alert_type', 'message', 'severity', 
                'triggered_at', 'resolved_at']
        for attr in attrs:
            self.assertTrue(hasattr(Alert, attr))

    def test_create_alert(self):
        """测试创建新的Alert"""
        customer, _, service_order = self._create_test_data()

        alert = Alert(
            user_id=customer.id,
            service_order_id=service_order.id,
            alert_type='System',
            message='测试告警消息',
            severity='High'
        )
        
        self.session.add(alert)
        self.session.commit()

        retrieved = self.session.get(Alert, alert.id)
        self.assertEqual(retrieved.message, '测试告警消息')
        self.assertEqual(retrieved.severity, 'High')

    def test_unique_uuid_constraint(self):
        """测试UUID的唯一性约束"""
        customer, _, service_order = self._create_test_data()

        alert1 = Alert(
            user_id=customer.id,
            service_order_id=service_order.id,
            alert_type='System',
            message='第一个告警',
            severity='High'
        )
        self.session.add(alert1)
        self.session.commit()

        alert2 = Alert(
            user_id=customer.id,
            service_order_id=service_order.id,
            alert_type='System',
            message='第二个告警',
            severity='Medium'
        )
        alert2.uuid = alert1.uuid
        
        self.session.add(alert2)
        with self.assertRaises(Exception):
            self.session.commit()
        self.session.rollback()

    def test_repr_method(self):
        """测试__repr__方法"""
        _, companion, service_order = self._create_test_data()

        alert = Alert(
            user_id=companion.id,
            service_order_id=service_order.id,
            alert_type='Service',
            message='服务告警',
            severity='Medium'
        )
        self.session.add(alert)
        self.session.commit()

        expected = (
            f'<Alert id={alert.id} uuid={alert.uuid.hex} '
            f'user_id={alert.user_id} service_order_id={alert.service_order_id} '
            f'alert_type=Service severity=Medium>'
        )
        self.assertIn(expected, repr(alert))

if __name__ == '__main__':
    unittest.main()