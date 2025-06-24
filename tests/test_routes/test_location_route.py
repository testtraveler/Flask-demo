import unittest
from datetime import datetime, timedelta
from app import create_app
from app.db import init_db, get_db_session, drop_db
from flask_jwt_extended import create_access_token

class TestLocationRoutesRealDB(unittest.TestCase):
    """使用真实数据库测试位置路由"""
    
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
        
        role_response = cls.client.post(
            '/api/user_roles',
            json={'role_name': 'customer'},
            headers=cls.headers
        )
        cls.user_role_id2 = role_response.json['data']['id']
        
        role_response = cls.client.post(
            '/api/user_roles',
            json={'role_name': 'companion'},
            headers=cls.headers
        )
        cls.user_role_id3 = role_response.json['data']['id']
        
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
        cls.admin_id = user_response.json['data']['id']
        
        
        user_response = cls.client.post(
            '/api/users',
            json={
                'user_role_id': cls.user_role_id2,
                'phone_number': '13800138001',
                'email': 'user1@example.com',
                'full_name': '测试用户',
                'password': 'Test1234!'
            },
            headers=cls.headers
        )
        cls.customer_id = user_response.json['data']['id']
        
        
        user_response = cls.client.post(
            '/api/users',
            json={
                'user_role_id': cls.user_role_id3,
                'phone_number': '13800138002',
                'email': 'user2@example.com',
                'full_name': '测试用户2',
                'password': 'Test1234!'
            },
            headers=cls.headers
        )
        cls.companion_id = user_response.json['data']['id']
        
        
        user_response = cls.client.post(
            '/api/users',
            json={
                'user_role_id': cls.user_role_id3,
                'phone_number': '13800138003',
                'email': 'user3@example.com',
                'full_name': '测试用户2',
                'password': 'Test1234!'
            },
            headers=cls.headers
        )
        cls.companion_id2 = user_response.json['data']['id']
                
        
        # 3. 创建认证信息
        cert_response = cls.client.post(
            '/api/certifications',
            json={
                'name': '基础护理认证',
                'description': '具备基础护理技能的认证'
            },
            headers=cls.headers
        )
        cls.cert_id = cert_response.json['data']['id']
        
        cert_response = cls.client.post(
            '/api/certifications',
            json={
                'name': '基础医疗认证',
                'description': '具备基础医疗技能的认证'
            },
            headers=cls.headers
        )
        cls.cert_id2 = cert_response.json['data']['id']
        
        # 4. 创建陪伴者
        companion_response = cls.client.post(
            '/api/companions',
            json={
                'user_id': cls.companion_id,
                'certification_id': cls.cert_id
            },
            headers=cls.headers
        )
        cls.companion_id = companion_response.json['data']['id']
        
        companion_response = cls.client.post(
            '/api/companions',
            json={
                'user_id': cls.companion_id2,
                'certification_id': cls.cert_id2
            },
            headers=cls.headers
        )
        cls.companion_id2 = companion_response.json['data']['id']
        
        # 5. 创建服务类型
        service_type_response = cls.client.post(
            '/api/service_types',
            json={
                'name': '日常陪伴',
                'description': '提供日常陪伴、聊天、散步等服务'
            },
            headers=cls.headers
        )
        cls.service_type_id = service_type_response.json['data']['id']
        
        # 6. 创建订单状态
        order_status_response = cls.client.post(
            '/api/order_statuses',
            json={
                'status': 'pending'
            },
            headers=cls.headers
        )
        cls.order_status_id = order_status_response.json['data']['id']
        
        # 7. 创建服务订单
        order_response = cls.client.post(
            '/api/service_orders',
            json={
                'customer_id': cls.customer_id,
                'companion_id': cls.companion_id,
                'service_type_id': cls.service_type_id,
                'order_status_id': cls.order_status_id,
                'scheduled_time': (datetime.now() + timedelta(days=1)).isoformat(),
                'duration_minutes': 60,
                'address': '测试地址'
            },
            headers=cls.headers
        )
        cls.order_id = order_response.json['data']['id']
        

        order_response = cls.client.post(
            '/api/service_orders',
            json={
                'customer_id': cls.customer_id,
                'companion_id': cls.companion_id2,
                'service_type_id': cls.service_type_id,
                'order_status_id': cls.order_status_id,
                'scheduled_time': (datetime.now() + timedelta(days=1)).isoformat(),
                'duration_minutes': 60,
                'address': '测试地址'
            },
            headers=cls.headers
        )
        cls.order_id2 = order_response.json['data']['id']
        

    def cleanup_locations(self):
        """删除所有位置记录"""
        response = self.client.get(
            '/api/locations',
            headers=self.headers
        )
        locations_dict = response.json['data']
        
        for loc in locations_dict.values():
            loc_uuid = loc['uuid']
            response = self.client.delete(
                f'/api/locations/{loc_uuid}',
                headers=self.headers
            )
            self.assertEqual(response.status_code, 200)

    def setUp(self):
        """为每个测试创建新会话和服务实例"""
        self.session = get_db_session()
        # 确保测试前表是空的
        self.cleanup_locations()

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        self.session.close()
    
    def test_create_location_success(self):
        """测试成功创建位置记录"""
        response = self.client.post(
            '/api/locations',
            json={
                'user_id': self.customer_id,
                'order_id': self.order_id,
                'latitude': 39.9042,
                'longitude': 116.4074
            },
            headers=self.headers
        )
        self.assertEqual(response.status_code, 201)
    
    def test_get_location_success(self):
        """测试成功获取位置记录"""
        # 先创建位置记录
        create_response = self.client.post(
            '/api/locations',
            json={
                'user_id': self.customer_id,
                'order_id': self.order_id,
                'latitude': 39.9042,
                'longitude': 116.4074
            },
            headers=self.headers
        )
        self.assertEqual(create_response.status_code, 201)
        
        loc_uuid = create_response.json['data']['uuid']
        response = self.client.get(
            f'/api/locations/{loc_uuid}',
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['data']['user_id'], self.customer_id)
    
    def test_get_location_not_found(self):
        """测试获取不存在的位置记录"""
        response = self.client.get(
            '/api/locations/non-existent-uuid',
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 404)
        self.assertIn("未找到", response.json['message'])
    
    def test_update_location_success(self):
        """测试成功更新位置记录"""
        # 先创建位置记录
        create_response = self.client.post(
            '/api/locations',
            json={
                'user_id': self.customer_id,
                'order_id': self.order_id,
                'latitude': 39.9042,
                'longitude': 116.4074
            },
            headers=self.headers
        )
        self.assertEqual(create_response.status_code, 201)
        
        loc_uuid = create_response.json['data']['uuid']
        
        # 更新位置记录
        response = self.client.put(
            f'/api/locations/{loc_uuid}',
            json={
                'latitude': 39.9130,
                'longitude': 116.3903
            },
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['data']['latitude'], 39.9130)
        
        # 验证数据库
        get_response = self.client.get(
            f'/api/locations/{loc_uuid}',
            headers=self.headers
        )
        self.assertEqual(get_response.json['data']['longitude'], 116.3903)
    
    def test_delete_location_success(self):
        """测试成功删除位置记录"""
        # 先创建位置记录
        create_response = self.client.post(
            '/api/locations',
            json={
                'user_id': self.customer_id,
                'order_id': self.order_id,
                'latitude': 39.9042,
                'longitude': 116.4074
            },
            headers=self.headers
        )
        self.assertEqual(create_response.status_code, 201)
        
        loc_uuid = create_response.json['data']['uuid']
        
        # 删除位置记录
        response = self.client.delete(
            f'/api/locations/{loc_uuid}',
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertIn("删除成功", response.json['message'])
        
        # 验证数据库
        get_response = self.client.get(
            f'/api/locations/{loc_uuid}',
            headers=self.headers
        )
        self.assertEqual(get_response.status_code, 404)
        self.assertIn("未找到", get_response.json['message'])
    
    def test_get_all_locations_success(self):
        """测试成功获取所有位置记录"""
        # 创建两个位置记录
        self.client.post(
            '/api/locations',
            json={
                'user_id': self.customer_id,
                'order_id': self.order_id,
                'latitude': 39.9042,
                'longitude': 116.4074
            },
            headers=self.headers
        )
        self.client.post(
            '/api/locations',
            json={
                'user_id': self.customer_id,
                'order_id': self.order_id2,
                'latitude': 39.9130,
                'longitude': 116.3903
            },
            headers=self.headers
        )
        
        response = self.client.get(
            '/api/locations',
            headers=self.headers
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json['data']), 2)

if __name__ == '__main__':
    unittest.main()
