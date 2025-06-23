"""位置服务单元测试"""
import unittest
from datetime import datetime, timedelta, timezone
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
        
    def cleanup_test_data(self):
        """删除所有测试数据"""
        # 删除所有位置记录
        locations = self.location_service.get_all_locations()
        for loc in locations:
            self.location_service.delete_location(loc[0].get_json()['data']['uuid'])
        
        # 删除所有测试用户
        users = self.user_service.get_all_users()
        for user in users:
            self.user_service.delete_user(user[0].get_json()['data']['uuid'])
            
        # 删除所有测试角色
        roles = self.role_service.get_all_roles()
        for role in roles:
            self.role_service.delete_role(role[0].get_json()['data']['uuid'])

    def setUp(self):
        """为每个测试创建新会话和服务实例"""
        self.session = get_db_session()
        self.location_service = LocationService(self.session)
        self.user_service = UserService(self.session)
        self.role_service = UserRoleService(self.session)
        self.cleanup_test_data()

        # 创建测试角色
        role_data = UserRoleCreateRequest(role_name="admin")
        role_response, _ = self.role_service.create_role(role_data)
        self.test_role_id = role_response.get_json()['data']['id']

        # 创建测试用户
        user_data = UserCreateRequest(
            user_role_id=self.test_role_id,
            password="Test@1234",
            full_name="测试用户",
            phone_number="13800138000",
            email="test@example.com"
        )
        user_response, _ = self.user_service.create_user(user_data)
        self.test_user_id = user_response.get_json()['data']['id']

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        self.session.close()

    def test_create_location_success(self):
        """测试成功创建位置记录"""
        location_data = LocationCreateRequest(
            user_id=self.test_user_id,
            latitude=39.9042,
            longitude=116.4074
        )
        response, status_code = self.location_service.create_location(location_data)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 201)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['message'], "位置记录创建成功")
        self.assertEqual(response_dict['data']['user_id'], self.test_user_id)
        self.assertEqual(float(response_dict['data']['latitude']), 39.9042)
        self.assertEqual(float(response_dict['data']['longitude']), 116.4074)

    def test_get_location_by_uuid(self):
        """测试根据UUID获取位置记录"""
        # 先创建位置记录
        location_data = LocationCreateRequest(
            user_id=self.test_user_id,
            latitude=39.9042,
            longitude=116.4074
        )
        create_response, _ = self.location_service.create_location(location_data)
        location_uuid = create_response.get_json()['data']['uuid']
        
        # 获取位置记录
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
        # 先创建位置记录
        location_data = LocationCreateRequest(
            user_id=self.test_user_id,
            latitude=39.9042,
            longitude=116.4074
        )
        create_response, _ = self.location_service.create_location(location_data)
        location_uuid = create_response.get_json()['data']['uuid']
        
        # 更新位置记录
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
        # 先创建位置记录
        location_data = LocationCreateRequest(
            user_id=self.test_user_id,
            latitude=39.9042,
            longitude=116.4074
        )
        create_response, _ = self.location_service.create_location(location_data)
        location_uuid = create_response.get_json()['data']['uuid']
        
        # 删除位置记录
        response, status_code = self.location_service.delete_location(location_uuid)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['message'], "位置记录删除成功")
        
        # 验证已删除
        response, status_code = self.location_service.get_location_by_uuid(location_uuid)
        self.assertEqual(status_code, 404)

    def test_get_all_locations(self):
        """测试获取所有位置记录"""
        # 创建几个位置记录
        self.location_service.create_location(LocationCreateRequest(
            user_id=self.test_user_id,
            latitude=39.9042,
            longitude=116.4074
        ))
        
        user_data = UserCreateRequest(
            user_role_id=self.test_role_id,
            password="Test@1234",
            full_name="测试用户2",
            phone_number="13800138002",
            email="test2@example.com"
        )
        user_response, _ = self.user_service.create_user(user_data)
        
        self.location_service.create_location(LocationCreateRequest(
            user_id=user_response.get_json()['data']['id'],
            latitude=39.9130,
            longitude=116.3903
        ))
        
        # 获取所有位置记录
        locations = self.location_service.get_all_locations()
        
        self.assertEqual(len(locations), 2)
        self.assertEqual({float(loc[0].get_json()['data']['latitude']) for loc in locations}, {39.9042, 39.9130})

if __name__ == '__main__':
    unittest.main()
