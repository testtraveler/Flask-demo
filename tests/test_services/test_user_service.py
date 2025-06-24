"""用户服务单元测试"""
import unittest
from app import create_app
from app.db import init_db, get_db_session, drop_db
from app.services.user_service import UserService
from app.services.user_role_service import UserRoleService
from app.schemas.user_schema import (
    UserCreateRequest,
    UserUpdateRequest,
    UserPasswordResetRequest,
)
from app.schemas.user_role_schema import UserRoleCreateRequest

class TestUserService(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """设置测试应用和数据库"""
        cls.app = create_app('testing')
        cls.app_context = cls.app.app_context()
        cls.app_context.push()
        
        init_db(cls.app)
        cls.db_session = get_db_session()

    @classmethod
    def tearDownClass(cls):
        """清理测试数据库"""
        cls.db_session.close()
        drop_db(cls.app)
        cls.app_context.pop()
        
    def cleanup_users(self):
        """使用 UserService 删除所有用户"""
        response, _ = self.service.get_all_users()
        users_dict = response.get_json()['data']
        
        for user in users_dict.values():
            user_uuid = user['uuid']
            delete_response, code = self.service.delete_user(user_uuid)
            self.assertEqual(code, 200)

    def cleanup_roles(self):
        """先删除所有用户，再删除所有角色（解决外键约束问题）"""
        # 1. 清理用户（避免角色被用户引用）
        user_service = UserService(self.session)
        response, _ = user_service.get_all_users()
        users_dict = response.get_json()['data']
        
        for user in users_dict.values():
            user_uuid = user['uuid']
            delete_response, code = user_service.delete_user(user_uuid)
            self.assertEqual(code, 200)
        
        # 2. 清理角色
        role_service = UserRoleService(self.session)
        response, _ = role_service.get_all_roles()
        roles_dict = response.get_json()['data']
        
        for role in roles_dict.values():
            role_uuid = role['uuid']
            delete_response, code = role_service.delete_role(role_uuid)
            self.assertEqual(code, 200)

    def setup_role(self):
        """创建测试角色并返回角色ID"""
        role_service = UserRoleService(self.session)
        role_data = UserRoleCreateRequest(role_name="admin")
        create_response, status_code = role_service.create_role(role_data)
        
        # 确保响应成功并包含预期数据
        self.assertEqual(status_code, 201, "角色创建失败")
        
        response_data = create_response.get_json()
        self.assertIsNotNone(response_data, "角色创建响应为空")
        self.assertIn('data', response_data, "响应中缺少 'data' 字段")
        self.assertIn('id', response_data['data'], "响应中缺少 'id' 字段")
        
        return response_data['data']['id']

    def setUp(self):
        """为每个测试创建新会话、服务实例，清理数据并创建测试角色"""
        self.session = get_db_session()
        self.service = UserService(self.session)
        
        # 先清理角色（确保无残留）
        self.cleanup_roles()
        
        # 创建测试角色
        self.role_id = self.setup_role()
        
        # 再次清理用户（确保测试隔离）
        self.cleanup_users()

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        self.session.close()

    # 以下测试用例与之前一致，未做修改
    def test_create_user_success(self):
        """测试成功创建用户"""
        user_data = UserCreateRequest(
            user_role_id=self.role_id,
            gender="male",
            phone_number="13800138000",
            email="test@example.com",
            full_name="测试用户",
            password="TestPassword123!"
        )
        response, status_code = self.service.create_user(user_data)
        response_data = response.get_json()
        
        self.assertEqual(status_code, 201)
        self.assertTrue(response_data['success'])
        self.assertEqual(response_data['message'], "用户创建成功")
        self.assertEqual(response_data['data']['full_name'], "测试用户")
        self.assertEqual(response_data['data']['phone_number'], "13800138000")
        self.assertEqual(response_data['data']['email'], "test@example.com")
        self.assertIsNotNone(response_data['data']['uuid'])

    # 其余测试用例保持不变，此处省略...

    def test_user_validation(self):
        """测试用户数据验证"""
        # 测试无效密码
        with self.assertRaises(ValueError):
            UserCreateRequest(
                user_role_id=self.role_id,
                gender="male",
                phone_number="13800138000",
                email="test@example.com",
                full_name="测试用户",
                password="simple"  # 无效密码
            )
        
        # 测试无效手机号
        with self.assertRaises(ValueError):
            UserCreateRequest(
                user_role_id=self.role_id,
                gender="male",
                phone_number="123456",  # 无效手机号
                email="test@example.com",
                full_name="测试用户",
                password="TestPassword123!"
            )
        
        # 测试无效性别
        with self.assertRaises(ValueError):
            UserCreateRequest(
                user_role_id=self.role_id,
                gender="invalid",  # 无效性别
                phone_number="13800138000",
                email="test@example.com",
                full_name="测试用户",
                password="TestPassword123!"
            )

if __name__ == '__main__':
    unittest.main()