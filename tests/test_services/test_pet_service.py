"""宠物服务单元测试"""
import unittest
from app import create_app
from app.db import init_db, get_db_session, drop_db
from app.services.pet_service import PetService
from app.services.user_service import UserService
from app.services.user_role_service import UserRoleService
from app.schemas.pet_schema import (
    PetCreate,
    PetUpdate, 
    PetRead,
    PetResponse
)
from app.schemas.user_schema import UserCreate
from app.schemas.user_role_schema import UserRoleCreate

class TestPetService(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """设置测试应用和数据库"""
        cls.app = create_app('testing')
        cls.app_context = cls.app.app_context()
        cls.app_context.push()
        
        init_db(cls.app)
        cls.db_session = get_db_session()

        # 创建测试角色和用户
        role_service = UserRoleService(cls.db_session)
        role_data = UserRoleCreate.model_validate({"role_name": "admin"})
        role_response, _ = role_service.create_role(role_data)
        cls.role_id = role_response.get_json()['data']['id']

        user_service = UserService(cls.db_session)
        user_data = UserCreate.model_validate({
            "user_role_id": cls.role_id,
            "password": "Test@1234",
            "full_name": "宠物主人",
            "phone_number": "13800138000",
            "email": "owner@example.com"
        })
        user_response, _ = user_service.create_user(user_data)
        cls.user_id = user_response.get_json()['data']['id']

    @classmethod
    def tearDownClass(cls):
        """清理测试数据库"""
        cls.db_session.close()
        drop_db(cls.app)
        cls.app_context.pop()
        
    def cleanup_pets(self):
        """使用PetService删除所有宠物"""
        pets = self.service.get_all_pets()
        for pet in pets:
            delete_response, _ = self.service.delete_pet(pet.uuid)
            delete_response = delete_response.get_json()
            self.assertTrue(delete_response['success'])

    def setUp(self):
        """为每个测试创建新会话和服务实例"""
        self.session = get_db_session()
        self.service = PetService(self.session)
        # 确保测试前表是空的
        self.cleanup_pets()

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        self.session.close()

    def test_create_pet_success(self):
        """测试成功创建宠物"""
        pet_data = PetCreate.model_validate({
            "owner_id": self.user_id,
            "name": "豆豆",
            "pet_type": "dog",
            "special_notes": "对花生过敏"
        })
        response, status_code = self.service.create_pet(pet_data)
        response_dict = response.get_json()
        response_obj = PetResponse.model_validate(response_dict)
        
        self.assertEqual(status_code, 201)
        self.assertTrue(response_obj.success)
        self.assertEqual(response_obj.message, "宠物创建成功")
        self.assertEqual(response_obj.data['name'], "豆豆")
        self.assertEqual(response_obj.data['pet_type'], "dog")
        self.assertEqual(response_obj.data['special_notes'], "对花生过敏")
        self.assertIsNotNone(response_obj.data['uuid'])

    def test_get_pet_by_uuid_success(self):
        """测试成功获取宠物"""
        # 先创建一个宠物
        pet_data = PetCreate.model_validate({
            "owner_id": self.user_id,
            "name": "豆豆",
            "pet_type": "dog"
        })
        create_response, _ = self.service.create_pet(pet_data)
        create_response = create_response.get_json()
        pet_uuid = create_response['data']['uuid']
        
        # 获取宠物
        response, status_code = self.service.get_pet_by_uuid(pet_uuid)
        response_dict = response.get_json()
        response_obj = PetResponse.model_validate(response_dict)
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_obj.success)
        self.assertEqual(response_obj.data['name'], "豆豆")
        self.assertEqual(response_obj.data['pet_type'], "dog")

    def test_get_pet_by_uuid_not_found(self):
        """测试获取不存在的宠物"""
        response, status_code = self.service.get_pet_by_uuid("00000000-0000-0000-0000-000000000000")
        response = response.get_json()
        
        self.assertEqual(status_code, 404)
        self.assertFalse(response['success'])
        self.assertEqual(response['message'], "未找到该宠物, 请检查UUID是否正确")

    def test_update_pet_success(self):
        """测试成功更新宠物"""
        # 先创建一个宠物
        pet_data = PetCreate.model_validate({
            "owner_id": self.user_id,
            "name": "豆豆",
            "pet_type": "dog"
        })
        create_response, _ = self.service.create_pet(pet_data)
        create_response = create_response.get_json()
        
        pet_uuid = create_response['data']['uuid']
        
        # 更新宠物
        update_data = PetUpdate.model_validate({
            "name": "毛毛",
            "pet_type": "cat",
            "special_notes": "对牛奶过敏"
        })
        response, status_code = self.service.update_pet(pet_uuid, update_data)
        response_dict = response.get_json()
        response_obj = PetResponse.model_validate(response_dict)
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_obj.success)
        self.assertEqual(response_obj.data['name'], "毛毛")
        self.assertEqual(response_obj.data['pet_type'], "cat")
        self.assertEqual(response_obj.data['special_notes'], "对牛奶过敏")

    def test_delete_pet_success(self):
        """测试成功删除宠物"""
        # 先创建一个宠物
        pet_data = PetCreate.model_validate({
            "owner_id": self.user_id,
            "name": "豆豆",
            "pet_type": "dog"
        })
        create_response, _ = self.service.create_pet(pet_data)
        create_response = create_response.get_json()
        pet_uuid = create_response['data']['uuid']
        
        # 删除宠物
        response, status_code = self.service.delete_pet(pet_uuid)
        
        self.assertEqual(status_code, 200)
        response_dict = response.get_json()
        response_obj = PetResponse.model_validate(response_dict)
        self.assertTrue(response_obj.success)
        self.assertEqual(response_obj.message, "宠物删除成功")
        
        # 验证宠物已被删除
        get_response, status_code = self.service.get_pet_by_uuid(pet_uuid)
        get_response = get_response.get_json()
        self.assertEqual(status_code, 404)
        self.assertFalse(get_response['success'])

    def test_get_all_pets(self):
        """测试获取所有宠物"""
        # 创建几个宠物
        self.service.create_pet(PetCreate.model_validate({
            "owner_id": self.user_id,
            "name": "豆豆",
            "pet_type": "dog"
        }))
        self.service.create_pet(PetCreate.model_validate({
            "owner_id": self.user_id,
            "name": "咪咪",
            "pet_type": "cat"
        }))
        
        # 获取所有宠物
        pets = self.service.get_all_pets()
        
        self.assertEqual(len(pets), 2)
        self.assertEqual({p.name for p in pets}, {"豆豆", "咪咪"})
        self.assertTrue(all(isinstance(p, PetRead) for p in pets))

if __name__ == '__main__':
    unittest.main()
