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

        # 创建测试角色
        role_service = UserRoleService(cls.db_session)
        role_data = UserRoleCreateRequest(role_name="admin")
        create_response, _ = role_service.create_role(role_data)
        cls.role_id = create_response.get_json()['data']['id']

    @classmethod
    def tearDownClass(cls):
        """清理测试数据库"""
        cls.db_session.close()
        drop_db(cls.app)
        cls.app_context.pop()
        
    def cleanup_users(self):
        """删除所有用户"""
        responses = self.service.get_all_users()
        for response, _ in responses:
            user_data = response.get_json()['data']
            self.service.delete_user(user_data['uuid'])

    def setUp(self):
        """为每个测试创建新会话和服务实例"""
        self.session = get_db_session()
        self.service = UserService(self.session)
        # 确保测试前表是空的
        self.cleanup_users()

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        self.session.close()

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

    def test_create_user_duplicate_phone(self):
        """测试创建重复手机号用户"""
        # 先创建一个用户
        user_data = UserCreateRequest(
            user_role_id=self.role_id,
            gender="male",
            phone_number="13800138000",
            email="test1@example.com",
            full_name="测试用户1",
            password="TestPassword123!"
        )
        self.service.create_user(user_data)
        
        # 尝试创建重复手机号用户
        duplicate_user = UserCreateRequest(
            user_role_id=self.role_id,
            gender="female",
            phone_number="13800138000",
            email="test2@example.com",
            full_name="测试用户2",
            password="TestPassword456!"
        )
        response, status_code = self.service.create_user(duplicate_user)
        response_data = response.get_json()
        
        self.assertEqual(status_code, 409)
        self.assertFalse(response_data['success'])
        self.assertEqual(response_data['message'], "手机号或邮箱已被注册")

    def test_get_user_by_uuid_success(self):
        """测试成功获取用户"""
        # 先创建一个用户
        user_data = UserCreateRequest(
            user_role_id=self.role_id,
            gender="male",
            phone_number="13800138000",
            email="test@example.com",
            full_name="测试用户",
            password="TestPassword123!"
        )
        create_response, _ = self.service.create_user(user_data)
        create_data = create_response.get_json()
        user_uuid = create_data['data']['uuid']
        
        # 获取用户
        response, status_code = self.service.get_user_by_uuid(user_uuid)
        response_data = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_data['success'])
        self.assertEqual(response_data['data']['full_name'], "测试用户")
        self.assertEqual(response_data['data']['phone_number'], "13800138000")

    def test_get_user_by_uuid_not_found(self):
        """测试获取不存在的用户"""
        response, status_code = self.service.get_user_by_uuid("00000000-0000-0000-0000-000000000000")
        response_data = response.get_json()
        
        self.assertEqual(status_code, 404)
        self.assertFalse(response_data['success'])
        self.assertEqual(response_data['message'], "未找到该用户, 请检查UUID是否正确")

    def test_update_user_success(self):
        """测试成功更新用户"""
        # 先创建一个用户
        user_data = UserCreateRequest(
            user_role_id=self.role_id,
            gender="male",
            phone_number="13800138000",
            email="test@example.com",
            full_name="测试用户",
            password="TestPassword123!"
        )
        create_response, _ = self.service.create_user(user_data)
        create_data = create_response.get_json()
        user_uuid = create_data['data']['uuid']
        
        # 更新用户
        update_data = UserUpdateRequest(
            full_name="更新用户",
            email="updated@example.com",
            is_verified=True
        )
        response, status_code = self.service.update_user(user_uuid, update_data)
        response_data = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_data['success'])
        self.assertEqual(response_data['data']['full_name'], "更新用户")
        self.assertEqual(response_data['data']['email'], "updated@example.com")
        self.assertEqual(response_data['message'], "用户更新成功")

    def test_delete_user_success(self):
        """测试成功删除用户"""
        # 先创建一个用户
        user_data = UserCreateRequest(
            user_role_id=self.role_id,
            gender="male",
            phone_number="13800138000",
            email="test@example.com",
            full_name="测试用户",
            password="TestPassword123!"
        )
        create_response, _ = self.service.create_user(user_data)
        create_data = create_response.get_json()
        user_uuid = create_data['data']['uuid']
        
        # 删除用户
        response, status_code = self.service.delete_user(user_uuid)
        response_data = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_data['success'])
        self.assertEqual(response_data['message'], "用户删除成功")
        
        # 验证用户已被删除
        get_response, status_code = self.service.get_user_by_uuid(user_uuid)
        get_data = get_response.get_json()
        self.assertEqual(status_code, 404)
        self.assertFalse(get_data['success'])

    def test_get_all_users(self):
        """测试获取所有用户"""
        # 创建几个用户
        self.service.create_user(UserCreateRequest(
            user_role_id=self.role_id,
            gender="male",
            phone_number="13800138001",
            email="user1@example.com",
            full_name="用户1",
            password="TestPassword123!"
        ))
        self.service.create_user(UserCreateRequest(
            user_role_id=self.role_id,
            gender="female",
            phone_number="13800138002",
            email="user2@example.com",
            full_name="用户2",
            password="TestPassword456!"
        ))
        
        # 获取所有用户
        responses = self.service.get_all_users()
        
        self.assertEqual(len(responses), 2)
        names = {r.get_json()['data']['full_name'] for r, _ in responses}
        self.assertEqual(names, {"用户1", "用户2"})

    def test_reset_password_success(self):
        """测试成功重置密码"""
        # 先创建一个用户
        user_data = UserCreateRequest(
            user_role_id=self.role_id,
            gender="male",
            phone_number="13800138000",
            email="test@example.com",
            full_name="测试用户",
            password="OldPassword123!"
        )
        create_response, _ = self.service.create_user(user_data)
        create_data = create_response.get_json()
        user_uuid = create_data['data']['uuid']
        
        # 重置密码
        password_data = UserPasswordResetRequest(
            uuid=user_uuid,
            current_password="OldPassword123!",
            new_password="NewPassword456!"
        )
        response, status_code = self.service.reset_password(user_uuid, password_data)
        response_data = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_data['success'])
        self.assertEqual(response_data['message'], "密码重置成功")

    def test_reset_password_wrong_current(self):
        """测试重置密码时当前密码错误"""
        # 先创建一个用户
        user_data = UserCreateRequest(
            user_role_id=self.role_id,
            gender="male",
            phone_number="13800138000",
            email="test@example.com",
            full_name="测试用户",
            password="OldPassword123!"
        )
        create_response, _ = self.service.create_user(user_data)
        create_data = create_response.get_json()
        user_uuid = create_data['data']['uuid']
        
        # 尝试重置密码但提供错误当前密码
        password_data = UserPasswordResetRequest(
            current_password="WrongPassword123!",
            new_password="NewPassword456!"
        )
        response, status_code = self.service.reset_password(user_uuid, password_data)
        response_data = response.get_json()
        
        self.assertEqual(status_code, 401)
        self.assertFalse(response_data['success'])
        self.assertEqual(response_data['message'], "当前密码不正确")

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
