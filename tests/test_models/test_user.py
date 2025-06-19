# tests/test_models/test_user.py
import unittest
from app.model import engine
from app.models import Base
from app.models.user import User
from app.models.user_role import UserRole
from sqlalchemy.orm import sessionmaker
from sqlalchemy import delete
from sqlalchemy.exc import IntegrityError

class TestUser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """初始化数据库架构"""
        cls.Session = sessionmaker(bind=engine)
        Base.metadata.create_all(engine)

    @classmethod
    def tearDownClass(cls):
        """清理数据库"""
        Base.metadata.drop_all(engine)

    def setUp(self):
        """为每个测试创建带有角色的新会话"""
        self.session = self.Session()
        
        # 创建前置用户角色
        self.role = UserRole(role_name="普通用户")
        self.session.add(self.role)
        self.session.commit()

    def tearDown(self):
        """清理测试数据"""
        self.session.rollback()
        # 清理顺序：先User后关联的UserRole
        self.session.execute(delete(User))
        self.session.execute(delete(UserRole)) 
        self.session.commit()
        self.session.close()

    def test_model_attributes(self):
        """验证核心字段和关系存在性"""
        required_attrs = [
            'id', 'phone_number', 'password_hash', 'full_name',
            'user_role_id', 'role', 'companions', 'pets', 'orders'
        ]
        for attr in required_attrs:
            self.assertTrue(hasattr(User, attr), f"缺少属性 {attr}")

    def test_user_creation(self):
        """测试用户基础信息持久化"""
        test_user = User(
            phone_number="13800138000",
            password_hash="securehash",
            full_name="张三",
            user_role_id=self.role.id
        )
        self.session.add(test_user)
        self.session.commit()
        
        retrieved = self.session.get(User, test_user.id)
        self.assertEqual(retrieved.phone_number, "13800138000")
        self.assertEqual(retrieved.full_name, "张三")
        self.assertEqual(retrieved.role.role_name, "普通用户")

    def test_foreign_key_constraint(self):
        """测试角色依赖关系"""
        # 使用无效角色ID
        invalid_user = User(
            phone_number="13800000000",
            password_hash="hash",
            full_name="李四",
            user_role_id=999  # 假设不存在的角色ID
        )
        self.session.add(invalid_user)
        with self.assertRaises(IntegrityError):
            self.session.commit()
        self.session.rollback()  # 需要手动回滚未提交的事务

    def test_unique_phone_number(self):
        """测试手机号唯一性约束"""
        user1 = User(
            phone_number="13912345678",
            password_hash="hash1",
            full_name="王五",
            user_role_id=self.role.id
        )
        self.session.add(user1)
        self.session.commit()
        
        user2 = User(
            phone_number="13912345678",  # 相同手机号
            password_hash="hash2",
            full_name="赵六",
            user_role_id=self.role.id
        )
        self.session.add(user2)
        with self.assertRaises(IntegrityError):
            self.session.commit()

    def test_required_fields(self):
        """测试非空字段约束"""
        required_fields = ['phone_number', 'password_hash', 'full_name', 'user_role_id']
        test_base = {
            'phone_number': "13800138000",
            'password_hash': "hash",
            'full_name': "测试用户",
            'user_role_id': self.role.id
        }
        
        for field in required_fields:
            invalid_data = test_base.copy()
            invalid_data[field] = None
            with self.subTest(field=field):
                invalid_user = User(**invalid_data)
                self.session.add(invalid_user)
                with self.assertRaises(IntegrityError):
                    self.session.commit()
                self.session.rollback()

    def test_role_relationship(self):
        """测试与用户角色的双向关系"""
        test_user = User(
            phone_number="13800001111",
            password_hash="hash",
            full_name="关系测试用户",
            user_role_id=self.role.id
        )
        self.session.add(test_user)
        self.session.commit()
        
        # 验证正向关联
        self.assertEqual(test_user.role.id, self.role.id)
        # 验证反向关联
        self.assertIn(test_user, self.role.users)

if __name__ == '__main__':
    unittest.main()
