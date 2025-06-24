"""位置服务单元测试"""
import unittest
import random
from uuid import uuid4
from app import create_app
from app.db import init_db, get_db_session, drop_db
from app.services.location_service import LocationService
from app.services.user_service import UserService
from app.services.user_role_service import UserRoleService
from app.schemas.location_schema import (
    LocationCreateRequest,
    LocationUpdateRequest, 
)
from app.schemas.user_schema import UserCreateRequest
from app.schemas.user_role_schema import UserRoleCreateRequest

class TestLocationService(unittest.TestCase):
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
        
    def cleanup_locations(self):
        """使用LocationService删除所有位置记录"""
        try:
            response, _ = self.location_service.get_all_locations()
            locations_dict = response.get_json()['data']
            
            for location in locations_dict.values():
                location_uuid = location['uuid']
                _, status_code = self.location_service.delete_location(location_uuid)
        except Exception as e:
            print(f"清理位置记录时出错: {e}")

    def cleanup_users(self):
        """使用UserService删除所有用户"""
        try:
            response, _ = self.user_service.get_all_users()
            users_dict = response.get_json()['data']
            
            for user in users_dict.values():
                user_uuid = user['uuid']
                _, status_code = self.user_service.delete_user(user_uuid)
        except Exception as e:
            print(f"清理用户时出错: {e}")

    def cleanup_roles(self):
        """使用RoleService删除所有角色"""
        try:
            response, _ = self.role_service.get_all_roles()
            roles_dict = response.get_json()['data']
            
            for role in roles_dict.values():
                role_uuid = role['uuid']
                _, status_code = self.role_service.delete_role(role_uuid)
        except Exception as e:
            print(f"清理角色时出错: {e}")

    def cleanup_dependencies(self):
        """按正确顺序清理所有依赖项"""
        self.cleanup_locations()
        self.cleanup_users()
        self.cleanup_roles()

    def create_dependencies(self):
        """创建测试所需的依赖项（角色和用户）"""
        # 使用有效的角色名称
        role_name = "admin"
        
        # 创建用户角色
        role_service = UserRoleService(self.session)
        role_data = UserRoleCreateRequest(role_name=role_name)
        
        # 检查角色是否已存在 - 使用get_all_roles方法
        response, status_code = role_service.get_all_roles()
        if status_code == 200:
            roles = response.get_json()['data']
            existing_role = next((r for r in roles.values() if r['role_name'] == role_name), None)
            if existing_role:
                role_id = existing_role['id']
            else:
                role_response, status_code = role_service.create_role(role_data)
                self.assertEqual(status_code, 201, "角色创建失败")
                role_id = role_response.get_json()['data']['id']
        else:
            role_response, status_code = role_service.create_role(role_data)
            self.assertEqual(status_code, 201, "角色创建失败")
            role_id = role_response.get_json()['data']['id']
        
        # 创建用户
        unique_id = uuid4().hex[:8]
        user_service = UserService(self.session)
        
        # 生成有效的11位手机号
        phone_suffix = ''.join([str(random.randint(0, 9)) for _ in range(8)])
        phone_number = f"138{phone_suffix}"
        
        user_data = UserCreateRequest(
            user_role_id=role_id,
            password="Test@1234",
            full_name="测试用户",
            phone_number=phone_number,
            email=f"test_{unique_id}@example.com"
        )
        
        # 创建用户
        user_response, status_code = user_service.create_user(user_data)
        if status_code != 201:
            # 尝试清理并重新创建
            self.cleanup_users()
            user_response, status_code = user_service.create_user(user_data)
        
        self.assertEqual(status_code, 201, "用户创建失败")
        user_id = user_response.get_json()['data']['id']
        
        return {
            'role_id': role_id,
            'user_id': user_id,
            'role_name': role_name,
            'email': user_data.email
        }

    def setUp(self):
        """为每个测试创建新会话、服务实例和依赖项"""
        self.session = get_db_session()
        self.location_service = LocationService(self.session)
        self.user_service = UserService(self.session)
        self.role_service = UserRoleService(self.session)
        
        self.cleanup_dependencies()
        self.dependencies = self.create_dependencies()

    def tearDown(self):
        """回滚并关闭会话，清理所有依赖项"""
        self.session.rollback()
        self.session.close()
        self.cleanup_dependencies()

    def test_create_location_success(self):
        """测试成功创建位置记录"""
        location_data = LocationCreateRequest(
            user_id=self.dependencies['user_id'],
            latitude=39.9042,
            longitude=116.4074
        )
        response, status_code = self.location_service.create_location(location_data)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 201)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['message'], "位置记录创建成功")
        self.assertEqual(response_dict['data']['user_id'], self.dependencies['user_id'])
        self.assertEqual(float(response_dict['data']['latitude']), 39.9042)
        self.assertEqual(float(response_dict['data']['longitude']), 116.4074)

    def test_get_location_by_uuid(self):
        """测试根据UUID获取位置记录"""
        location_data = LocationCreateRequest(
            user_id=self.dependencies['user_id'],
            latitude=39.9042,
            longitude=116.4074
        )
        create_response, status_code = self.location_service.create_location(location_data)
        self.assertEqual(status_code, 201, "创建位置记录失败")
        
        create_data = create_response.get_json()
        location_uuid = create_data['data']['uuid']
        
        response, status_code = self.location_service.get_location_by_uuid(location_uuid)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(float(response_dict['data']['latitude']), 39.9042)

    def test_get_nonexistent_location(self):
        """测试获取不存在的位置记录"""
        response, status_code = self.location_service.get_location_by_uuid("00000000-0000-0000-0000-000000000000")
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 404)
        self.assertFalse(response_dict['success'])
        self.assertEqual(response_dict['message'], "未找到该位置记录, 请检查UUID是否正确")

    def test_update_location(self):
        """测试更新位置记录"""
        location_data = LocationCreateRequest(
            user_id=self.dependencies['user_id'],
            latitude=39.9042,
            longitude=116.4074
        )
        create_response, status_code = self.location_service.create_location(location_data)
        self.assertEqual(status_code, 201, "创建位置记录失败")
        
        create_data = create_response.get_json()
        location_uuid = create_data['data']['uuid']
        
        update_data = LocationUpdateRequest(
            latitude=39.9130,
            longitude=116.3903
        )
        response, status_code = self.location_service.update_location(location_uuid, update_data)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(float(response_dict['data']['latitude']), 39.9130)
        self.assertEqual(float(response_dict['data']['longitude']), 116.3903)

    def test_delete_location(self):
        """测试删除位置记录"""
        location_data = LocationCreateRequest(
            user_id=self.dependencies['user_id'],
            latitude=39.9042,
            longitude=116.4074
        )
        create_response, status_code = self.location_service.create_location(location_data)
        self.assertEqual(status_code, 201, "创建位置记录失败")
        
        create_data = create_response.get_json()
        location_uuid = create_data['data']['uuid']
        
        response, status_code = self.location_service.delete_location(location_uuid)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['message'], "位置记录删除成功")
        
        response, status_code = self.location_service.get_location_by_uuid(location_uuid)
        self.assertEqual(status_code, 404)

    def test_get_all_locations(self):
        """测试获取所有位置记录"""
        self.location_service.create_location(LocationCreateRequest(
            user_id=self.dependencies['user_id'],
            latitude=39.9042,
            longitude=116.4074
        ))
        
        new_dependencies = self.create_dependencies()
        
        self.location_service.create_location(LocationCreateRequest(
            user_id=new_dependencies['user_id'],
            latitude=39.9130,
            longitude=116.3903
        ))
        
        response, status_code = self.location_service.get_all_locations()
        self.assertEqual(status_code, 200, "获取所有位置记录失败")
        
        locations_dict = response.get_json()['data']
        locations = list(locations_dict.values())
        
        self.assertEqual(len(locations), 2)
        latitudes = {float(loc['latitude']) for loc in locations}
        self.assertEqual(latitudes, {39.9042, 39.9130})

if __name__ == '__main__':
    unittest.main()