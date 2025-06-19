# tests/test_models/test_order_status.py
import unittest
from app.model import engine
from app.models import Base
from app.models.order_status import OrderStatus
from sqlalchemy.orm import sessionmaker
from sqlalchemy import delete
from sqlalchemy.exc import IntegrityError
from datetime import datetime, timezone

class TestOrderStatus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """初始化测试数据库和会话工厂"""
        cls.Session = sessionmaker(bind=engine)
        Base.metadata.create_all(engine)

    @classmethod
    def tearDownClass(cls):
        """清理测试数据库"""
        Base.metadata.drop_all(engine)

    def setUp(self):
        """为每个测试创建新会话"""
        self.session = self.Session()

    def tearDown(self):
        """清理测试数据并关闭会话"""
        self.session.rollback()
        # 删除所有OrderStatus记录
        self.session.execute(delete(OrderStatus))
        self.session.commit()
        self.session.close()

    def test_model_attributes(self):
        """验证模型属性完整性"""
        self.assertTrue(hasattr(OrderStatus, 'id'))
        self.assertTrue(hasattr(OrderStatus, 'status'))
        self.assertTrue(hasattr(OrderStatus, 'orders'))

    def test_create_status(self):
        """测试订单状态创建与持久化"""
        status = OrderStatus(status="completed")
        self.session.add(status)
        self.session.commit()
        
        # 验证数据读取
        retrieved = self.session.get(OrderStatus, status.id)
        self.assertEqual(retrieved.status, "completed")

    def test_unique_status_constraint(self):
        """测试状态值唯一性约束"""
        # 创建初始状态
        status1 = OrderStatus(status="pending")
        self.session.add(status1)
        self.session.commit()
        
        # 尝试创建重复状态
        status2 = OrderStatus(status="pending")
        self.session.add(status2)
        with self.assertRaises(IntegrityError):
            self.session.commit()

    def test_required_fields(self):
        """测试必填字段校验"""
        # 测试status字段非空约束
        with self.assertRaises(IntegrityError):
            invalid_status = OrderStatus(status=None)
            self.session.add(invalid_status)
            self.session.commit()

    def test_order_relationship(self):
        """测试与ServiceOrder的反向引用"""
        status = OrderStatus(status="in_progress")
        self.session.add(status)
        self.session.commit()
        
        # 验证反向引用存在性
        self.assertTrue(hasattr(status, 'orders'))
        self.assertEqual(len(status.orders), 0)    
        
    def test_status_length_constraint(self):
        """测试状态名称长度约束"""
        # 测试超过长度限制
        with self.assertRaises(Exception):
            long_status = OrderStatus(status="这是一个超过20个字符的状态名称测试")
            self.session.add(long_status)
            self.session.commit()
        self.session.rollback()

    def test_complete_relationship(self):
        """测试与ServiceOrder的完整关系"""
        from app.models.service_order import ServiceOrder
        from app.models.user import User
        from app.models.companion import Companion
        from app.models.service_type import ServiceType
        
        # 创建前置数据
        test_status = OrderStatus(status="matched")
        customer = User(
            phone_number="13800138000",
            password_hash="hash",
            full_name="测试用户",
            user_role_id=1
        )
        companion = Companion(name="测试陪伴者", age=30, gender="男")
        service_type = ServiceType(name="测试服务", description="服务描述")
        
        self.session.add_all([test_status, customer, companion, service_type])
        self.session.commit()
        
        # 创建关联订单
        order = ServiceOrder(
            customer_id=customer.id,
            service_type_id=service_type.id,
            scheduled_time=datetime.now(timezone.utc),
            duration_minutes=60,
            address="测试地址",
            order_status_id=test_status.id,
            companion_id=companion.id
        )
        self.session.add(order)
        self.session.commit()
        
        # 验证关系
        self.assertEqual(len(test_status.orders), 1)
        self.assertEqual(test_status.orders[0].id, order.id)
        self.assertEqual(order.status.id, test_status.id)

if __name__ == '__main__':
    unittest.main()
