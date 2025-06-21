"""用户服务测试模块"""
import unittest
from app import create_app
from app.db import engine
from app.models import Base
from app.services.user_service import UserService
from app.services.user_role_service import UserRoleService
from app.schemas.user_schema import UserCreate, UserUpdate
from app.schemas.user_role_schema import UserRoleCreate
from sqlalchemy.orm import sessionmaker

class TestUserService(unittest.TestCase):
    TEST_ROLE_NAME = "admin"
    
    @classmethod
    def setUpClass(cls):
        """设置测试数据库和会话"""
        cls.app = create_app('testing')
        cls.app_context = cls.app.app_context()
        cls.app_context.push()
        cls.Session = sessionmaker(bind=engine)
        Base.metadata.drop_all(engine)
        Base.metadata.create_all(engine)
        
        # 使用UserRoleService创建测试角色
        session = cls.Session()
        role_service = UserRoleService(session)
        role_data = UserRoleCreate(role_name=cls.TEST_ROLE_NAME)
        response, _ = role_service.create_role(role_data)
        response_data = response.get_json()
        cls.test_role_id = response_data['data']['id']
        session.close()

    @classmethod
    def tearDownClass(cls):
        """清理测试数据库"""
        session = cls.Session()
        # 使用服务清理所有数据
        user_service = UserService(session)
        role_service = UserRoleService(session)
        
        # 清理用户数据
        users = user_service.get_all_users()
        for user in users:
            user_service.delete_user(user.uuid)
            
        # 清理角色数据
        roles = role_service.get_all_roles()
        for role in roles:
            role_service.delete_role(role.uuid)
            
        session.commit()
        session.close()
        Base.metadata.drop_all(engine)
        cls.app_context.pop()

    def setUp(self):
        """为每个测试创建新会话和服务实例"""
        self.session = self.Session()
        self.user_service = UserService(self.session)
        self.role_service = UserRoleService(self.session)
        
        # 使用服务确保测试前数据为空
        users = self.user_service.get_all_users()
        for user in users:
            self.user_service.delete_user(user.uuid)

    def tearDown(self):
        """回滚并关闭会话"""
        self.session.rollback()
        self.session.close()

    def test_create_user_success(self):
        """测试成功创建用户"""
        user_data = UserCreate(
            user_role_id=self.test_role_id,
            password="ValidPassword123!",  # 符合8字符以上要求
            full_name="测试用户",
            phone_number="13800138000",  # 有效手机号
            email="test@example.com"
        )
        response, status_code = self.user_service.create_user(user_data)
        self.assertEqual(status_code, 200)
        response_data = response.get_json()
        self.assertTrue(response_data['success'])
        
        self.assertTrue(response_data['success'])
        self.assertEqual(response_data['message'], "用户创建成功")
        self.assertEqual(response_data['data']['full_name'], "测试用户")
        self.assertIsNotNone(response_data['data']['id'])

    def test_create_user_duplicate_phone(self):
        """测试创建重复手机号用户"""
        # 先创建一个用户
        user_data = UserCreate(
            user_role_id=self.test_role_id,
            password="ValidPassword123!",
            full_name="测试用户",
            phone_number="13800138000"  # 有效手机号
        )
        self.user_service.create_user(user_data)
        
        # 尝试创建重复手机号用户
        response, status_code = self.user_service.create_user(user_data)
        self.assertEqual(status_code, 409)  # Conflict
        response_data = response.get_json()
        self.assertFalse(response_data['success'])
        
        self.assertFalse(response_data['success'])
        self.assertEqual(response_data['message'], "该手机号已注册")

    def test_create_user_duplicate_email(self):
        """测试创建重复邮箱用户"""
        # 先创建一个用户
        user_data = UserCreate(
            user_role_id=self.test_role_id,
            password="ValidPassword123!",
            full_name="测试用户",
            email="test@example.com"
        )
        self.user_service.create_user(user_data)
        
        # 尝试创建重复邮箱用户
        duplicate_data = UserCreate(
            user_role_id=self.test_role_id,
            password="AnotherPassword123!",
            full_name="另一个用户",
            email="test@example.com"
        )
        response, status_code = self.user_service.create_user(duplicate_data)
        self.assertEqual(status_code, 409)  # Conflict
        response_data = response.get_json()
        self.assertFalse(response_data['success'])
        
        self.assertFalse(response_data['success'])
        self.assertEqual(response_data['message'], "该邮箱已注册")

    def test_get_user_by_uuid_success(self):
        """测试成功获取用户"""
        # 先创建一个用户
        user_data = UserCreate(
            user_role_id=self.test_role_id,
            password="ValidPassword123!",
            full_name="测试用户",
            phone_number=None,  # 可选手机号
            email=None  # 可选邮箱
        )
        response, status_code = self.user_service.create_user(user_data)
        self.assertEqual(status_code, 200)
        create_data = response.get_json()
        user_uuid = create_data['data']['uuid']
        
        # 获取用户
        response, status_code = self.user_service.get_user_by_uuid(user_uuid)
        self.assertEqual(status_code, 200)
        response_data = response.get_json()
        self.assertTrue(response_data['success'])
        
        self.assertTrue(response_data['success'])
        self.assertEqual(response_data['data']['full_name'], "测试用户")

    def test_get_user_by_uuid_not_found(self):
        """测试获取不存在的用户"""
        response, status_code = self.user_service.get_user_by_uuid("00000000-0000-0000-0000-000000000000")
        self.assertEqual(status_code, 404)  # Not Found
        response_data = response.get_json()
        self.assertFalse(response_data['success'])
        
        self.assertFalse(response_data['success'])
        self.assertEqual(response_data['message'], "未找到该用户")

    def test_update_user_success(self):
        """测试成功更新用户"""
        # 先创建一个用户
        user_data = UserCreate(
            user_role_id=self.test_role_id,
            password="ValidPassword123!",
            full_name="测试用户",
            phone_number=None,
            email="old@example.com"
        )
        create_response, _ = self.user_service.create_user(user_data)
        create_data = create_response.get_json()
        user_uuid = create_data['data']['uuid']
        
        # 更新用户
        update_data = UserUpdate(
            full_name="更新用户",
            email="new@example.com"
        )
        response, status_code = self.user_service.update_user(user_uuid, update_data)
        self.assertEqual(status_code, 200)
        response_data = response.get_json()
        self.assertTrue(response_data['success'])
        
        self.assertTrue(response_data['success'])
        self.assertEqual(response_data['data']['full_name'], "更新用户")
        self.assertEqual(response_data['data']['email'], "new@example.com")

    def test_update_user_duplicate_email(self):
        """测试更新为重复邮箱"""
        # 创建两个用户
        user1_data = UserCreate(
            user_role_id=self.test_role_id,
            password="ValidPassword123!",
            full_name="用户1",
            phone_number=None,
            email="user1@example.com"
        )
        user2_data = UserCreate(
            user_role_id=self.test_role_id,
            password="ValidPassword123!",
            full_name="用户2",
            phone_number=None,
            email="user2@example.com"
        )
        user1_response, _ = self.user_service.create_user(user1_data)
        user2_response, _ = self.user_service.create_user(user2_data)
        user2_uuid = user2_response.get_json()['data']['uuid']
        
        # 尝试将用户2邮箱更新为用户1的邮箱
        update_data = UserUpdate(email="user1@example.com")
        response, status_code = self.user_service.update_user(user2_uuid, update_data)
        self.assertEqual(status_code, 409)  # Conflict
        response_data = response.get_json()
        self.assertFalse(response_data['success'])
        
        self.assertFalse(response_data['success'])
        self.assertEqual(response_data['message'], "该邮箱已被使用")

    def test_delete_user_success(self):
        """测试成功删除用户"""
        # 先创建一个用户
        user_data = UserCreate(
            user_role_id=self.test_role_id,
            password="ValidPassword123!",
            full_name="测试用户",
            phone_number=None,
            email=None
        )
        create_response, _ = self.user_service.create_user(user_data)
        create_data = create_response.get_json()
        user_uuid = create_data['data']['uuid']
        
        # 删除用户
        response, status_code = self.user_service.delete_user(user_uuid)
        self.assertEqual(status_code, 200)
        response_data = response.get_json()
        self.assertTrue(response_data['success'])
        
        self.assertTrue(response_data['success'])
        self.assertEqual(response_data['message'], "用户删除成功")
        
        # 验证用户已被删除
        get_response, _ = self.user_service.get_user_by_uuid(user_uuid)
        get_data = get_response.get_json()
        self.assertFalse(get_data['success'])

    def test_get_all_users(self):
        """测试获取所有用户"""
        # 创建几个用户
        self.user_service.create_user(UserCreate(
            user_role_id=self.test_role_id,
            password="ValidPass123",
            full_name="用户1",
            phone_number=None
        ))
        self.user_service.create_user(UserCreate(
            user_role_id=self.test_role_id,
            password="ValidPass456",
            full_name="用户2",
            phone_number=None
        ))
        # 创建另一个角色和用户
        new_role_data = UserRoleCreate(role_name="companion")
        role_response, _ = self.role_service.create_role(new_role_data)
        new_role_id = role_response.get_json()['data']['id']
        
        self.user_service.create_user(UserCreate(
            user_role_id=new_role_id,
            password="Pass33423G",
            full_name="用户3"
        ))
        
        # 获取所有用户
        users = self.user_service.get_all_users()
        
        self.assertEqual(len(users), 3)
        self.assertEqual({u.full_name for u in users}, {"用户1", "用户2", "用户3"})

if __name__ == '__main__':
    unittest.main()
