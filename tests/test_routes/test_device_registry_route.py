import unittest
from datetime import datetime
from app import create_app
from app.db import init_db, get_db_session, drop_db
from flask_jwt_extended import create_access_token

class TestDeviceRegistryRoutesRealDB(unittest.TestCase):
    """使用真实数据库测试设备注册路由"""
    
    @classmethod
    def setUpClass(cls):
        """类级别设置"""
        # 创建测试应用实例并初始化JWT
        cls.app = create_app(config_name='testing')
        cls.client = cls.app.test_client()
        
        cls.app_context = cls.app.app_context()
        cls.app_context.push()
        
        # 初始化测试数据库
        drop_db(cls.app)
        init_db(cls.app)
        cls.db_session = get_db_session()
        
        # 创建测试token需要在应用上下文中
        cls.token = create_access_token(identity='test_user')
        cls.headers = {'Authorization': f'Bearer {cls.token}'}
        
        # 创建所有依赖项
        cls.create_dependencies()
    
    @classmethod
    def tearDownClass(cls):
        """清理测试数据库"""
        cls.db_session.close()
        drop_db(cls.app)
        cls.app_context.pop()
        
    @classmethod
    def create_dependencies(cls):
        """创建所有测试依赖项"""
        # 1. 创建用户角色
        role_response = cls.client.post(
            '/api/user_roles',
            json={'role_name': 'admin'},
            headers=cls.headers
        )
        cls.user_role_id = role_response.json['data']['id']
        
        # 2. 创建用户
        user_response = cls.client.post(
            '/api/users',
            json={
                'user_role_id': cls.user_role_id,
                'phone_number': '13800138000',
                'email': 'user@example.com',
                'full_name': '测试用户',
                'password': 'Test1234!'
            },
            headers=cls.headers
        )
        cls.user_id = user_response.json['data']['id']

    def cleanup_devices(self):
        """删除所有设备"""
        response = self.client.get(
            '/api/devices',
            headers=self.headers
        )
        devices_dict = response.json['data']
        
        for device in devices_dict.values():
            device_uuid = device['uuid']
            response = self.client.delete(
                f'/api/devices/{device_uuid}',
                headers=self.headers
            )
            self.assertEqual(response.status_code, 200)

    def setUp(self):
        """为每个测试创建新会话和服务实例"""
        self.session = get_db_session()
        # 确保测试前表是空的
        self.cleanup_devices()

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        self.session.close()
    
    def test_create_device_success(self):
        """测试成功注册设备"""
        response = self.client.post(
            '/api/devices',
            json={
                'user_id': self.user_id,
                'device_type': 'smart_watch',
                'mac_address': '00:1A:2B:3C:4D:5E'
            },
            headers=self.headers
        )
        self.assertEqual(response.status_code, 201)
    
    def test_get_device_success(self):
        """测试成功获取设备详情"""
        # 先注册设备
        create_response = self.client.post(
            '/api/devices',
            json={
                'user_id': self.user_id,
                'device_type': 'smart_watch',
                'mac_address': '00:1A:2B:3C:4D:5E'
            },
            headers=self.headers
        )
        self.assertEqual(create_response.status_code, 201)
        
        device_uuid = create_response.json['data']['uuid']
        response = self.client.get(
            f'/api/devices/{device_uuid}',
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['data']['user_id'], self.user_id)
    
    def test_get_device_not_found(self):
        """测试获取不存在的设备"""
        response = self.client.get(
            '/api/devices/non-existent-uuid',
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 404)
        self.assertIn("未找到", response.json['message'])
    
    def test_update_device_success(self):
        """测试成功更新设备信息"""
        # 先注册设备
        create_response = self.client.post(
            '/api/devices',
            json={
                'user_id': self.user_id,
                'device_type': 'smart_watch',
                'mac_address': '00:1A:2B:3C:4D:5E'
            },
            headers=self.headers
        )
        self.assertEqual(create_response.status_code, 201)
        
        device_uuid = create_response.json['data']['uuid']
        
        # 更新设备信息
        response = self.client.put(
            f'/api/devices/{device_uuid}',
            json={
                'device_type': 'health_monitor',
                'is_active': False
            },
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['data']['device_type'], 'health_monitor')
        
        # 验证数据库
        get_response = self.client.get(
            f'/api/devices/{device_uuid}',
            headers=self.headers
        )
        self.assertFalse(get_response.json['data']['is_active'])
    
    def test_delete_device_success(self):
        """测试成功删除设备"""
        # 先注册设备
        create_response = self.client.post(
            '/api/devices',
            json={
                'user_id': self.user_id,
                'device_type': 'smart_watch',
                'mac_address': '00:1A:2B:3C:4D:5E'
            },
            headers=self.headers
        )
        self.assertEqual(create_response.status_code, 201)
        
        device_uuid = create_response.json['data']['uuid']
        
        # 删除设备
        response = self.client.delete(
            f'/api/devices/{device_uuid}',
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertIn("删除成功", response.json['message'])
        
        # 验证数据库
        get_response = self.client.get(
            f'/api/devices/{device_uuid}',
            headers=self.headers
        )
        self.assertEqual(get_response.status_code, 404)
        self.assertIn("未找到", get_response.json['message'])
    
    def test_get_all_devices_success(self):
        """测试成功获取所有设备"""
        # 注册两个设备
        self.client.post(
            '/api/devices',
            json={
                'user_id': self.user_id,
                'device_type': 'smart_watch',
                'mac_address': '00:1A:2B:3C:4D:5E'
            },
            headers=self.headers
        )
        self.client.post(
            '/api/devices',
            json={
                'user_id': self.user_id,
                'device_type': 'health_monitor',
                'mac_address': '00:1A:2B:3C:4D:5F'
            },
            headers=self.headers
        )
        
        response = self.client.get(
            '/api/devices',
            headers=self.headers
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json['data']), 2)

if __name__ == '__main__':
    unittest.main()
