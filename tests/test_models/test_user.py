import unittest
from uuid_extensions import uuid7, uuid7str
from app.model import engine
from app.models import Base
from app.models.user import User
from app.models.user_role import UserRole
from sqlalchemy.orm import sessionmaker
from sqlalchemy import delete, inspect

class TestUser(unittest.TestCase):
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
        # 额外清理：删除所有User记录（确保测试间数据隔离）
        self.session.execute(delete(User))
        self.session.commit()
        self.session.close()

    def test_model_attributes(self):
        """测试User是否具有正确的属性"""
        self.assertTrue(hasattr(User, 'id'))
        self.assertTrue(hasattr(User, 'uuid'))
        self.assertTrue(hasattr(User, 'user_role_id'))
        self.assertTrue(hasattr(User, 'password_hash'))
        self.assertTrue(hasattr(User, 'phone_number'))
        self.assertTrue(hasattr(User, 'email'))
        self.assertTrue(hasattr(User, 'full_name'))
        self.assertTrue(hasattr(User, 'created_at'))
        self.assertTrue(hasattr(User, 'updated_at'))
        self.assertTrue(hasattr(User, 'is_verified'))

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
        
        # 验证user_role_id字段
        self.assertEqual(columns.user_role_id.type.__class__.__name__, 'BIGINT')
        self.assertFalse(columns.user_role_id.nullable)
        
        # 验证password_hash字段
        self.assertEqual(columns.password_hash.type.__class__.__name__, 'CHAR')
        self.assertEqual(columns.password_hash.type.length, 64)
        self.assertFalse(columns.password_hash.nullable)
        
        # 验证phone_number字段
        self.assertEqual(columns.phone_number.type.__class__.__name__, 'VARCHAR')
        self.assertEqual(columns.phone_number.type.length, 15)
        self.assertTrue(columns.phone_number.unique)
        self.assertTrue(columns.phone_number.nullable)
        
        # 验证email字段
        self.assertEqual(columns.email.type.__class__.__name__, 'VARCHAR')
        self.assertEqual(columns.email.type.length, 100)
        self.assertTrue(columns.email.unique)
        self.assertTrue(columns.email.nullable)
        
        # 验证full_name字段
        self.assertEqual(columns.full_name.type.__class__.__name__, 'VARCHAR')
        self.assertEqual(columns.full_name.type.length, 100)
        self.assertFalse(columns.full_name.nullable)
        
        # 验证created_at字段
        self.assertEqual(columns.created_at.type.__class__.__name__, 'TIMESTAMP')
        self.assertFalse(columns.created_at.nullable)
        
        # 验证updated_at字段
        self.assertEqual(columns.updated_at.type.__class__.__name__, 'TIMESTAMP')
        self.assertFalse(columns.updated_at.nullable)
        
        # 验证is_verified字段
        self.assertEqual(columns.is_verified.type.__class__.__name__, 'BOOLEAN')
        self.assertFalse(columns.is_verified.nullable)

    def test_create_user(self):
        """测试创建新的User"""
        # 创建一个用户角色
        role = UserRole(role_name='test_role')
        self.session.add(role)
        self.session.commit()
        
        # 创建一个用户
        user = User(
            user_role_id=role.id,
            phone_number='1234567890',
            password_hash='test_hash',
            full_name='Test User',
            email='test@example.com'
        )
        self.session.add(user)
        self.session.commit()
        
        retrieved = self.session.get(User, user.id)
        self.assertEqual(retrieved.full_name, 'Test User')
        self.assertEqual(len(retrieved.uuid), 16)  # 验证UUID自动生成

    def test_base_methods(self):
        """测试Base类提供的方法"""
        # 创建一个用户角色
        role = UserRole(role_name='test_base_methods')
        self.session.add(role)
        self.session.commit()
        
        # 创建一个用户
        user = User(
            user_role_id=role.id,
            phone_number='1234567890',
            password_hash='test_hash',
            full_name='Test User',
            email='test@example.com'
        )
        self.session.add(user)
        self.session.commit()
        
        # 测试get_by_uuid
        retrieved = User.get_by_uuid(self.session, user.uuid)
        self.assertEqual(retrieved.id, user.id)
        
        # 测试get_uuid_str_by_id
        uuid_str = User.get_uuid_str_by_id(self.session, user.id)
        self.assertIsInstance(uuid_str, str)
        self.assertEqual(len(uuid_str), 36)  # UUID字符串长度
        
        # 测试get_id_by_uuid_str
        retrieved_id = User.get_id_by_uuid_str(self.session, user.uuid_str)
        self.assertEqual(retrieved_id, user.id)
        
        # 测试get_uuid_by_id (返回bytes)
        uuid_bytes = User.get_uuid_by_id(self.session, user.id)
        self.assertIsInstance(uuid_bytes, bytes)
        self.assertEqual(len(uuid_bytes), 16)
        
        # 测试get_id_by_uuid
        retrieved_id = User.get_id_by_uuid(self.session, user.uuid)
        self.assertEqual(retrieved_id, user.id)
        
        # 测试to_dict方法
        user_dict = user.to_dict()
        self.assertEqual(user_dict['full_name'], 'Test User')
        self.assertEqual(user_dict['uuid'], user.uuid_str)

    def test_user_relationship(self):
        """测试与UserRole模型的关系"""
        # 创建一个用户角色
        role = UserRole(role_name='test_role')
        self.session.add(role)
        self.session.commit()
        
        # 创建一个用户
        user = User(
            user_role_id=role.id,
            phone_number='1234567890',
            password_hash='test_hash',
            full_name='Test User',
            email='test@example.com'
        )
        self.session.add(user)
        self.session.commit()
        
        # 测试反向引用是否存在
        self.assertTrue(hasattr(role, 'users'))
        self.assertEqual(len(role.users), 1)
        self.assertEqual(role.users[0].id, user.id)
        
        # 测试关系属性类型
        self.assertEqual(UserRole.users.property.argument, 'User')
        self.assertEqual(UserRole.users.property.direction.name, 'ONETOMANY')

    def test_unique_phone_number_constraint(self):
        """测试手机号唯一性约束"""
        # 创建一个用户角色
        role = UserRole(role_name='test_role')
        self.session.add(role)
        self.session.commit()
        
        # 创建第一个用户
        user1 = User(
            user_role_id=role.id,
            phone_number='1234567890',
            password_hash='test_hash',
            full_name='Test User 1',
            email='test1@example.com'
        )
        self.session.add(user1)
        self.session.commit()
        
        # 创建第二个用户，使用相同的手机号
        user2 = User(
            user_role_id=role.id,
            phone_number='1234567890',
            password_hash='test_hash',
            full_name='Test User 2',
            email='test2@example.com'
        )
        self.session.add(user2)
        with self.assertRaises(Exception):
            self.session.commit()
        self.session.rollback()

    def test_unique_email_constraint(self):
        """测试邮箱唯一性约束"""
        # 创建一个用户角色
        role = UserRole(role_name='test_role')
        self.session.add(role)
        self.session.commit()
        
        # 创建第一个用户
        user1 = User(
            user_role_id=role.id,
            phone_number='1234567890',
            password_hash='test_hash',
            full_name='Test User 1',
            email='test@example.com'
        )
        self.session.add(user1)
        self.session.commit()
        
        # 创建第二个用户，使用相同的邮箱
        user2 = User(
            user_role_id=role.id,
            phone_number='1234567891',
            password_hash='test_hash',
            full_name='Test User 2',
            email='test@example.com'
        )
        self.session.add(user2)
        with self.assertRaises(Exception):
            self.session.commit()
        self.session.rollback()

    def test_required_fields(self):
        """测试必填字段约束"""
        with self.assertRaises(Exception):
            user = User(
                user_role_id=None,
                phone_number=None,
                password_hash=None,
                full_name=None
            )
            self.session.add(user)
            self.session.commit()
        self.session.rollback()

    def test_boundary_conditions(self):
        """测试边界条件"""
        # 创建一个用户角色
        role = UserRole(role_name='test_role')
        self.session.add(role)
        self.session.commit()
        
        # 测试手机号最大长度
        max_length_phone = '1' * 15
        user = User(
            user_role_id=role.id,
            phone_number=max_length_phone,
            password_hash='test_hash',
            full_name='Test User'
        )
        self.session.add(user)
        self.session.commit()
        
        # 测试超过手机号最大长度
        with self.assertRaises(Exception):
            user = User(
                user_role_id=role.id,
                phone_number='1' * 16,
                password_hash='test_hash',
                full_name='Test User'
            )
            self.session.add(user)
            self.session.commit()
        self.session.rollback()
        
        # 测试邮箱最大长度
        max_length_email = 'a' * 100
        user = User(
            user_role_id=role.id,
            phone_number='1234567890',
            password_hash='test_hash',
            full_name='Test User',
            email=max_length_email
        )
        self.session.add(user)
        self.session.commit()
        
        # 测试超过邮箱最大长度
        with self.assertRaises(Exception):
            user = User(
                user_role_id=role.id,
                phone_number='1234567890',
                password_hash='test_hash',
                full_name='Test User',
                email='a' * 101
            )
            self.session.add(user)
            self.session.commit()
        self.session.rollback()
        
        # 测试全名最大长度
        max_length_full_name = 'a' * 100
        user = User(
            user_role_id=role.id,
            phone_number='1234567890',
            password_hash='test_hash',
            full_name=max_length_full_name
        )
        self.session.add(user)
        self.session.commit()
        
        # 测试超过全名最大长度
        with self.assertRaises(Exception):
            user = User(
                user_role_id=role.id,
                phone_number='1234567890',
                password_hash='test_hash',
                full_name='a' * 101
            )
            self.session.add(user)
            self.session.commit()
        self.session.rollback()

    def test_repr_method(self):
        """测试__repr__方法"""
        # 创建一个用户角色
        role = UserRole(role_name='test_role')
        self.session.add(role)
        self.session.commit()
        
        # 创建一个用户
        user = User(
            user_role_id=role.id,
            phone_number='1234567890',
            password_hash='test_hash',
            full_name='Test User',
            email='test@example.com'
        )
        self.session.add(user)
        self.session.commit()
        expected_repr = (f'<User {user.id} uuid={user.uuid_str}'
                        f' role_id={user.user_role_id} full_name=Test User'
                        f' email=test@example.com phone_number=1234567890'
                        f' is_verified={user.is_verified} created_at={user.created_at}'
                        f' updated_at={user.updated_at}>')
        self.assertEqual(repr(user), expected_repr)

if __name__ == '__main__':
    unittest.main()