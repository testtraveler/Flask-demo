import unittest
from app.model import engine
from app.models import Base
from app.models.user_role import UserRole
from sqlalchemy.orm import sessionmaker
from sqlalchemy import delete

class TestUserRole(unittest.TestCase):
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

    def test_create_role(self):
        """测试创建新的UserRole"""
        role = UserRole(role_name='test_role')
        self.session.add(role)
        self.session.commit()
        retrieved = self.session.get(UserRole, role.id)
        self.assertEqual(retrieved.role_name, 'test_role')

    def test_role_relationship(self):
        """测试与User模型的关系"""
        role = UserRole(role_name='test_role')
        self.session.add(role)
        self.session.commit()
        # 测试反向引用是否存在
        self.assertTrue(hasattr(role, 'users'))
        self.assertEqual(len(role.users), 0)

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

if __name__ == '__main__':
    unittest.main()
