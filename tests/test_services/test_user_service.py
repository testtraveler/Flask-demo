"""用户服务单元测试"""
import unittest
from app import create_app
from app.db import init_db, get_db_session, drop_db
from app.services.user_service import UserService
from app.services.user_role_service import UserRoleService
from app.schemas.user_schema import (
    UserCreate, 
    UserUpdate, 
    UserRead, 
    UserResponse,
    UserPasswordReset
)
from app.schemas.user_role_schema import UserRoleCreate

class TestUserService(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """设置测试应用和数据库"""
        cls.app = create_app('testing')
        cls.app_context = cls.app.app_context()
        cls.app_context.push()
        
        init_db(cls.app)
        cls.db_session = get_db_session()

        # 使用UserRoleService创建测试角色
        role_service = UserRoleService(cls.db_session)
        role_data = UserRoleCreate.model_validate({"role_name": "admin"})
        create_response, _ = role_service.create_role(role_data)
        create_response = create_response.get_json()
        cls.role_id = create_response['data']['id']

    @classmethod
    def tearDownClass(cls):
        """清理测试数据库"""
        cls.db_session.close()
        drop_db(cls.app)
        cls.app_context.pop()
        
    def cleanup_users(self):
        """使用UserService删除所有用户"""
        users = self.service.get_all_users()
        for user in users:
            delete_response, _ = self.service.delete_user(user.uuid)
            delete_response = delete_response.get_json()
            self.assertTrue(delete_response['success'])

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
        user_data = UserCreate.model_validate({
            "user_role_id": self.role_id,
            "password": "Test@1234",
            "full_name": "测试用户",
            "phone_number": "13800138000",
            "email": "test@example.com"
        })
        response, status_code = self.service.create_user(user_data)
        response_dict = response.get_json()
        response_obj = UserResponse.model_validate(response_dict)
        
        self.assertEqual(status_code, 201)
        self.assertTrue(response_obj.success)
        self.assertEqual(response_obj.message, "用户创建成功")
        self.assertEqual(response_obj.data['full_name'], "测试用户")
        self.assertEqual(response_obj.data['phone_number'], "13800138000")
        self.assertEqual(response_obj.data['email'], "test@example.com")
        self.assertIsNotNone(response_obj.data['uuid'])

    def test_get_user_by_uuid_success(self):
        """测试成功获取用户"""
        # 先创建一个用户
        user_data = UserCreate.model_validate({
            "user_role_id": self.role_id,
            "password": "Test@1234",
            "full_name": "测试用户",
            "phone_number": "13800138000"
        })
        create_response, _ = self.service.create_user(user_data)
        create_response = create_response.get_json()
        user_uuid = create_response['data']['uuid']
        
        # 获取用户
        response, status_code = self.service.get_user_by_uuid(user_uuid)
        response_dict = response.get_json()
        response_obj = UserResponse.model_validate(response_dict)
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_obj.success)
        self.assertEqual(response_obj.data['full_name'], "测试用户")
        self.assertEqual(response_obj.data['phone_number'], "13800138000")

    def test_get_user_by_uuid_not_found(self):
        """测试获取不存在的用户"""
        response, status_code = self.service.get_user_by_uuid("00000000-0000-0000-0000-000000000000")
        response = response.get_json()
        
        self.assertEqual(status_code, 404)
        self.assertFalse(response['success'])
        self.assertEqual(response['message'], "未找到该用户, 请检查UUID是否正确")

    def test_update_user_success(self):
        """测试成功更新用户"""
        # 先创建一个用户
        user_data = UserCreate.model_validate({
            "user_role_id": self.role_id,
            "password": "Test@1234",
            "full_name": "测试用户",
            "phone_number": "13800138000"
        })
        create_response, _ = self.service.create_user(user_data)
        create_response = create_response.get_json()
        
        user_uuid = create_response['data']['uuid']
        
        # 更新用户
        update_data = UserUpdate.model_validate({
            "full_name": "更新用户",
            "email": "updated@example.com"
        })
        response, status_code = self.service.update_user(user_uuid, update_data)
        response_dict = response.get_json()
        response_obj = UserResponse.model_validate(response_dict)
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_obj.success)
        self.assertEqual(response_obj.data['full_name'], "更新用户")
        self.assertEqual(response_obj.data['email'], "updated@example.com")

    def test_delete_user_success(self):
        """测试成功删除用户"""
        # 先创建一个用户
        user_data = UserCreate.model_validate({
            "user_role_id": self.role_id,
            "password": "Test@1234",
            "full_name": "测试用户"
        })
        create_response, _ = self.service.create_user(user_data)
        create_response = create_response.get_json()
        user_uuid = create_response['data']['uuid']
        
        # 删除用户
        response, status_code = self.service.delete_user(user_uuid)
        
        self.assertEqual(status_code, 200)
        response_dict = response.get_json()
        response_obj = UserResponse.model_validate(response_dict)
        self.assertTrue(response_obj.success)
        self.assertEqual(response_obj.message, "用户删除成功")
        
        # 验证用户已被删除
        get_response, status_code = self.service.get_user_by_uuid(user_uuid)
        get_response = get_response.get_json()
        self.assertEqual(status_code, 404)
        self.assertFalse(get_response['success'])

    def test_get_all_users(self):
        """测试获取所有用户"""
        # 创建几个用户并确保提交
        user1_data = UserCreate.model_validate({
            "user_role_id": self.role_id,
            "password": "Test1@1234",
            "full_name": "用户1"
        })
        response1, _ = self.service.create_user(user1_data)
        self.assertEqual(response1.get_json()['success'], True)
        
        user2_data = UserCreate.model_validate({
            "user_role_id": self.role_id,
            "password": "Test2@1234",
            "full_name": "用户2"
        })
        response2, _ = self.service.create_user(user2_data)
        self.assertEqual(response2.get_json()['success'], True)
        
        # 获取所有用户
        users = self.service.get_all_users()
        
        self.assertEqual(len(users), 2)
        self.assertEqual({u.full_name for u in users}, {"用户1", "用户2"})
        self.assertTrue(all(isinstance(u, UserRead) for u in users))

    def test_reset_password_success(self):
        """测试成功重置密码"""
        # 先创建一个用户
        user_data = UserCreate.model_validate({
            "user_role_id": self.role_id,
            "password": "Test@1234",
            "full_name": "测试用户"
        })
        create_response, _ = self.service.create_user(user_data)
        create_response = create_response.get_json()
        user_uuid = create_response['data']['uuid']
        
        # 重置密码
        password_data = UserPasswordReset(
            current_password="Test@1234",
            new_password="New@1234"
        )
        response, status_code = self.service.reset_password(user_uuid, password_data)
        response_dict = response.get_json()
        response_obj = UserResponse.model_validate(response_dict)
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_obj.success)
        self.assertEqual(response_obj.message, "密码重置成功")

if __name__ == '__main__':
    unittest.main()
