import unittest
from uuid_extensions import uuid7, uuid7str
from app.models import Base
from app.models.user import User
from app.models.user_role import UserRole
from sqlalchemy.orm import sessionmaker
from sqlalchemy import delete, inspect
from app import engine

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
        self.session.query(User).delete()
        self.session.query(UserRole).delete()
        self.session.commit()

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        self.session.query(User).delete()
        self.session.query(UserRole).delete()
        self.session.commit()
        self.session.close()

    def create_user(self, role_name, phone_number, email, password_hash, password_salt, full_name):
        role = UserRole(role_name=role_name)
        self.session.add(role)
        self.session.commit()
        
        user = User(
            user_role_id=role.id,
            phone_number=phone_number,
            email=email,
            password_hash=password_hash,
            password_salt=password_salt,
            full_name=full_name
        )
        self.session.add(user)
        self.session.commit()
        return user

    def test_model_attributes(self):
        """测试User是否具有正确的属性"""
        self.assertTrue(hasattr(User, 'id'))
        self.assertTrue(hasattr(User, 'uuid'))
        self.assertTrue(hasattr(User, 'user_role_id'))
        self.assertTrue(hasattr(User, 'password_hash'))
        self.assertTrue(hasattr(User, 'password_salt'))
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
        
        # 验证password_salt字段
        self.assertEqual(columns.password_salt.type.__class__.__name__, 'CHAR')
        self.assertEqual(columns.password_salt.type.length, 64)
        self.assertFalse(columns.password_salt.nullable)
        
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
        user = self.create_user(
            role_name='test_role',
            phone_number='1234567890',
            email='test@example.com',
            password_hash='test_hash',
            password_salt='test_salt',
            full_name='Test User'
        )
        retrieved = self.session.get(User, user.id)
        self.assertEqual(retrieved.full_name, 'Test User')
        self.assertEqual(len(retrieved.uuid), 16)  # 验证UUID自动生成

    def test_phone_number_validation(self):
        """测试手机号验证"""
        user = self.create_user(
            role_name='test_role',
            phone_number='1234567890',
            email='test@example.com',
            password_hash='test_hash',
            password_salt='test_salt',
            full_name='Test User'
        )
        
        # 测试无效手机号
        with self.assertRaises(DataError):
            invalid_user = User(
                user_role_id=user.user_role_id,
                phone_number='invalid_phone',
                email='test2@example.com',
                password_hash='test_hash',
                password_salt='test_salt',
                full_name='Test User 2'
            )
            self.session.add(invalid_user)
            self.session.commit()
        self.session.rollback()

    def test_user_relationship(self):
        """测试与UserRole模型的关系"""
        user = self.create_user(
            role_name='test_role',
            phone_number='1234567890',
            email='test@example.com',
            password_hash='test_hash',
            password_salt='test_salt',
            full_name='Test User'
        )
        
        # 测试反向引用是否存在
        role = self.session.get(UserRole, user.user_role_id)
        self.assertTrue(hasattr(role, 'users'))
        self.assertEqual(len(role.users), 1)
        self.assertEqual(role.users[0].id, user.id)
        
        # 测试关系属性类型
        self.assertEqual(UserRole.users.property.argument, 'User')
        self.assertEqual(UserRole.users.property.direction.name, 'ONETOMANY')

    def test_unique_phone_number_constraint(self):
        """测试手机号唯一性约束"""
        user1 = self.create_user(
            role_name='test_role',
            phone_number='1234567890',
            email='test1@example.com',
            password_hash='test_hash',
            password_salt='test_salt',
            full_name='Test User 1'
        )
        
        # 创建第二个用户，使用相同的手机号
        with self.assertRaises(Exception):
            user2 = User(
                user_role_id=user1.user_role_id,
                phone_number='1234567890',
                email='test2@example.com',
                password_hash='test_hash',
                password_salt='test_salt',
                full_name='Test User 2'
            )
            self.session.add(user2)
            self.session.commit()
        self.session.rollback()

    def test_unique_email_constraint(self):
        """测试邮箱唯一性约束"""
        user1 = self.create_user(
            role_name='test_role',
            phone_number='1234567890',
            email='test@example.com',
            password_hash='test_hash',
            password_salt='test_salt',
            full_name='Test User 1'
        )
        
        # 创建第二个用户，使用相同的邮箱
        with self.assertRaises(Exception):
            user2 = User(
                user_role_id=user1.user_role_id,
                phone_number='1234567891',
                email='test@example.com',
                password_hash='test_hash',
                password_salt='test_salt',
                full_name='Test User 2'
            )
            self.session.add(user2)
            self.session.commit()
        self.session.rollback()

    def test_required_fields(self):
        """测试必填字段约束"""
        with self.assertRaises(Exception):
            user = User(
                user_role_id=None,
                phone_number=None,
                email=None,
                password_hash=None,
                password_salt=None,
                full_name=None
            )
            self.session.add(user)
            self.session.commit()
        self.session.rollback()

    def test_boundary_conditions(self):
        """测试边界条件"""
        user = self.create_user(
            role_name='test_role',
            phone_number='1' * 15,
            email='a' * 100,
            password_hash='test_hash',
            password_salt='test_salt',
            full_name='a' * 100
        )
        
        # 测试超过手机号最大长度
        with self.assertRaises(Exception):
            invalid_user = User(
                user_role_id=user.user_role_id,
                phone_number='1' * 16,
                email='test2@example.com',
                password_hash='test_hash',
                password_salt='test_salt',
                full_name='Test User 2'
            )
            self.session.add(invalid_user)
            self.session.commit()
        self.session.rollback()
        
        # 测试超过邮箱最大长度
        with self.assertRaises(Exception):
            invalid_user = User(
                user_role_id=user.user_role_id,
                phone_number='1234567890',
                email='a' * 101,
                password_hash='test_hash',
                password_salt='test_salt',
                full_name='Test User 2'
            )
            self.session.add(invalid_user)
            self.session.commit()
        self.session.rollback()
        
        # 测试超过全名最大长度
        with self.assertRaises(Exception):
            invalid_user = User(
                user_role_id=user.user_role_id,
                phone_number='1234567890',
                email='test2@example.com',
                password_hash='test_hash',
                password_salt='test_salt',
                full_name='a' * 101
            )
            self.session.add(invalid_user)
            self.session.commit()
        self.session.rollback()

    def test_repr_method(self):
        """测试__repr__方法"""
        user = self.create_user(
            role_name='test_role',
            phone_number='1234567890',
            email='test@example.com',
            password_hash='test_hash',
            password_salt='test_salt',
            full_name='Test User'
        )
        expected_repr = (f'<User {user.id} uuid={user.uuid_str}'
                        f' password_hash={user.password_hash} password_salt={user.password_salt}'
                        f' role_id={user.user_role_id} full_name=Test User'
                        f' email=test@example.com phone_number=1234567890'
                        f' is_verified={user.is_verified} created_at={user.created_at}'
                        f' updated_at={user.updated_at}>')
        self.assertEqual(repr(user), expected_repr)

if __name__ == '__main__':
    unittest.main()