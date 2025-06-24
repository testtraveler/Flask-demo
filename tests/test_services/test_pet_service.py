"""宠物服务单元测试"""
import unittest
from app import create_app
from app.db import init_db, get_db_session, drop_db
from app.services.pet_service import PetService
from app.services.user_service import UserService
from app.services.user_role_service import UserRoleService
from app.schemas.pet_schema import (
    PetCreateRequest,
    PetUpdateRequest,
    PetResponse
)
from app.schemas.user_schema import UserCreateRequest
from app.schemas.user_role_schema import UserRoleCreateRequest

class TestPetService(unittest.TestCase):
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
        
    def create_dependencies(self):
        """创建测试所需的依赖项（角色和用户）"""
        session = self.session
        
        # 创建用户角色
        role_service = UserRoleService(session)
        role_data = UserRoleCreateRequest(role_name="admin")
        role_response, status_code = role_service.create_role(role_data)
        self.assertEqual(status_code, 201, "角色创建失败")
        role_id = role_response.get_json()['data']['id']
        
        # 创建用户
        user_service = UserService(session)
        user_data = UserCreateRequest(
            user_role_id=role_id,
            password="Test@1234",
            full_name="测试用户",
            phone_number="13800138000",
            email="test@example.com"
        )
        user_response, status_code = user_service.create_user(user_data)
        self.assertEqual(status_code, 201, "用户创建失败")
        user_id = user_response.get_json()['data']['id']
        
        return {
            'role_id': role_id,
            'user_id': user_id
        }

    def cleanup_pets(self):
        """使用PetService删除所有宠物"""
        response, _ = self.service.get_all_pets()
        pets_dict = response.get_json()['data']
        
        for pet in pets_dict.values():
            pet_uuid = pet['uuid']
            delete_response, code = self.service.delete_pet(pet_uuid)
            self.assertEqual(code, 200, "宠物删除失败")

    def cleanup_dependencies(self):
        """清理所有依赖项（宠物、用户、角色）"""
        session = self.session
        user_service = UserService(session)
        role_service = UserRoleService(session)
        
        # 清理宠物
        self.cleanup_pets()
        
        # 清理用户
        response, _ = user_service.get_all_users()
        users_dict = response.get_json()['data']
        for user in users_dict.values():
            user_uuid = user['uuid']
            user_service.delete_user(user_uuid)
        
        # 清理角色
        response, _ = role_service.get_all_roles()
        roles_dict = response.get_json()['data']
        for role in roles_dict.values():
            role_uuid = role['uuid']
            role_service.delete_role(role_uuid)

    def setUp(self):
        """为每个测试创建新会话、服务实例和依赖项"""
        self.session = get_db_session()
        self.service = PetService(self.session)
        self.dependencies = self.create_dependencies()
        self.cleanup_pets()

    def tearDown(self):
        """回滚并关闭会话，清理所有依赖项"""
        self.session.rollback()
        self.session.close()
        self.cleanup_dependencies()

    def test_create_pet_success(self):
        """测试成功创建宠物"""
        pet_data = PetCreateRequest(
            owner_id=self.dependencies['user_id'],
            name="豆豆",
            pet_type="dog",
            special_notes="对花生过敏"
        )
        
        response, status_code = self.service.create_pet(pet_data)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 201)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['message'], "宠物创建成功")
        self.assertEqual(response_dict['data']['name'], "豆豆")
        self.assertEqual(response_dict['data']['pet_type'], "dog")
        self.assertEqual(response_dict['data']['special_notes'], "对花生过敏")
        self.assertIsNotNone(response_dict['data']['uuid'])

    def test_get_pet_by_uuid_success(self):
        """测试成功获取宠物"""
        # 先创建一个宠物
        pet_data = PetCreateRequest(
            owner_id=self.dependencies['user_id'],
            name="豆豆",
            pet_type="dog"
        )
        create_response, status_code = self.service.create_pet(pet_data)
        self.assertEqual(status_code, 201, "宠物创建失败")
        create_data = create_response.get_json()
        pet_uuid = create_data['data']['uuid']
        
        # 获取宠物
        response, status_code = self.service.get_pet_by_uuid(pet_uuid)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['data']['name'], "豆豆")
        self.assertEqual(response_dict['data']['pet_type'], "dog")

    def test_get_pet_by_uuid_not_found(self):
        """测试获取不存在的宠物"""
        response, status_code = self.service.get_pet_by_uuid("00000000-0000-0000-0000-000000000000")
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 404)
        self.assertFalse(response_dict['success'])
        self.assertEqual(response_dict['message'], "未找到该宠物, 请检查UUID是否正确")

    def test_update_pet_success(self):
        """测试成功更新宠物"""
        # 先创建一个宠物
        pet_data = PetCreateRequest(
            owner_id=self.dependencies['user_id'],
            name="豆豆",
            pet_type="dog"
        )
        create_response, status_code = self.service.create_pet(pet_data)
        self.assertEqual(status_code, 201, "宠物创建失败")
        create_data = create_response.get_json()
        pet_uuid = create_data['data']['uuid']
        
        # 更新宠物
        update_data = PetUpdateRequest(
            name="毛毛",
            pet_type="cat",
            special_notes="对牛奶过敏"
        )
        response, status_code = self.service.update_pet(pet_uuid, update_data)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['data']['name'], "毛毛")
        self.assertEqual(response_dict['data']['pet_type'], "cat")
        self.assertEqual(response_dict['data']['special_notes'], "对牛奶过敏")

    def test_delete_pet_success(self):
        """测试成功删除宠物"""
        # 先创建一个宠物
        pet_data = PetCreateRequest(
            owner_id=self.dependencies['user_id'],
            name="豆豆",
            pet_type="dog"
        )
        create_response, status_code = self.service.create_pet(pet_data)
        self.assertEqual(status_code, 201, "宠物创建失败")
        create_data = create_response.get_json()
        pet_uuid = create_data['data']['uuid']
        
        # 删除宠物
        response, status_code = self.service.delete_pet(pet_uuid)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['message'], "宠物删除成功")
        
        # 验证宠物已被删除
        get_response, status_code = self.service.get_pet_by_uuid(pet_uuid)
        get_data = get_response.get_json()
        self.assertEqual(status_code, 404)
        self.assertFalse(get_data['success'])

    def test_get_all_pets(self):
        """测试获取所有宠物"""
        # 创建几个宠物
        self.service.create_pet(PetCreateRequest(
            owner_id=self.dependencies['user_id'],
            name="豆豆",
            pet_type="dog"
        ))
        self.service.create_pet(PetCreateRequest(
            owner_id=self.dependencies['user_id'],
            name="咪咪",
            pet_type="cat"
        ))
        
        # 获取所有宠物
        response, status_code = self.service.get_all_pets()
        self.assertEqual(status_code, 200, "获取宠物列表失败")
        
        pets_dict = response.get_json()['data']
        pets = list(pets_dict.values())
        
        self.assertEqual(len(pets), 2)
        pet_names = {pet['name'] for pet in pets}
        self.assertEqual(pet_names, {"豆豆", "咪咪"})

if __name__ == '__main__':
    unittest.main()