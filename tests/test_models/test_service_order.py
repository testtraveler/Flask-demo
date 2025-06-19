# tests/test_models/test_order.py
import unittest
from datetime import datetime, timedelta
from app.model import engine
from app.models import Base
from app.models.service_order import ServiceOrder
from app.models.user import User
from app.models.user_role import UserRole
from app.models.companion import Companion
from app.models.service_type import ServiceType
from app.models.order_status import OrderStatus
from sqlalchemy.orm import sessionmaker
from sqlalchemy import delete
from sqlalchemy.exc import IntegrityError
import uuid

class TestServiceOrder(unittest.TestCase):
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
        
        # 创建前值用户角色
        self.user_role1 = UserRole(
            role_name="客户"
        )
        self.user_role2 = UserRole(
            role_name="陪伴者"
        )
        # 创建前置服务类型
        self.service_type = ServiceType(
            name="心理咨询",
            description="心理健康咨询服务"
        )
        # 创建前置订单状态
        self.order_status = OrderStatus(
            status="已创建"
        )
        self.session.add_all([self.user_role1, self.user_role2, self.service_type, self.order_status])
        self.session.commit()
        
        # 创建前置用户
        self.user1 = User(
            phone_number="13800138000",
            password_hash="securehash",
            full_name="测试客户",
            user_role_id=self.user_role1.id
        )
        self.user2 = User(
            phone_number="13800138001",
            password_hash="securehash",
            full_name="测试陪伴者",
            user_role_id=self.user_role2.id
        )
        self.session.add_all([self.user1, self.user2])
        self.session.commit()
        
        # 创建陪伴者
        self.companion = Companion(
            user_id=self.user2.id,
            certification_id="123456"
        )
        self.session.add(self.companion)
        self.session.commit()

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        # 清理顺序：ServiceOrder -> 其他模型
        self.session.execute(delete(ServiceOrder))
        self.session.execute(delete(Companion))
        self.session.execute(delete(User))
        self.session.execute(delete(OrderStatus))
        self.session.execute(delete(ServiceType))
        self.session.execute(delete(UserRole))
        self.session.commit()
        self.session.close()

    def test_model_attributes(self):
        """测试ServiceOrder是否具有正确的属性"""
        required_attrs = [
            'id', 'customer_id', 'companion_id', 'service_type_id',
            'scheduled_time', 'duration_minutes', 'address', 'order_status_id',
            'created_at', 'customer', 'companion', 'service_type', 'status',
            'location', 'feedback', 'alerts'
        ]
        for attr in required_attrs:
            self.assertTrue(hasattr(ServiceOrder, attr), f"缺少属性 {attr}")

    def test_order_creation(self):
        """测试订单创建和持久化"""
        test_order = ServiceOrder(
            customer_id=self.customer.id,
            service_type_id=self.service_type.id,
            scheduled_time=datetime.now() + timedelta(days=1),
            duration_minutes=60,
            address="测试地址123号",
            order_status_id=self.order_status.id,
            companion_id=self.companion.id
        )
        self.session.add(test_order)
        self.session.commit()
        
        # 验证数据持久化
        retrieved = self.session.get(ServiceOrder, test_order.id)
        self.assertEqual(retrieved.customer_id, self.customer.id)
        self.assertEqual(retrieved.companion_id, self.companion.id)
        self.assertEqual(retrieved.service_type_id, self.service_type.id)
        self.assertEqual(retrieved.order_status_id, self.order_status.id)
        self.assertIsNotNone(retrieved.created_at)

    def test_required_fields(self):
        """测试必填字段约束"""
        required_fields = ['customer_id', 'service_type_id', 'scheduled_time', 
                         'duration_minutes', 'address', 'order_status_id']
        test_base = {
            'customer_id': self.customer.id,
            'service_type_id': self.service_type.id,
            'scheduled_time': datetime.now() + timedelta(days=1),
            'duration_minutes': 60,
            'address': "测试地址",
            'order_status_id': self.order_status.id,
            'companion_id': self.companion.id
        }
        
        for field in required_fields:
            invalid_data = test_base.copy()
            invalid_data[field] = None
            with self.subTest(field=field):
                invalid_order = ServiceOrder(**invalid_data)
                self.session.add(invalid_order)
                with self.assertRaises(IntegrityError):
                    self.session.commit()
                self.session.rollback()

    def test_relationships(self):
        """测试模型关系"""
        test_order = ServiceOrder(
            customer_id=self.customer.id,
            service_type_id=self.service_type.id,
            scheduled_time=datetime.now() + timedelta(days=1),
            duration_minutes=60,
            address="关系测试地址",
            order_status_id=self.order_status.id,
            companion_id=self.companion.id
        )
        self.session.add(test_order)
        self.session.commit()
        
        # 验证关系
        self.assertEqual(test_order.customer.id, self.customer.id)
        self.assertEqual(test_order.companion.id, self.companion.id)
        self.assertEqual(test_order.service_type.id, self.service_type.id)
        self.assertEqual(test_order.status.id, self.order_status.id)
        self.assertTrue(hasattr(test_order, 'location'))
        self.assertTrue(hasattr(test_order, 'feedback'))
        self.assertTrue(hasattr(test_order, 'alerts'))

if __name__ == '__main__':
    unittest.main()
