# tests/test_models/test_companion.py
import unittest
from app.model import engine
from app.models import Base
from app.models.companion import Companion
from app.models.user import User
from app.models.user_role import UserRole
from sqlalchemy.orm import sessionmaker
from sqlalchemy import delete
from sqlalchemy.exc import IntegrityError
import uuid

class TestCompanion(unittest.TestCase):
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
        """为每个测试创建新会话和前置用户"""
        self.session = self.Session()
        
        # 创建前置用户角色
        self.test_role = UserRole(
            role_name="测试角色"
        )
        self.session.add(self.test_role)
        self.session.commit()
        
        # 创建前置用户
        self.test_user = User(
            phone_number="13800138000",
            password_hash="securehash",
            full_name="测试用户",
            user_role_id=self.test_role.id
        )
        self.session.add(self.test_user)
        self.session.commit()

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        # 清理顺序：Companion -> User -> UserRole
        self.session.execute(delete(Companion))
        self.session.execute(delete(User))
        self.session.execute(delete(UserRole))
        self.session.commit()
        self.session.close()

    def test_model_attributes(self):
        """测试Companion是否具有正确的属性"""
        required_attrs = [
            'id', 'certification_id', 'service_count', 'avg_rating',
            'user', 'skills', 'orders', 'feedbacks'
        ]
        for attr in required_attrs:
            self.assertTrue(hasattr(Companion, attr), f"缺少属性 {attr}")

    def test_companion_creation(self):
        """测试陪伴者创建和持久化"""
        test_companion = Companion(
            user_id=self.test_user.id,
            certification_id="CERT123456"
        )
        self.session.add(test_companion)
        self.session.commit()
        
        # 验证数据持久化
        retrieved = self.session.get(Companion, test_companion.id)
        self.assertEqual(retrieved.certification_id, "CERT123456")
        self.assertEqual(retrieved.service_count, 0)
        self.assertEqual(float(retrieved.avg_rating), 0.00)

    def test_unique_certification_id_constraint(self):
        """测试认证ID唯一性约束"""
        # 创建第一个陪伴者
        companion1 = Companion(
            user_id=self.test_user.id,
            certification_id="CERT654321"
        )
        self.session.add(companion1)
        self.session.commit()
        
        # 创建第二个用户
        user2 = User(
            phone_number="13800138001",
            password_hash="hash",
            full_name="测试用户2",
            user_role_id=self.test_role.id
        )
        self.session.add(user2)
        self.session.commit()
        
        # 尝试创建相同认证ID的陪伴者
        companion2 = Companion(
            user_id=user2.id,
            certification_id="CERT654321"  # 相同认证ID
        )
        self.session.add(companion2)
        with self.assertRaises(IntegrityError):
            self.session.commit()

    def test_default_values(self):
        """测试默认值设置"""
        test_companion = Companion(
            user_id=self.test_user.id,
            certification_id="CERT789012"
        )
        self.session.add(test_companion)
        self.session.commit()
        
        # 验证默认值
        self.assertEqual(test_companion.service_count, 0)
        self.assertEqual(float(test_companion.avg_rating), 0.00)

    def test_relationships(self):
        """测试模型关系"""
        test_companion = Companion(
            user_id=self.test_user.id,
            certification_id="CERT345678"
        )
        self.session.add(test_companion)
        self.session.commit()
        
        # 验证与User的关系
        self.assertEqual(test_companion.user.id, self.test_user.id)
        self.assertEqual(test_companion.id, self.test_user.id)
        
        # 验证其他关系存在性
        self.assertTrue(hasattr(test_companion, 'skills'))
        self.assertTrue(hasattr(test_companion, 'orders'))
        self.assertTrue(hasattr(test_companion, 'feedbacks'))

if __name__ == '__main__':
    unittest.main()
