import unittest
from app import create_app
from app.db import init_db, drop_db, get_db_session
from app.models.feedback import Feedback
from app.models.service_order import ServiceOrder
from app.models.companion import Companion
from app.models.user import User
from app.models.user_role import UserRole
from app.models.certification import Certification
from sqlalchemy import delete, inspect
from datetime import datetime

class TestFeedback(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """设置测试应用和数据库"""
        cls.app = create_app('testing')
        cls.app_context = cls.app.app_context()
        cls.app_context.push()
        init_db(cls.app)
        cls.session = get_db_session()

        # 创建认证数据
        cls.certification = Certification(
            name='基础认证',
            description='基础陪伴服务认证'
        )
        cls.session.add(cls.certification)
        cls.session.commit()

    @classmethod
    def tearDownClass(cls):
        """清理测试数据库"""
        cls.session.close()
        drop_db(cls.app)
        cls.app_context.pop()

    def setUp(self):
        """为每个测试创建新会话"""
        self.session = get_db_session()
        # 清理测试数据
        self.session.execute(delete(Feedback))
        self.session.execute(delete(ServiceOrder))
        self.session.execute(delete(Companion))
        self.session.execute(delete(User))
        self.session.execute(delete(UserRole))
        self.session.commit()

    def tearDown(self):
        """回滚并关闭会话"""
        self.session.rollback()
        self.session.close()

    def test_model_attributes(self):
        """测试Feedback是否具有正确的属性"""
        attrs = ['id', 'uuid', 'order_id', 'companion_id', 
                'rating', 'comment', 'created_at']
        for attr in attrs:
            self.assertTrue(hasattr(Feedback, attr))

    def test_create_feedback(self):
        """测试创建新的Feedback"""
        # 创建测试数据
        role = UserRole(role_name='customer')
        self.session.add(role)
        self.session.commit()
        
        user = User(
            user_role_id=role.id,
            phone_number='13800138000',
            password_hash='test_hash',
            password_salt='test_salt',
            email='test@example.com',
            full_name='Test User'
        )
        self.session.add(user)
        self.session.commit()
        
        # 创建Companion时添加certification_id
        companion = Companion(
            user_id=user.id,
            certification_id=self.certification.id
        )
        self.session.add(companion)
        self.session.commit()
        
        service_order = ServiceOrder(
            customer_id=user.id,
            companion_id=companion.id,
            service_type_id=1,
            order_status_id=1,
            scheduled_time=datetime.now(),
            duration_minutes=60,
            address='Test Address'
        )
        self.session.add(service_order)
        self.session.commit()
        
        # 测试创建反馈
        feedback = Feedback(
            order_id=service_order.id,
            companion_id=companion.id,
            rating=5,
            comment='Excellent service!'
        )
        self.session.add(feedback)
        self.session.commit()
        
        retrieved = self.session.get(Feedback, feedback.id)
        self.assertEqual(retrieved.rating, 5)
        self.assertEqual(retrieved.comment, 'Excellent service!')
        self.assertIsNotNone(retrieved.uuid)

    def test_unique_order_id_constraint(self):
        """测试服务订单ID唯一性约束"""
        # 创建测试数据
        role = UserRole(role_name='customer')
        self.session.add(role)
        self.session.commit()
        
        user = User(
            user_role_id=role.id,
            phone_number='13800138001',
            password_hash='test_hash',
            password_salt='test_salt',
            email='test@example.com',
            full_name='Test User'
        )
        self.session.add(user)
        self.session.commit()
        
        # 创建Companion时添加certification_id
        companion = Companion(
            user_id=user.id,
            certification_id=self.certification.id
        )
        self.session.add(companion)
        self.session.commit()
        
        service_order = ServiceOrder(
            customer_id=user.id,
            companion_id=companion.id,
            service_type_id=1,
            order_status_id=1,
            scheduled_time=datetime.now(),
            duration_minutes=60,
            address='Test Address'
        )
        self.session.add(service_order)
        self.session.commit()
        
        # 创建第一个反馈
        feedback1 = Feedback(
            order_id=service_order.id,
            companion_id=companion.id,
            rating=5,
            comment='Excellent service!'
        )
        self.session.add(feedback1)
        self.session.commit()
        
        # 尝试创建第二个反馈（应该失败）
        feedback2 = Feedback(
            order_id=service_order.id,
            companion_id=companion.id,
            rating=4,
            comment='Good service'
        )
        self.session.add(feedback2)
        with self.assertRaises(Exception):
            self.session.commit()
        self.session.rollback()

    def test_rating_constraint(self):
        """测试评分约束"""
        # 创建测试数据
        role = UserRole(role_name='customer')
        self.session.add(role)
        self.session.commit()
        
        user = User(
            user_role_id=role.id,
            phone_number='13800138002',
            password_hash='test_hash',
            password_salt='test_salt',
            email='test@example.com',
            full_name='Test User'
        )
        self.session.add(user)
        self.session.commit()
        
        # 创建Companion时添加certification_id
        companion = Companion(
            user_id=user.id,
            certification_id=self.certification.id
        )
        self.session.add(companion)
        self.session.commit()
        
        service_order = ServiceOrder(
            customer_id=user.id,
            companion_id=companion.id,
            service_type_id=1,
            order_status_id=1,
            scheduled_time=datetime.now(),
            duration_minutes=60,
            address='Test Address'
        )
        self.session.add(service_order)
        self.session.commit()
        
        # 测试无效评分
        with self.assertRaises(Exception):
            feedback = Feedback(
                order_id=service_order.id,
                companion_id=companion.id,
                rating=6,  # 无效评分（假设1-5分）
                comment='Invalid rating'
            )
            self.session.add(feedback)
            self.session.commit()
        self.session.rollback()

    def test_required_fields(self):
        """测试必填字段约束"""
        with self.assertRaises(Exception):
            feedback = Feedback(
                order_id=None,
                companion_id=None,
                rating=None,
                comment=None
            )
            self.session.add(feedback)
            self.session.commit()
        self.session.rollback()

    def test_repr_method(self):
        """测试__repr__方法"""
        # 创建测试数据
        role = UserRole(role_name='customer')
        self.session.add(role)
        self.session.commit()
        
        user = User(
            user_role_id=role.id,
            phone_number='13800138003',
            password_hash='test_hash',
            password_salt='test_salt',
            email='test@example.com',
            full_name='Test User'
        )
        self.session.add(user)
        self.session.commit()
        
        # 创建Companion时添加certification_id
        companion = Companion(
            user_id=user.id,
            certification_id=self.certification.id
        )
        self.session.add(companion)
        self.session.commit()
        
        service_order = ServiceOrder(
            customer_id=user.id,
            companion_id=companion.id,
            service_type_id=1,
            order_status_id=1,
            scheduled_time=datetime.now(),
            duration_minutes=60,
            address='Test Address'
        )
        self.session.add(service_order)
        self.session.commit()
        
        # 创建反馈
        feedback = Feedback(
            order_id=service_order.id,
            companion_id=companion.id,
            rating=5,
            comment='Excellent service!'
        )
        self.session.add(feedback)
        self.session.commit()
        
        expected_repr = (
            f'<Feedback id={feedback.id} uuid={feedback.uuid.hex} '
            f'order_id={feedback.order_id} companion_id={feedback.companion_id} '
            f'rating=5>'
        )
        self.assertIn(expected_repr, repr(feedback))

if __name__ == '__main__':
    unittest.main()