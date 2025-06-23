"""设备注册服务单元测试"""
import unittest
from datetime import datetime, timedelta, timezone
from app import create_app
from app.db import init_db, get_db_session, drop_db
from app.services.device_registry_service import DeviceRegistryService
from app.services.user_service import UserService
from app.services.user_role_service import UserRoleService
from app.schemas.device_registry_schema import (
    DeviceRegistryCreateRequest,
    DeviceRegistryUpdateRequest, 
)
from app.schemas.user_schema import UserCreateRequest
from app.schemas.user_role_schema import UserRoleCreateRequest

class TestDeviceRegistryService(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """设置测试应用和数据库"""
        cls.app = create_app('testing')
        cls.app_context = cls.app.app_context()
        cls.app_context.push()
        drop_db(cls.app)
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
        # 删除所有设备
        devices = self.device_service.get_all_devices()
        for device in devices:
            self.device_service.delete_device(device[0].get_json()['data']['uuid'])
        
        # 删除所有测试用户
        users = self.user_service.get_all_users()
        for user in users:
            self.user_service.delete_user(user[0].get_json()['data']['uuid'])
            
        roles = self.role_service.get_all_roles()
        for role in roles:
            self.role_service.delete_role(role[0].get_json()['data']['uuid'])

    def setUp(self):
        """为每个测试创建新会话和服务实例"""
        self.session = get_db_session()
        self.device_service = DeviceRegistryService(self.session)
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

    def test_create_device_success(self):
        """测试成功创建设备"""
        device_data = DeviceRegistryCreateRequest(
            user_id=self.test_user_id,
            device_type="smart_watch",
            mac_address="00:1A:2B:3C:4D:5E"
        )
        response, status_code = self.device_service.create_device(device_data)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 201)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['message'], "设备注册成功")
        self.assertEqual(response_dict['data']['user_id'], self.test_user_id)
        self.assertEqual(response_dict['data']['device_type'], "smart_watch")
        self.assertEqual(response_dict['data']['mac_address'], "00:1A:2B:3C:4D:5E")

    def test_get_device_by_uuid(self):
        """测试根据UUID获取设备"""
        # 先创建设备
        device_data = DeviceRegistryCreateRequest(
            user_id=self.test_user_id,
            device_type="smart_watch",
            mac_address="00:1A:2B:3C:4D:5E"
        )
        create_response, _ = self.device_service.create_device(device_data)
        device_uuid = create_response.get_json()['data']['uuid']
        
        # 获取设备
        response, status_code = self.device_service.get_device_by_uuid(device_uuid)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['data']['device_type'], "smart_watch")
        self.assertEqual(response_dict['data']['mac_address'], "00:1A:2B:3C:4D:5E")

    def test_get_nonexistent_device(self):
        """测试获取不存在的设备"""
        response, status_code = self.device_service.get_device_by_uuid("00000000-0000-0000-0000-000000000000")
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 404)
        self.assertFalse(response_dict['success'])
        self.assertEqual(response_dict['message'], "未找到该设备, 请检查UUID是否正确")

    def test_update_device(self):
        """测试更新设备信息"""
        # 先创建设备
        device_data = DeviceRegistryCreateRequest(
            user_id=self.test_user_id,
            device_type="smart_watch",
            mac_address="00:1A:2B:3C:4D:5E"
        )
        create_response, _ = self.device_service.create_device(device_data)
        device_uuid = create_response.get_json()['data']['uuid']
        
        # 更新设备
        update_data = DeviceRegistryUpdateRequest(
            device_type="health_monitor",
            is_active=False
        )
        response, status_code = self.device_service.update_device(device_uuid, update_data)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['data']['device_type'], "health_monitor")
        self.assertEqual(response_dict['data']['is_active'], False)

    def test_delete_device(self):
        """测试删除设备"""
        # 先创建设备
        device_data = DeviceRegistryCreateRequest(
            user_id=self.test_user_id,
            device_type="smart_watch",
            mac_address="00:1A:2B:3C:4D:5E"
        )
        create_response, _ = self.device_service.create_device(device_data)
        device_uuid = create_response.get_json()['data']['uuid']
        
        # 删除设备
        response, status_code = self.device_service.delete_device(device_uuid)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['message'], "设备删除成功")
        
        # 验证已删除
        response, status_code = self.device_service.get_device_by_uuid(device_uuid)
        self.assertEqual(status_code, 404)

    def test_get_all_devices(self):
        """测试获取所有设备"""
        # 创建几个设备
        self.device_service.create_device(DeviceRegistryCreateRequest(
            user_id=self.test_user_id,
            device_type="smart_watch",
            mac_address="00:1A:2B:3C:4D:5E"
        ))
        
        user_data = UserCreateRequest(
            user_role_id=self.test_role_id,
            password="Test@1234",
            full_name="测试用户2",
            phone_number="13800138002",
            email="test2@example.com"
        )
        user_response, _ = self.user_service.create_user(user_data)
        
        self.device_service.create_device(DeviceRegistryCreateRequest(
            user_id=user_response.get_json()['data']['id'],
            device_type="health_monitor",
            mac_address="00:1A:2B:3C:4D:5F"
        ))
        
        # 获取所有设备
        devices = self.device_service.get_all_devices()
        
        self.assertEqual(len(devices), 2)
        self.assertEqual({d[0].get_json()['data']['device_type'] for d in devices}, {"smart_watch", "health_monitor"})

if __name__ == '__main__':
    unittest.main()
