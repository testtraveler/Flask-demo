import unittest
from uuid_extensions import uuid7, uuid7str
from app.model import engine
from app.models import Base
from app.models.user_role import UserRole
from sqlalchemy.orm import sessionmaker
from sqlalchemy import delete, inspect

class TestUserRole(unittest.TestCase):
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
        # 额外清理：删除所有UserRole记录（确保测试间数据隔离）
        self.session.execute(delete(UserRole))
        self.session.commit()
        self.session.close()

    def test_model_attributes(self):
        """测试UserRole是否具有正确的属性"""
        self.assertTrue(hasattr(UserRole, 'id'))
        self.assertTrue(hasattr(UserRole, 'role_name'))
        self.assertTrue(hasattr(UserRole, 'users'))

    def test_field_types_and_constraints(self):
        """测试字段类型和约束"""
        columns = inspect(UserRole).columns
        
        # 验证id字段
        self.assertEqual(columns.id.type.__class__.__name__, 'BIGINT')
        self.assertTrue(columns.id.primary_key)
        self.assertTrue(columns.id.autoincrement)
        
        # 验证uuid字段
        self.assertEqual(columns.uuid.type.__class__.__name__, 'BINARY')
        self.assertEqual(columns.uuid.type.length, 16)
        self.assertTrue(columns.uuid.unique)
        
        # 验证role_name字段
        self.assertEqual(columns.role_name.type.__class__.__name__, 'VARCHAR')
        self.assertEqual(columns.role_name.type.length, 20)
        self.assertFalse(columns.role_name.nullable)

    def test_create_role(self):
        """测试创建新的UserRole"""
        role = UserRole(role_name='test_role')
        self.session.add(role)
        self.session.commit()
        retrieved = self.session.get(UserRole, role.id)
        self.assertEqual(retrieved.role_name, 'test_role')
        self.assertEqual(len(retrieved.uuid), 16)  # 验证UUID自动生成

    def test_base_methods(self):
        """测试Base类提供的方法"""
        role = UserRole(role_name='test_base_methods')
        self.session.add(role)
        self.session.commit()
        
        # 测试get_by_uuid
        retrieved = UserRole.get_by_uuid(self.session, role.uuid)
        self.assertEqual(retrieved.id, role.id)
        
        # 测试get_uuid_str_by_id
        uuid_str = UserRole.get_uuid_str_by_id(self.session, role.id)
        self.assertIsInstance(uuid_str, str)
        self.assertEqual(len(uuid_str), 36)  # UUID字符串长度
        
        # 测试get_id_by_uuid_str
        retrieved_id = UserRole.get_id_by_uuid_str(self.session, role.uuid_str)
        self.assertEqual(retrieved_id, role.id)
        
        # 测试get_uuid_by_id (返回bytes)
        uuid_bytes = UserRole.get_uuid_by_id(self.session, role.id)
        self.assertIsInstance(uuid_bytes, bytes)
        self.assertEqual(len(uuid_bytes), 16)
        
        # 测试get_id_by_uuid
        retrieved_id = UserRole.get_id_by_uuid(self.session, role.uuid)
        self.assertEqual(retrieved_id, role.id)
        
        # 测试to_dict方法
        role_dict = role.to_dict()
        self.assertEqual(role_dict['role_name'], 'test_base_methods')
        self.assertEqual(role_dict['uuid'], role.uuid_str)

    def test_role_relationship(self):
        """测试与User模型的关系"""
        role = UserRole(role_name='test_role')
        self.session.add(role)
        self.session.commit()
        
        # 测试反向引用是否存在
        self.assertTrue(hasattr(role, 'users'))
        self.assertEqual(len(role.users), 0)
        
        # 测试关系属性类型
        from app.models.user import User
        self.assertEqual(UserRole.users.property.argument, 'User')
        self.assertEqual(UserRole.users.property.direction.name, 'ONETOMANY')

    def test_unique_role_name_constraint(self):
        """测试角色名称唯一性约束"""
        role1 = UserRole(role_name='admin')
        self.session.add(role1)
        self.session.commit()
        
        role2 = UserRole(role_name='admin')  # 相同角色名称
        self.session.add(role2)
        with self.assertRaises(Exception):
            self.session.commit()
        self.session.rollback()

    def test_required_fields(self):
        """测试必填字段约束"""
        with self.assertRaises(Exception):
            role = UserRole(role_name=None)
            self.session.add(role)
            self.session.commit()
        self.session.rollback()

    def test_boundary_conditions(self):
        """测试边界条件"""
        # 测试最大长度
        max_length_name = 'a' * 20
        role = UserRole(role_name=max_length_name)
        self.session.add(role)
        self.session.commit()
        
        # 测试超过最大长度
        with self.assertRaises(Exception):
            role = UserRole(role_name='a' * 21)
            self.session.add(role)
            self.session.commit()
        self.session.rollback()
        
        # 测试特殊字符
        special_chars_name = '测试角色@#$%'
        role = UserRole(role_name=special_chars_name)
        self.session.add(role)
        self.session.commit()

    def test_repr_method(self):
        """测试__repr__方法"""
        role = UserRole(role_name='test_repr')
        self.session.add(role)
        self.session.commit()
        expected_repr = (f'<UserRole {role.id} uuid={role.uuid_str} '
                        f'role_name=test_repr>')
        self.assertEqual(repr(role), expected_repr)

if __name__ == '__main__':
    unittest.main()
