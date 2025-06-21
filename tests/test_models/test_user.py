import unittest
from uuid_extensions import uuid7, uuid7str
from app import create_app
from app.db import init_db, drop_db, get_db_session
from app.models.user import User
from app.models.user_role import UserRole
from sqlalchemy import delete, inspect

class TestUser(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """设置测试应用和数据库"""
        cls.app = create_app('development')
        cls.app_context = cls.app.app_context()
        cls.app_context.push()
        # 不再直接使用 engine，而是通过 get_db_session() 获取 session
        cls.db_session = get_db_session()
        init_db(cls.app)  # init_db 内部也不应直接使用 engine

    @classmethod
    def tearDownClass(cls):
        """清理测试数据库"""
        cls.db_session.close()
        drop_db(cls.app)  # drop_db 内部也不应直接使用 engine
        cls.app_context.pop()

    def setUp(self):
        """为每个测试创建新会话并清理数据"""
        self.session = get_db_session()  # 每次测试都使用新的 session
        # 使用 session 执行清理操作
        self.session.execute(delete(User))
        self.session.execute(delete(UserRole))
        self.session.commit()

    def tearDown(self):
        """回滚会话"""
        self.session.rollback()  # 回滚未提交的更改

    def test_model_attributes(self):
        """测试User是否具有正确的属性"""
        self.assertTrue(hasattr(User, 'id'))
        self.assertTrue(hasattr(User, 'username'))
        self.assertTrue(hasattr(User, 'email'))
        self.assertTrue(hasattr(User, 'role_id'))
        self.assertTrue(hasattr(User, 'role'))

    def test_field_types_and_constraints(self):
        """测试字段类型和约束"""
        columns = inspect(User).columns
        
        # 验证id字段
        self.assertEqual(columns.id.type.__class__.__name__, 'BIGINT')
        self.assertTrue(columns.id.primary_key)
        self.assertTrue(columns.id.autoincrement)
        
        # 验证uuid字段
        self.assertEqual(columns.uuid.type.__class__.__name__, 'BINARY')
        self.assertEqual(columns.uuid.type.length, 16)
        self.assertTrue(columns.uuid.unique)
        
        # 验证username字段
        self.assertEqual(columns.username.type.__class__.__name__, 'VARCHAR')
        self.assertEqual(columns.username.type.length, 50)
        self.assertFalse(columns.username.nullable)
        
        # 验证email字段
        self.assertEqual(columns.email.type.__class__.__name__, 'VARCHAR')
        self.assertEqual(columns.email.type.length, 100)
        self.assertFalse(columns.email.nullable)

    def test_create_user(self):
        """测试创建新的User"""
        user = User(username='test_user', email='test@example.com')
        self.session.add(user)
        self.session.commit()
        # 使用 session 获取记录
        retrieved = self.session.get(User, user.id)
        self.assertEqual(retrieved.username, 'test_user')
        self.assertEqual(retrieved.email, 'test@example.com')
        self.assertEqual(len(retrieved.uuid), 16)

    def test_base_methods(self):
        """测试Base类提供的方法"""
        user = User(username='test_base_methods', email='test@example.com')
        self.session.add(user)
        self.session.commit()
        
        # 测试get_by_uuid - 使用 session
        retrieved = User.get_by_uuid(self.session, user.uuid)
        self.assertEqual(retrieved.id, user.id)
        
        # 测试get_uuid_str_by_id - 使用 session
        uuid_str = User.get_uuid_str_by_id(self.session, user.id)
        self.assertIsInstance(uuid_str, str)
        self.assertEqual(len(uuid_str), 36)
        
        # 测试get_id_by_uuid - 使用 session
        retrieved_id = User.get_id_by_uuid(self.session, user.uuid)
        self.assertEqual(retrieved_id, user.id)
        
        # 测试get_uuid_by_id - 使用 session
        uuid_bytes = User.get_uuid_by_id(self.session, user.id)
        self.assertIsInstance(uuid_bytes, bytes)
        self.assertEqual(len(uuid_bytes), 16)
        
        # 测试to_dict方法
        user_dict = user.to_dict()
        self.assertEqual(user_dict['username'], 'test_base_methods')
        self.assertEqual(user_dict['email'], 'test@example.com')
        self.assertEqual(user_dict['uuid'], user.uuid_str)

    def test_user_relationship(self):
        """测试与UserRole模型的关系"""
        # 先创建一个角色 - 使用 session
        role = UserRole(role_name='test_role')
        self.session.add(role)
        self.session.commit()
        
        user = User(username='test_user', email='test@example.com', role_id=role.id)
        self.session.add(user)
        self.session.commit()
        
        self.assertTrue(hasattr(user, 'role'))
        self.assertEqual(user.role.id, role.id)
        self.assertEqual(user.role.role_name, 'test_role')

    def test_unique_username_constraint(self):
        """测试用户名唯一性约束"""
        user1 = User(username='admin', email='admin@example.com')
        self.session.add(user1)
        self.session.commit()
        
        user2 = User(username='admin', email='admin2@example.com')
        self.session.add(user2)
        with self.assertRaises(Exception):
            self.session.commit()
        self.session.rollback()

    def test_unique_email_constraint(self):
        """测试邮箱唯一性约束"""
        user1 = User(username='test_user1', email='test@example.com')
        self.session.add(user1)
        self.session.commit()
        
        user2 = User(username='test_user2', email='test@example.com')
        self.session.add(user2)
        with self.assertRaises(Exception):
            self.session.commit()
        self.session.rollback()

    def test_required_fields(self):
        """测试必填字段约束"""
        with self.assertRaises(Exception):
            user = User(username=None, email='test@example.com')
            self.session.add(user)
            self.session.commit()
        self.session.rollback()

        with self.assertRaises(Exception):
            user = User(username='test_user', email=None)
            self.session.add(user)
            self.session.commit()
        self.session.rollback()

    def test_boundary_conditions(self):
        """测试边界条件"""
        max_length_username = 'a' * 50
        user = User(username=max_length_username, email='test@example.com')
        self.session.add(user)
        self.session.commit()
        
        with self.assertRaises(Exception):
            user = User(username='a' * 51, email='test@example.com')
            self.session.add(user)
            self.session.commit()
        self.session.rollback()
        
        max_length_email = 'a' * 90 + '@example.com'
        user = User(username='test_user', email=max_length_email)
        self.session.add(user)
        self.session.commit()
        
        with self.assertRaises(Exception):
            user = User(username='test_user', email='a' * 101 + '@example.com')
            self.session.add(user)
            self.session.commit()
        self.session.rollback()
        
        special_chars_username = '测试用户名@#$%'
        user = User(username=special_chars_username, email='test@example.com')
        self.session.add(user)
        self.session.commit()

    def test_repr_method(self):
        """测试__repr__方法"""
        user = User(username='test_repr', email='test@example.com')
        self.session.add(user)
        self.session.commit()
        expected_repr = (f'<User {user.id} uuid={user.uuid_str} '
                        f'username=test_repr email=test@example.com>')
        self.assertEqual(repr(user), expected_repr)

if __name__ == '__main__':
    unittest.main()