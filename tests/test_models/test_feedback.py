# tests/test_models/test_feedback.py
import unittest
from app.model import engine
from app.models import Base
from app.models.feedback import Feedback
from app.models.user import User
from app.models.user_role import UserRole
from app.models.companion import Companion
from app.models.service_type import ServiceType
from app.models.order_status import OrderStatus
from app.models.service_order import ServiceOrder
from sqlalchemy.orm import sessionmaker
from sqlalchemy import delete
from sqlalchemy.exc import IntegrityError
from datetime import datetime, timedelta

class TestFeedback(unittest.TestCase):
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
        
        # 创建前置数据
        self.customer = User(
            phone_number="13800138000",
            password_hash="securehash",
            full_name="测试客户",
            user_role_id=self.user_role.id
        )
        self.companion = Companion(
            user_id=self.customer.id,
            certification_id="CERT123456"
        )
        self.service_type = ServiceType(
            name="心理咨询",
            description="心理健康咨询服务"
        )
        self.order_status = OrderStatus(
            status="已完成"
        )
        self.session.add_all([
            self.customer, 
            self.companion, 
            self.service_type, 
            self.order_status
        ])
        self.session.commit()
        
        # 创建服务订单
        self.order = ServiceOrder(
            customer_id=self.customer.id,
            service_type_id=self.service_type.id,
            scheduled_time=datetime.now() - timedelta(days=1),
            duration_minutes=60,
            address="测试地址",
            order_status_id=self.order_status.id,
            companion_id=self.companion.id
        )
        self.session.add(self.order)
        self.session.commit()

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        # 清理顺序：Feedback -> ServiceOrder -> 其他模型 -> UserRole
        self.session.execute(delete(Feedback))
        self.session.execute(delete(ServiceOrder))
        self.session.execute(delete(OrderStatus))
        self.session.execute(delete(ServiceType))
        self.session.execute(delete(Companion))
        self.session.execute(delete(User))
        self.session.execute(delete(UserRole))
        self.session.commit()
        self.session.close()

    def test_model_attributes(self):
        """测试Feedback是否具有正确的属性"""
        required_attrs = [
            'id', 'order_id', 'companion_id', 'rating', 
            'comment', 'created_at', 'order', 'companion'
        ]
        for attr in required_attrs:
            self.assertTrue(hasattr(Feedback, attr), f"缺少属性 {attr}")

    def test_feedback_creation(self):
        """测试反馈创建和持久化"""
        test_feedback = Feedback(
            order_id=self.order.id,
            rating=5,
            comment="非常满意的服务"
        )
        self.session.add(test_feedback)
        self.session.commit()
        
        # 验证数据持久化
        retrieved = self.session.get(Feedback, test_feedback.id)
        self.assertEqual(retrieved.rating, 5)
        self.assertEqual(retrieved.comment, "非常满意的服务")
        self.assertEqual(retrieved.order_id, self.order.id)
        self.assertEqual(retrieved.companion_id, self.companion.id)
        self.assertIsNotNone(retrieved.created_at)

    def test_unique_order_id_constraint(self):
        """测试订单ID唯一性约束"""
        # 创建第一个反馈
        feedback1 = Feedback(
            order_id=self.order.id,
            rating=4,
            comment="第一次反馈"
        )
        self.session.add(feedback1)
        self.session.commit()
        
        # 尝试为同一订单创建第二个反馈
        feedback2 = Feedback(
            order_id=self.order.id,
            rating=3,
            comment="重复订单反馈"
        )
        self.session.add(feedback2)
        with self.assertRaises(IntegrityError):
            self.session.commit()

    def test_required_fields(self):
        """测试必填字段约束"""
        required_fields = ['order_id', 'rating']
        test_base = {
            'order_id': self.order.id,
            'rating': 4,
            'comment': None
        }
        
        for field in required_fields:
            invalid_data = test_base.copy()
            invalid_data[field] = None
            with self.subTest(field=field):
                invalid_feedback = Feedback(**invalid_data)
                self.session.add(invalid_feedback)
                with self.assertRaises(IntegrityError):
                    self.session.commit()
                self.session.rollback()

    def test_rating_range_constraint(self):
        """测试评分范围约束"""
        invalid_ratings = [0, 6, -1]
        for rating in invalid_ratings:
            with self.subTest(rating=rating):
                invalid_feedback = Feedback(
                    order_id=self.order.id,
                    rating=rating,
                    comment="无效评分测试"
                )
                self.session.add(invalid_feedback)
                with self.assertRaises(IntegrityError):
                    self.session.commit()
                self.session.rollback()

    def test_relationships(self):
        """测试模型关系"""
        test_feedback = Feedback(
            order_id=self.order.id,
            rating=5,
            comment="关系测试"
        )
        self.session.add(test_feedback)
        self.session.commit()
        
        # 验证关系
        self.assertEqual(test_feedback.order.id, self.order.id)
        self.assertEqual(test_feedback.companion.id, self.companion.id)
        self.assertEqual(test_feedback.order.feedback.id, test_feedback.id)
        self.assertIn(test_feedback, self.companion.feedbacks)
        self.assertEqual(test_feedback.order.location, None)  # 验证与Location的关系

if __name__ == '__main__':
    unittest.main()
