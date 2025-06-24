import unittest
from datetime import datetime, timedelta
from app import create_app
from app.db import init_db, get_db_session, drop_db
from flask_jwt_extended import create_access_token

class TestAlertRoutesRealDB(unittest.TestCase):
    """使用真实数据库测试警报路由"""
    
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
            json={'role_name': 'customer'},
            headers=cls.headers
        )
        cls.user_role_id = role_response.json['data']['id']
        
        role_response = cls.client.post(
            '/api/user_roles',
            json={'role_name': 'companion'},
            headers=cls.headers
        )
        cls.companion_role_id = role_response.json['data']['id']
        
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
        
        # 3. 创建陪伴者用户
        companion_user_response = cls.client.post(
            '/api/users',
            json={
                'user_role_id': cls.companion_role_id,
                'phone_number': '13800138001',
                'email': 'companion@example.com',
                'full_name': '测试陪伴者',
                'password': 'Test1234!'
            },
            headers=cls.headers
        )
        cls.companion_user_id = companion_user_response.json['data']['id']
        
        # 4. 创建证书
        cert_response = cls.client.post(
            '/api/certifications',
            json={
                'name': '测试证书',
                'description': '测试用证书'
            },
            headers=cls.headers
        )
        cls.cert_id = cert_response.json['data']['id']
        
        # 5. 创建陪伴者
        companion_response = cls.client.post(
            '/api/companions',
            json={
                'user_id': cls.companion_user_id,
                'certification_id': cls.cert_id,
            },
            headers=cls.headers
        )
        cls.companion_id = companion_response.json['data']['id']
        
        # 6. 创建服务类型
        service_type_response = cls.client.post(
            '/api/service_types',
            json={
                'name': '日常陪伴',
                'description': '提供日常陪伴、聊天、散步等服务'
            },
            headers=cls.headers
        )
        cls.service_type_id = service_type_response.json['data']['id']
        
        # 7. 创建订单状态
        order_status_response = cls.client.post(
            '/api/order_statuses',
            json={
                'status': 'pending'
            },
            headers=cls.headers
        )
        cls.order_status_id = order_status_response.json['data']['id']
        
        # 8. 创建服务订单
        order_response = cls.client.post(
            '/api/service_orders',
            json={
                'customer_id': cls.user_id,
                'companion_id': cls.companion_id,
                'service_type_id': cls.service_type_id,
                'order_status_id': cls.order_status_id,
                'scheduled_time': (datetime.now() + timedelta(hours=2)).isoformat(),
                'duration_minutes': 60,
                'address': '测试地址'
            },
            headers=cls.headers
        )
        cls.order_id = order_response.json['data']['id']

    def cleanup_alerts(self):
        """删除所有警报记录"""
        response = self.client.get(
            '/api/alerts',
            headers=self.headers
        )
        alerts_dict = response.json['data']
        
        for alert in alerts_dict.values():
            alert_uuid = alert['uuid']
            response = self.client.delete(
                f'/api/alerts/{alert_uuid}',
                headers=self.headers
            )
            self.assertEqual(response.status_code, 200)

    def setUp(self):
        """为每个测试创建新会话和服务实例"""
        self.session = get_db_session()
        # 确保测试前表是空的
        self.cleanup_alerts()

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        self.session.close()
    
    def test_create_alert_success(self):
        """测试成功创建警报记录"""
        response = self.client.post(
            '/api/alerts',
            json={
                'user_id': self.user_id,
                'service_order_id': self.order_id,
                'alert_type': 'System',
                'message': '系统检测到异常行为',
                'severity': 'High'
            },
            headers=self.headers
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json['data']['alert_type'], 'System')
    
    def test_get_alert_success(self):
        """测试成功获取警报详情"""
        # 先创建警报记录
        create_response = self.client.post(
            '/api/alerts',
            json={
                'user_id': self.user_id,
                'service_order_id': self.order_id,
                'alert_type': 'System',
                'message': '系统检测到异常行为',
                'severity': 'High'
            },
            headers=self.headers
        )
        self.assertEqual(create_response.status_code, 201)
        
        alert_uuid = create_response.json['data']['uuid']
        response = self.client.get(
            f'/api/alerts/{alert_uuid}',
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['data']['user_id'], self.user_id)
        self.assertEqual(response.json['data']['service_order_id'], self.order_id)
    
    def test_get_alert_not_found(self):
        """测试获取不存在的警报"""
        response = self.client.get(
            '/api/alerts/non-existent-uuid',
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 404)
        self.assertIn("未找到", response.json['message'])
    
    def test_update_alert_success(self):
        """测试成功更新警报信息"""
        # 先创建警报记录
        create_response = self.client.post(
            '/api/alerts',
            json={
                'user_id': self.user_id,
                'service_order_id': self.order_id,
                'alert_type': 'System',
                'message': '系统检测到异常行为',
                'severity': 'High'
            },
            headers=self.headers
        )
        self.assertEqual(create_response.status_code, 201)
        
        alert_uuid = create_response.json['data']['uuid']
        
        # 更新警报信息
        response = self.client.put(
            f'/api/alerts/{alert_uuid}',
            json={
                'message': '已解决异常行为',
                'severity': 'Low',
                'resolved_at': datetime.now().isoformat()
            },
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['data']['severity'], 'Low')
        self.assertIsNotNone(response.json['data']['resolved_at'])
        
        # 验证数据库
        get_response = self.client.get(
            f'/api/alerts/{alert_uuid}',
            headers=self.headers
        )
        self.assertEqual(get_response.json['data']['message'], '已解决异常行为')
    
    def test_delete_alert_success(self):
        """测试成功删除警报记录"""
        # 先创建警报记录
        create_response = self.client.post(
            '/api/alerts',
            json={
                'user_id': self.user_id,
                'service_order_id': self.order_id,
                'alert_type': 'System',
                'message': '系统检测到异常行为',
                'severity': 'High'
            },
            headers=self.headers
        )
        self.assertEqual(create_response.status_code, 201)
        
        alert_uuid = create_response.json['data']['uuid']
        
        # 删除警报记录
        response = self.client.delete(
            f'/api/alerts/{alert_uuid}',
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertIn("删除成功", response.json['message'])
        
        # 验证数据库
        get_response = self.client.get(
            f'/api/alerts/{alert_uuid}',
            headers=self.headers
        )
        self.assertEqual(get_response.status_code, 404)
        self.assertIn("未找到", get_response.json['message'])
    
    def test_get_all_alerts_success(self):
        """测试成功获取所有警报记录"""
        # 创建两个警报记录
        self.client.post(
            '/api/alerts',
            json={
                'user_id': self.user_id,
                'service_order_id': self.order_id,
                'alert_type': 'System',
                'message': '警报1',
                'severity': 'High'
            },
            headers=self.headers
        )
        self.client.post(
            '/api/alerts',
            json={
                'user_id': self.user_id,
                'service_order_id': self.order_id,
                'alert_type': 'Service',
                'message': '警报2',
                'severity': 'Medium'
            },
            headers=self.headers
        )
        
        response = self.client.get(
            '/api/alerts',
            headers=self.headers
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json['data']), 2)

if __name__ == '__main__':
    unittest.main()
