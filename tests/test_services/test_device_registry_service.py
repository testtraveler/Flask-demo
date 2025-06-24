"""设备注册服务单元测试"""
import unittest
import random
from datetime import datetime, timedelta, timezone
from uuid import uuid4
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
        init_db(cls.app)
        cls.db_session = get_db_session()

    @classmethod
    def tearDownClass(cls):
        """清理测试数据库"""
        cls.db_session.close()
        drop_db(cls.app)
        cls.app_context.pop()
        
    def cleanup_devices(self):
        """删除所有设备记录"""
        try:
            response, _ = self.device_service.get_all_devices()
            devices_dict = response.get_json()['data']
            for device in devices_dict.values():
                self.device_service.delete_device(device['uuid'])
        except Exception as e:
            print(f"清理设备记录时出错: {e}")

    def cleanup_users(self):
        """删除所有用户记录"""
        try:
            response, _ = self.user_service.get_all_users()
            users_dict = response.get_json()['data']
            for user in users_dict.values():
                self.user_service.delete_user(user['uuid'])
        except Exception as e:
            print(f"清理用户记录时出错: {e}")

    def cleanup_roles(self):
        """删除所有角色记录"""
        try:
            response, _ = self.role_service.get_all_roles()
            roles_dict = response.get_json()['data']
            for role in roles_dict.values():
                self.role_service.delete_role(role['uuid'])
        except Exception as e:
            print(f"清理角色记录时出错: {e}")

    def cleanup_dependencies(self):
        """按正确顺序清理所有依赖项"""
        self.cleanup_devices()
        self.cleanup_users()
        self.cleanup_roles()

    def create_dependencies(self):
        """创建测试所需的依赖项"""
        # 使用有效的角色名称
        role_name = "admin"
        
        # 创建用户角色
        role_service = UserRoleService(self.session)
        role_data = UserRoleCreateRequest(role_name=role_name)
        
        # 检查角色是否已存在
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
        
        # 创建用户 (使用唯一且有效的手机号)
        unique_id = uuid4().hex[:8]
        phone_suffix = ''.join([str(random.randint(0, 9)) for _ in range(8)])
        phone_number = f"138{phone_suffix}"
        
        user_data = UserCreateRequest(
            user_role_id=role_id,
            password="Test@1234",
            full_name="测试用户",
            phone_number=phone_number,
            email=f"test_{unique_id}@example.com"
        )
        
        user_response, status_code = self.user_service.create_user(user_data)
        if status_code != 201:
            self.cleanup_dependencies()
            user_response, status_code = self.user_service.create_user(user_data)
        self.assertEqual(status_code, 201, "用户创建失败")
        user_id = user_response.get_json()['data']['id']
        
        return {
            'role_id': role_id,
            'user_id': user_id
        }

    def setUp(self):
        """为每个测试创建新会话和服务实例"""
        self.session = get_db_session()
        self.device_service = DeviceRegistryService(self.session)
        self.user_service = UserService(self.session)
        self.role_service = UserRoleService(self.session)
        
        # 清理之前的测试数据
        self.cleanup_dependencies()
        
        # 创建新的测试依赖项
        self.dependencies = self.create_dependencies()

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        self.session.close()
        self.cleanup_dependencies()

    def test_create_device_success(self):
        """测试成功创建设备"""
        device_data = DeviceRegistryCreateRequest(
            user_id=self.dependencies['user_id'],
            device_name="智能手表",
            device_type="smart_watch",
            mac_address="00:1A:2B:3C:4D:5E"
        )
        response, status_code = self.device_service.create_device(device_data)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 201)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['message'], "设备注册成功")
        self.assertEqual(response_dict['data']['user_id'], self.dependencies['user_id'])
        self.assertEqual(response_dict['data']['device_type'], "smart_watch")
        self.assertEqual(response_dict['data']['mac_address'], "00:1A:2B:3C:4D:5E")

    def test_get_device_by_uuid(self):
        """测试根据UUID获取设备"""
        # 先创建设备
        device_data = DeviceRegistryCreateRequest(
            user_id=self.dependencies['user_id'],
            device_name="智能手表",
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
            user_id=self.dependencies['user_id'],
            device_name="智能手表",
            device_type="smart_watch",
            mac_address="00:1A:2B:3C:4D:5E"
        )
        create_response, _ = self.device_service.create_device(device_data)
        device_uuid = create_response.get_json()['data']['uuid']
        
        # 更新设备
        update_data = DeviceRegistryUpdateRequest(
            device_name="健康监测器",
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
            user_id=self.dependencies['user_id'],
            device_name="智能手表",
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
        # 创建第一个设备
        self.device_service.create_device(DeviceRegistryCreateRequest(
            user_id=self.dependencies['user_id'],
            device_name="智能手表",
            device_type="smart_watch",
            mac_address="00:1A:2B:3C:4D:5E"
        ))
        
        # 创建第二个用户和设备
        unique_id = uuid4().hex[:8]
        phone_suffix = ''.join([str(random.randint(0, 9)) for _ in range(8)])
        phone_number = f"138{phone_suffix}"
        
        user_data = UserCreateRequest(
            user_role_id=self.dependencies['role_id'],
            password="Test@1234",
            full_name="测试用户2",
            phone_number=phone_number,
            email=f"test2_{unique_id}@example.com"
        )
        
        user_response, _ = self.user_service.create_user(user_data)
        new_user_id = user_response.get_json()['data']['id']
        
        self.device_service.create_device(DeviceRegistryCreateRequest(
            user_id=new_user_id,
            device_name="健康监测器",
            device_type="health_monitor",
            mac_address="00:1A:2B:3C:4D:5F"
        ))
        
        # 获取所有设备
        response, status_code = self.device_service.get_all_devices()
        self.assertEqual(status_code, 200)
        
        devices_dict = response.get_json()['data']
        devices = list(devices_dict.values())
        
        self.assertEqual(len(devices), 2)
        device_types = {device['device_type'] for device in devices}
        self.assertEqual(device_types, {"smart_watch", "health_monitor"})

if __name__ == '__main__':
    unittest.main()