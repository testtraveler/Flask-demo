import unittest
from datetime import datetime, timedelta, timezone
from uuid_extensions import uuid7
from app import create_app
from app.db import get_db_session, init_db, drop_db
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
        cls._create_shared_data()

    @classmethod
    def _create_shared_data(cls):
        """创建所有测试共享的基础数据（仅创建一次）"""
        # 创建用户角色（如果不存在）
        customer_role = cls.session.scalars(
            select(UserRole).where(UserRole.role_name == 'customer')
        ).first()
        companion_role = cls.session.scalars(
            select(UserRole).where(UserRole.role_name == 'companion')
        ).first()

        if not customer_role:
            customer_role = UserRole(role_name='customer')
            cls.session.add(customer_role)
            cls.session.commit()
        cls.customer_role_id = customer_role.id

        if not companion_role:
            companion_role = UserRole(role_name='companion')
            cls.session.add(companion_role)
            cls.session.commit()
        cls.companion_role_id = companion_role.id

        # 创建认证（如果不存在）
        certification = cls.session.scalars(
            select(Certification).where(Certification.name == '基础认证')
        ).first()
        if not certification:
            certification = Certification(
                name='基础认证',
                description='基础陪伴服务认证'
            )
            cls.session.add(certification)
            cls.session.commit()
        cls.certification_id = certification.id

        # 创建服务类型（如果不存在）
        service_type = cls.session.scalars(
            select(ServiceType).where(ServiceType.name == '陪伴服务')
        ).first()
        if not service_type:
            service_type = ServiceType(
                name='陪伴服务',
                description='基础陪伴服务'
            )
            cls.session.add(service_type)
            cls.session.commit()
        cls.service_type_id = service_type.id

        # 创建订单状态（如果不存在）
        order_status = cls.session.scalars(
            select(OrderStatus).where(OrderStatus.status == 'pending')
        ).first()
        if not order_status:
            order_status = OrderStatus(status='pending')
            cls.session.add(order_status)
            cls.session.commit()
        cls.order_status_id = order_status.id

    @classmethod
    def tearDownClass(cls):
        """清理测试数据库"""
        cls.session.close()
        drop_db(cls.app)
        cls.app_context.pop()

    def setUp(self):
        """为每个测试创建新会话并初始化数据"""
        self.session = get_db_session()
        self._cleanup_test_data()

    def tearDown(self):
        """回滚并关闭会话"""
        self.session.rollback()
        self.session.close()

    def _cleanup_test_data(self):
        """清理测试数据（不影响基础数据）"""
        # 清理Alert、ServiceOrder、Companion、User表
        tables = [Alert, ServiceOrder, Companion, User]
        for table in tables:
            self.session.execute(delete(table))
        self.session.commit()

    def _create_test_data(self):
        """创建测试所需的用户和服务订单"""
        # 从数据库获取角色
        customer_role = self.session.get(UserRole, self.customer_role_id)
        companion_role = self.session.get(UserRole, self.companion_role_id)

        # 创建客户用户
        customer = User(
            full_name='测试客户',
            email='customer@test.com',
            password_hash='test_hash',
            password_salt='test_salt',
            phone_number='13800138001',
            user_role_id=customer_role.id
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
            user_role_id=companion_role.id
        )
        self.session.add(companion_user)
        self.session.commit()

        # 创建陪伴者记录
        companion = Companion(
            user_id=companion_user.id,
            certification_id=self.certification_id
        )
        self.session.add(companion)
        self.session.commit()

        # 创建服务订单
        service_order = ServiceOrder(
            customer_id=customer.id,
            companion_id=companion.id,
            service_type_id=self.service_type_id,
            order_status_id=self.order_status_id,
            scheduled_time=datetime.now(timezone.utc) + timedelta(days=1),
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
        self.assertIsNotNone(retrieved.triggered_at)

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
        # 手动设置相同的UUID以触发唯一约束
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

        # 构建预期的repr字符串，确保格式完全匹配
        expected = (
            f'<Alert id={alert.id} uuid={alert.uuid_str} '
            f'user_id={alert.user_id} service_order_id={alert.service_order_id} '
            f'alert_type=Service severity=Medium '
            f'triggered_at={alert.triggered_at} resolved_at={alert.resolved_at} '
            f'message="服务告警">'
        )

        # 获取实际的repr字符串
        actual_repr = repr(alert)

        # 执行更严格的断言，确保两个字符串完全相同
        self.assertEqual(expected.strip(), actual_repr.strip())

        # 额外检查：比较字符串的每个字符
        if expected != actual_repr:
            for i, (exp_char, act_char) in enumerate(zip(expected, actual_repr)):
                if exp_char != act_char:
                    print(f"字符不匹配在位置 {i}:")
                    print(f"预期字符: '{exp_char}', ASCII码: {ord(exp_char)}")
                    print(f"实际字符: '{act_char}', ASCII码: {ord(act_char)}")
                    break
            # 输出字符串长度
            print(f"预期字符串长度: {len(expected)}")
            print(f"实际字符串长度: {len(actual_repr)}")
            self.fail("字符串不完全相同")


if __name__ == '__main__':
    unittest.main()