# tests/test_feedback.py
import unittest
from app.db import engine
from app.models import Base
from app.models.feedback import Feedback
from app.models.service_order import ServiceOrder
from app.models.companion import Companion
from app.models.user import User
from app.models.user_role import UserRole
from sqlalchemy.orm import sessionmaker
from sqlalchemy import delete, inspect
from datetime import datetime

class TestFeedback(unittest.TestCase):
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
        # 额外清理：删除所有Feedback记录（确保测试间数据隔离）
        self.session.execute(delete(Feedback))
        self.session.commit()
        self.session.close()

    def test_model_attributes(self):
        """测试Feedback是否具有正确的属性"""
        self.assertTrue(hasattr(Feedback, 'id'))
        self.assertTrue(hasattr(Feedback, 'uuid'))
        self.assertTrue(hasattr(Feedback, 'order_id'))
        self.assertTrue(hasattr(Feedback, 'companion_id'))
        self.assertTrue(hasattr(Feedback, 'rating'))
        self.assertTrue(hasattr(Feedback, 'comment'))
        self.assertTrue(hasattr(Feedback, 'created_at'))

    def test_field_types_and_constraints(self):
        """测试字段类型和约束"""
        columns = inspect(Feedback).columns
        
        # 验证id字段
        self.assertEqual(columns.id.type.__class__.__name__, 'BIGINT')
        self.assertTrue(columns.id.primary_key)
        self.assertTrue(columns.id.autoincrement)
        
        # 验证uuid字段
        self.assertEqual(columns.uuid.type.__class__.__name__, 'BINARY')
        self.assertEqual(columns.uuid.type.length, 16)
        self.assertTrue(columns.uuid.unique)
        
        # 验证order_id字段
        self.assertEqual(columns.order_id.type.__class__.__name__, 'BIGINT')
        self.assertFalse(columns.order_id.nullable)
        self.assertTrue(columns.order_id.unique)
        
        # 验证companion_id字段
        self.assertEqual(columns.companion_id.type.__class__.__name__, 'BIGINT')
        self.assertFalse(columns.companion_id.nullable)
        self.assertTrue(columns.companion_id.unique)
        
        # 验证rating字段
        self.assertEqual(columns.rating.type.__class__.__name__, 'SMALLINT')
        self.assertFalse(columns.rating.nullable)
        
        # 验证comment字段
        self.assertEqual(columns.comment.type.__class__.__name__, 'TEXT')
        self.assertFalse(columns.comment.nullable)
        
        # 验证created_at字段
        self.assertEqual(columns.created_at.type.__class__.__name__, 'TIMESTAMP')
        self.assertFalse(columns.created_at.nullable)

    def test_create_feedback(self):
        """测试创建新的Feedback"""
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
        
        # 创建一个陪伴者
        companion = Companion(
            user_role_id=role.id,
            phone_number='0987654321',
            password_hash='test_hash',
            full_name='Test Companion'
        )
        self.session.add(companion)
        self.session.commit()
        
        # 创建一个服务订单
        service_order = ServiceOrder(
            customer_id=user.id,
            companion_id=companion.id,
            service_type_id=1,  # 假设存在一个服务类型ID为1
            order_status_id=1,  # 假设存在一个订单状态ID为1
            scheduled_time=datetime.utcnow(),
            duration_minutes=60,
            address='Test Address'
        )
        self.session.add(service_order)
        self.session.commit()
        
        # 创建一个反馈
        feedback = Feedback(
            order_id=service_order.id,
            rating=5,
            comment='Excellent service!'
        )
        self.session.add(feedback)
        self.session.commit()
        
        retrieved = self.session.get(Feedback, feedback.id)
        self.assertEqual(retrieved.rating, 5)
        self.assertEqual(retrieved.comment, 'Excellent service!')
        self.assertIsNotNone(retrieved.uuid)  # 验证UUID自动生成

    def test_unique_order_id_constraint(self):
        """测试服务订单ID唯一性约束"""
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
        
        # 创建一个陪伴者
        companion = Companion(
            user_role_id=role.id,
            phone_number='0987654321',
            password_hash='test_hash',
            full_name='Test Companion'
        )
        self.session.add(companion)
        self.session.commit()
        
        # 创建一个服务订单
        service_order = ServiceOrder(
            customer_id=user.id,
            companion_id=companion.id,
            service_type_id=1,  # 假设存在一个服务类型ID为1
            order_status_id=1,  # 假设存在一个订单状态ID为1
            scheduled_time=datetime.utcnow(),
            duration_minutes=60,
            address='Test Address'
        )
        self.session.add(service_order)
        self.session.commit()
        
        # 创建第一个反馈
        feedback1 = Feedback(
            order_id=service_order.id,
            rating=5,
            comment='Excellent service!'
        )
        self.session.add(feedback1)
        self.session.commit()
        
        # 创建第二个反馈，使用相同的order_id
        feedback2 = Feedback(
            order_id=service_order.id,
            rating=4,
            comment='Good service.'
        )
        self.session.add(feedback2)
        with self.assertRaises(Exception):
            self.session.commit()
        self.session.rollback()

    def test_rating_constraint(self):
        """测试评分约束"""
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
        
        # 创建一个陪伴者
        companion = Companion(
            user_role_id=role.id,
            phone_number='0987654321',
            password_hash='test_hash',
            full_name='Test Companion'
        )
        self.session.add(companion)
        self.session.commit()
        
        # 创建一个服务订单
        service_order = ServiceOrder(
            customer_id=user.id,
            companion_id=companion.id,
            service_type_id=1,  # 假设存在一个服务类型ID为1
            order_status_id=1,  # 假设存在一个订单状态ID为1
            scheduled_time=datetime.utcnow(),
            duration_minutes=60,
            address='Test Address'
        )
        self.session.add(service_order)
        self.session.commit()
        
        # 测试有效评分
        feedback = Feedback(
            order_id=service_order.id,
            rating=5,
            comment='Excellent service!'
        )
        self.session.add(feedback)
        self.session.commit()
        
        # 测试无效评分
        with self.assertRaises(Exception):
            feedback = Feedback(
                order_id=service_order.id,
                rating=6,  # 无效评分
                comment='Excellent service!'
            )
            self.session.add(feedback)
            self.session.commit()
        self.session.rollback()

    def test_required_fields(self):
        """测试必填字段约束"""
        with self.assertRaises(Exception):
            feedback = Feedback(
                order_id=None,
                rating=None,
                comment=None
            )
            self.session.add(feedback)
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
        
        # 创建一个陪伴者
        companion = Companion(
            user_role_id=role.id,
            phone_number='0987654321',
            password_hash='test_hash',
            full_name='Test Companion'
        )
        self.session.add(companion)
        self.session.commit()
        
        # 创建一个服务订单
        service_order = ServiceOrder(
            customer_id=user.id,
            companion_id=companion.id,
            service_type_id=1,  # 假设存在一个服务类型ID为1
            order_status_id=1,  # 假设存在一个订单状态ID为1
            scheduled_time=datetime.utcnow(),
            duration_minutes=60,
            address='Test Address'
        )
        self.session.add(service_order)
        self.session.commit()
        
        # 创建一个反馈
        feedback = Feedback(
            order_id=service_order.id,
            rating=5,
            comment='Excellent service!'
        )
        self.session.add(feedback)
        self.session.commit()
        expected_repr = (f'<Feedback {feedback.id} uuid={feedback.uuid_str} '
                         f'order_id={feedback.order_id} companion_id={feedback.companion_id} '
                         f'rating={feedback.rating} comment={feedback.comment} '
                         f'created_at={feedback.created_at}>')
        self.assertEqual(repr(feedback), expected_repr)

if __name__ == '__main__':
    unittest.main()