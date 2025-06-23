import unittest
from uuid_extensions import uuid7, uuid7str
from app import create_app
from app.db import init_db, drop_db, get_db_session
from app.models.user import User
from app.models.user_role import UserRole
from sqlalchemy import delete, inspect
from sqlalchemy.exc import IntegrityError, StatementError

class TestUser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """设置测试应用和数据库"""
        cls.app = create_app('development')
        cls.app_context = cls.app.app_context()
        cls.app_context.push()
        cls.db_session = get_db_session()
        init_db(cls.app)

    @classmethod
    def tearDownClass(cls):
        """清理测试数据库"""
        cls.db_session.close()
        drop_db(cls.app)
        cls.app_context.pop()

    def setUp(self):
        """为每个测试创建新会话并清理数据"""
        self.session = get_db_session()
        
        # 清理数据并创建一个测试角色
        self.session.execute(delete(User))
        self.session.execute(delete(UserRole))
        
        # 创建一个测试用户角色
        self.test_role = UserRole(role_name='test_user')
        self.session.add(self.test_role)
        self.session.commit()

    def tearDown(self):
        """回滚会话"""
        self.session.rollback()

    def test_create_user(self):
        """测试创建新用户"""
        user = User(
            user_role_id=self.test_role.id,
            password_hash='test_hash',
            password_salt='test_salt',
            gender='male',
            phone_number='13800138000',
            email='test@example.com',
            full_name='Test User'
        )
        self.session.add(user)
        self.session.commit()
        
        retrieved = self.session.get(User, user.id)
        self.assertEqual(retrieved.full_name, 'Test User')
        self.assertEqual(retrieved.email, 'test@example.com')
        self.assertEqual(retrieved.gender, 'male')
        self.assertEqual(retrieved.phone_number, '13800138000')
        self.assertEqual(len(retrieved.uuid), 16)

    def test_base_methods(self):
        """测试Base类提供的方法"""
        user = User(
            user_role_id=self.test_role.id,
            password_hash='test_hash',
            password_salt='test_salt',
            gender='female',
            phone_number='13900139000',
            email='test2@example.com',
            full_name='Test User 2'
        )
        self.session.add(user)
        self.session.commit()
        
        # 测试get_by_uuid
        retrieved = User.get_by_uuid(self.session, user.uuid)
        self.assertEqual(retrieved.id, user.id)
        self.assertEqual(retrieved.gender, 'female')
        
        # 测试get_uuid_str_by_id
        uuid_str = User.get_uuid_str_by_id(self.session, user.id)
        self.assertIsInstance(uuid_str, str)
        self.assertEqual(len(uuid_str), 36)
        
        # 测试get_id_by_uuid
        retrieved_id = User.get_id_by_uuid(self.session, user.uuid)
        self.assertEqual(retrieved_id, user.id)
        
        # 测试get_uuid_by_id
        uuid_bytes = User.get_uuid_by_id(self.session, user.id)
        self.assertIsInstance(uuid_bytes, bytes)
        self.assertEqual(len(uuid_bytes), 16)
        
        # 测试to_dict方法
        user_dict = user.to_dict()
        self.assertEqual(user_dict['full_name'], 'Test User 2')
        self.assertEqual(user_dict['email'], 'test2@example.com')
        self.assertEqual(user_dict['gender'], 'female')
        self.assertEqual(user_dict['phone_number'], '13900139000')
        self.assertEqual(user_dict['uuid'], user.uuid_str)

    def test_unique_constraints(self):
        """测试唯一性约束"""
        user1 = User(
            user_role_id=self.test_role.id,
            password_hash='test_hash',
            password_salt='test_salt',
            gender='male',
            phone_number='13800138001',
            email='test4@example.com',
            full_name='Test User 4'
        )
        self.session.add(user1)
        self.session.commit()
        
        # 测试phone_number唯一性
        with self.assertRaises(IntegrityError):
            user2 = User(
                user_role_id=self.test_role.id,
                password_hash='test_hash',
                password_salt='test_salt',
                gender='female',
                phone_number='13800138001',
                email='test5@example.com',
                full_name='Test User 5'
            )
            self.session.add(user2)
            self.session.commit()
        self.session.rollback()
        
        # 测试email唯一性
        with self.assertRaises(IntegrityError):
            user3 = User(
                user_role_id=self.test_role.id,
                password_hash='test_hash',
                password_salt='test_salt',
                gender='female',
                phone_number='13800138002',
                email='test4@example.com',
                full_name='Test User 6'
            )
            self.session.add(user3)
            self.session.commit()
        self.session.rollback()

    def test_gender_enum(self):
        """测试gender枚举值"""
        # 测试有效gender值
        user = User(
            user_role_id=self.test_role.id,
            password_hash='test_hash',
            password_salt='test_salt',
            gender='male',
            phone_number='13800138003',
            email='test_gender@example.com',
            full_name='Test Gender'
        )
        self.session.add(user)
        self.session.commit()
        self.assertEqual(user.gender, 'male')

    def test_repr_method(self):
        """测试__repr__方法"""
        user = User(
            user_role_id=self.test_role.id,
            password_hash='test_hash',
            password_salt='test_salt',
            gender='male',
            phone_number='13800138004',
            email='test_repr@example.com',
            full_name='Test Repr'
        )
        self.session.add(user)
        self.session.commit()
        
        # 基本检查repr输出是否包含关键信息
        repr_str = repr(user)
        self.assertIn('User', repr_str)
        self.assertIn(str(user.id), repr_str)
        self.assertIn(user.full_name, repr_str)

if __name__ == '__main__':
    unittest.main()