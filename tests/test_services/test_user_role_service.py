# tests/test_services/test_user_role_service.py
import unittest
from app.model import engine
from app.models import Base
from app.models.user_role import UserRole
from app.services.user_role_service import UserRoleService
from app.schemas.user_role_schema import UserRoleCreate, UserRoleUpdate
from sqlalchemy.orm import sessionmaker
from sqlalchemy import delete

class TestUserRoleService(unittest.TestCase):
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
        """为每个测试创建新会话和服务实例"""
        self.session = self.Session()
        self.service = UserRoleService(self.session)
        # 确保测试前表是空的
        self.session.execute(delete(UserRole))
        self.session.commit()

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        self.session.close()

    def test_create_role_success(self):
        """测试成功创建角色"""
        role_data = UserRoleCreate(role_name="admin")
        response = self.service.create_role(role_data)
        
        self.assertTrue(response.success)
        self.assertEqual(response.message, "角色创建成功")
        self.assertEqual(response.data.role_name, "admin")
        self.assertIsNotNone(response.data.id)

    def test_create_role_duplicate(self):
        """测试创建重复角色"""
        # 先创建一个角色
        role_data = UserRoleCreate(role_name="admin")
        self.service.create_role(role_data)
        
        # 尝试创建重复角色
        response = self.service.create_role(role_data)
        
        self.assertFalse(response.success)
        self.assertEqual(response.message, "该角色已存在")

    def test_get_role_by_id_success(self):
        """测试成功获取角色"""
        # 先创建一个角色
        role_data = UserRoleCreate(role_name="admin")
        create_response = self.service.create_role(role_data)
        role_id = create_response.data.id
        
        # 获取角色
        response = self.service.get_role_by_id(role_id)
        
        self.assertTrue(response.success)
        self.assertEqual(response.data.role_name, "admin")

    def test_get_role_by_id_not_found(self):
        """测试获取不存在的角色"""
        response = self.service.get_role_by_id(999)
        
        self.assertFalse(response.success)
        self.assertEqual(response.message, "未找到该角色")

    def test_update_role_success(self):
        """测试成功更新角色"""
        # 先创建一个角色
        role_data = UserRoleCreate(role_name="admin")
        create_response = self.service.create_role(role_data)
        role_id = create_response.data.id
        
        # 更新角色
        update_data = UserRoleUpdate(role_name="super_admin")
        response = self.service.update_role(role_id, update_data)
        
        self.assertTrue(response.success)
        self.assertEqual(response.data.role_name, "super_admin")

    def test_update_role_duplicate_name(self):
        """测试更新为重复角色名"""
        # 创建两个角色
        self.service.create_role(UserRoleCreate(role_name="admin"))
        role2 = self.service.create_role(UserRoleCreate(role_name="user"))
        
        # 尝试将第二个角色更新为"admin"
        update_data = UserRoleUpdate(role_name="admin")
        response = self.service.update_role(role2.data.id, update_data)
        
        self.assertFalse(response.success)
        self.assertEqual(response.message, "该角色名称已被使用")

    def test_delete_role_success(self):
        """测试成功删除角色"""
        # 先创建一个角色
        role_data = UserRoleCreate(role_name="admin")
        create_response = self.service.create_role(role_data)
        role_id = create_response.data.id
        
        # 删除角色
        response = self.service.delete_role(role_id)
        
        self.assertTrue(response.success)
        self.assertEqual(response.message, "角色删除成功")
        
        # 验证角色已被删除
        get_response = self.service.get_role_by_id(role_id)
        self.assertFalse(get_response.success)

    def test_get_all_roles(self):
        """测试获取所有角色"""
        # 创建几个角色
        self.service.create_role(UserRoleCreate(role_name="admin"))
        self.service.create_role(UserRoleCreate(role_name="user"))
        self.service.create_role(UserRoleCreate(role_name="guest"))
        
        # 获取所有角色
        roles = self.service.get_all_roles()
        
        self.assertEqual(len(roles), 3)
        self.assertEqual({r.role_name for r in roles}, {"admin", "user", "guest"})

    def test_role_name_validation(self):
        """测试角色名称验证"""
        # 测试空名称
        role_data = UserRoleCreate(role_name="")
        response = self.service.create_role(role_data)
        self.assertFalse(response.success)
        self.assertIn("无效的角色名称", response.message)

        # 测试过长名称
        role_data = UserRoleCreate(role_name="a"*21)
        response = self.service.create_role(role_data)
        self.assertFalse(response.success)

if __name__ == '__main__':
    unittest.main()
