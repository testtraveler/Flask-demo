# tests/test_services/test_user_role_service.py
import unittest
from app import create_app
from app.services.user_role_service import UserRoleService
from app.schemas.user_role_schema import UserRoleCreate, UserRoleUpdate
from sqlalchemy.orm import sessionmaker

class TestUserRoleService(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """设置测试数据库和会话"""
        cls.app = create_app('testing')
        cls.app_context = cls.app.app_context()
        cls.app_context.push()
        # 初始化测试数据库
        with cls.app.app_context():
            from app.db import init_db
            init_db(cls.app)
        cls.Session = sessionmaker(bind=cls.app.extensions['sqlalchemy'].engine)

    @classmethod
    def tearDownClass(cls):
        """清理测试数据库"""
        with cls.app.app_context():
            from app.db import drop_db
            drop_db(cls.app)
        cls.app_context.pop()

    def setUp(self):
        """为每个测试创建新会话和服务实例"""
        self.session = self.Session()
        self.service = UserRoleService(self.session)
        # 确保测试前表是空的 - 通过服务方法清理
        roles = self.service.get_all_roles()
        for role in roles:
            self.service.delete_role(role.uuid)

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        self.session.close()

    def test_create_role_success(self):
        """测试成功创建角色"""
        role_data = UserRoleCreate(role_name="admin")
        response, _ = self.service.create_role(role_data)
        response_data = response.get_json()
        
        self.assertTrue(response_data['success'])
        self.assertEqual(response_data['message'], "角色创建成功")
        self.assertEqual(response_data['data']['role_name'], "admin")
        self.assertIsNotNone(response_data['data']['id'])

    def test_create_role_duplicate(self):
        """测试创建重复角色"""
        # 先创建一个角色
        role_data = UserRoleCreate(role_name="admin")
        self.service.create_role(role_data)
        
        # 尝试创建重复角色
        response, _ = self.service.create_role(role_data)
        response_data = response.get_json()
        
        self.assertFalse(response_data['success'])
        self.assertEqual(response_data['message'], "该角色已存在")

    def test_get_role_by_uuid_success(self):
        """测试成功获取角色"""
        # 先创建一个角色
        role_data = UserRoleCreate(role_name="admin")
        create_response, _ = self.service.create_role(role_data)
        create_data = create_response.get_json()
        role_uuid = create_data['data']['uuid']
        
        # 获取角色
        response, _ = self.service.get_role_by_uuid(role_uuid)
        response_data = response.get_json()
        
        self.assertTrue(response_data['success'])
        self.assertEqual(response_data['data']['role_name'], "admin")

    def test_get_role_by_uuid_not_found(self):
        """测试获取不存在的角色"""
        response, _ = self.service.get_role_by_uuid("00000000-0000-0000-0000-000000000000")
        response_data = response.get_json()
        
        self.assertFalse(response_data['success'])
        self.assertEqual(response_data['message'], "未找到该角色")

    def test_update_role_success(self):
        """测试成功更新角色"""
        # 先创建一个角色
        role_data = UserRoleCreate(role_name="admin")
        create_response, _ = self.service.create_role(role_data)
        create_data = create_response.get_json()
        role_uuid = create_data['data']['uuid']
        
        # 更新角色
        update_data = UserRoleUpdate(role_name="companion")
        response, _ = self.service.update_role(role_uuid, update_data)
        response_data = response.get_json()
        
        self.assertTrue(response_data['success'])
        self.assertEqual(response_data['data']['role_name'], "companion")

    def test_update_role_duplicate_name(self):
        """测试更新为重复角色名"""
        # 创建两个角色
        self.service.create_role(UserRoleCreate(role_name="admin"))
        role2, _ = self.service.create_role(UserRoleCreate(role_name="companion"))
        role2_data = role2.get_json()
        
        # 尝试将第二个角色更新为"admin"
        update_data = UserRoleUpdate(role_name="admin")
        response, _ = self.service.update_role(role2_data['data']['uuid'], update_data)
        response_data = response.get_json()
        
        self.assertFalse(response_data['success'])
        self.assertEqual(response_data['message'], "该角色名称已被使用")

    def test_delete_role_success(self):
        """测试成功删除角色"""
        # 先创建一个角色
        role_data = UserRoleCreate(role_name="admin")
        create_response, _ = self.service.create_role(role_data)
        create_data = create_response.get_json()
        role_uuid = create_data['data']['uuid']
        
        # 删除角色
        response, _ = self.service.delete_role(role_uuid)
        response_data = response.get_json()
        
        self.assertTrue(response_data['success'])
        self.assertEqual(response_data['message'], "角色删除成功")
        
        # 验证角色已被删除
        get_response, _ = self.service.get_role_by_uuid(role_uuid)
        get_data = get_response.get_json()
        self.assertFalse(get_data['success'])

    def test_get_all_roles(self):
        """测试获取所有角色"""
        # 创建几个角色
        self.service.create_role(UserRoleCreate(role_name="admin"))
        self.service.create_role(UserRoleCreate(role_name="companion"))
        self.service.create_role(UserRoleCreate(role_name="customer"))
        
        # 获取所有角色
        roles = self.service.get_all_roles()
        
        self.assertEqual(len(roles), 3)
        self.assertEqual({r.role_name for r in roles}, {"admin", "companion", "customer"})

    def test_role_name_validation(self):
        """测试角色名称验证"""
        # 测试空名称
        with self.assertRaises(ValueError):
            UserRoleCreate(role_name="")

        # 测试过长名称
        with self.assertRaises(ValueError):
            UserRoleCreate(role_name="a"*21)

if __name__ == '__main__':
    unittest.main()
