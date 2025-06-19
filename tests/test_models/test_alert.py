# tests/test_models/test_alert.py
import unittest
from app.model import engine
from app.models import Base
from app.models.alert import Alert
from app.models.user import User
from app.models.service_order import ServiceOrder
from app.models.service_type import ServiceType
from app.models.order_status import OrderStatus
from sqlalchemy.orm import sessionmaker
from sqlalchemy import delete
from sqlalchemy.exc import IntegrityError
from datetime import datetime, timezone


class TestAlert(unittest.TestCase):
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
        
        # 创建服务订单所需的前置数据
        self.service_type = ServiceType(
            name="心理咨询",
            description="心理健康咨询服务"
        )
        self.order_status = OrderStatus(
            status="进行中"
        )
        
        # 创建服务订单
        self.test_order = ServiceOrder(
            customer_id=self.test_user.id,
            service_type_id=self.service_type.id,
            scheduled_time=datetime.now(timezone.utc),
            duration_minutes=60,
            address="测试地址",
            order_status_id=self.order_status.id,
            companion_id=None
        )
        
        self.session.add_all([
            self.test_user,
            self.service_type,
            self.order_status,
            self.test_order
        ])
        self.session.commit()

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        # 清理顺序：Alert -> ServiceOrder -> 其他模型 -> UserRole
        self.session.execute(delete(Alert))
        self.session.execute(delete(ServiceOrder))
        self.session.execute(delete(OrderStatus))
        self.session.execute(delete(ServiceType))
        self.session.execute(delete(User))
        self.session.execute(delete(UserRole))
        self.session.commit()
        self.session.close()

    def test_model_attributes(self):
        """测试Alert是否具有正确的属性"""
        required_attrs = [
            'id', 'user_id', 'order_id', 'alert_type',
            'message', 'severity', 'triggered_at', 'resolved_at',
            'user', 'order'
        ]
        for attr in required_attrs:
            self.assertTrue(hasattr(Alert, attr), f"缺少属性 {attr}")

    def test_alert_creation(self):
        """测试告警创建和持久化"""
        test_alert = Alert(
            user_id=self.test_user.id,
            order_id=self.test_order.id,
            alert_type="fall_detected",
            message="用户可能跌倒",
            severity=2
        )
        self.session.add(test_alert)
        self.session.commit()
        
        # 验证数据持久化
        retrieved = self.session.get(Alert, test_alert.id)
        self.assertEqual(retrieved.alert_type, "fall_detected")
        self.assertEqual(retrieved.message, "用户可能跌倒")
        self.assertEqual(retrieved.severity, 2)
        self.assertEqual(retrieved.user_id, self.test_user.id)
        self.assertEqual(retrieved.order_id, self.test_order.id)
        self.assertIsNotNone(retrieved.triggered_at)
        self.assertIsNone(retrieved.resolved_at)

    def test_required_fields(self):
        """测试必填字段约束"""
        required_fields = ['user_id', 'alert_type', 'message']
        test_base = {
            'user_id': self.test_user.id,
            'order_id': self.test_order.id,
            'alert_type': "test_alert",
            'message': "测试消息",
            'severity': 1
        }
        
        for field in required_fields:
            invalid_data = test_base.copy()
            invalid_data[field] = None
            with self.subTest(field=field):
                invalid_alert = Alert(**invalid_data)
                self.session.add(invalid_alert)
                with self.assertRaises(IntegrityError):
                    self.session.commit()
                self.session.rollback()

    def test_default_values(self):
        """测试默认值设置"""
        test_alert = Alert(
            user_id=self.test_user.id,
            order_id=self.test_order.id,
            alert_type="test_alert",
            message="测试消息"
            # 不设置severity
        )
        self.session.add(test_alert)
        self.session.commit()
        
        # 验证默认值
        self.assertEqual(test_alert.severity, 1)
        self.assertIsNotNone(test_alert.triggered_at)
        self.assertIsNone(test_alert.resolved_at)

    def test_relationships(self):
        """测试模型关系"""
        test_alert = Alert(
            user_id=self.test_user.id,
            order_id=self.test_order.id,
            alert_type="test_alert",
            message="测试消息"
        )
        self.session.add(test_alert)
        self.session.commit()
        
        # 验证关系
        self.assertEqual(test_alert.user.id, self.test_user.id)
        self.assertEqual(test_alert.order.id, self.test_order.id)
        self.assertEqual(test_alert.order.companion, None)  # 验证订单与陪伴者的关系
        self.assertIn(test_alert, self.test_user.alerts)
        self.assertIn(test_alert, self.test_order.alerts)

if __name__ == '__main__':
    unittest.main()
