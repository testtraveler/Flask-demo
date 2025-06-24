import unittest
from datetime import datetime
from app import create_app
from app.db import init_db, get_db_session, drop_db
from flask_jwt_extended import create_access_token

class TestHealthMetricRoutesRealDB(unittest.TestCase):
    """使用真实数据库测试健康指标路由"""
    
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
        
        # 3. 创建设备
        device_response = cls.client.post(
            '/api/devices',
            json={
                'user_id': cls.user_id,
                'device_type': 'smart_watch',
                'mac_address': '00:1A:2B:3C:4D:5E'
            },
            headers=cls.headers
        )
        cls.device_id = device_response.json['data']['id']

    def cleanup_health_metrics(self):
        """删除所有健康指标记录"""
        response = self.client.get(
            '/api/health_metrics',
            headers=self.headers
        )
        metrics_dict = response.json['data']
        
        for metric in metrics_dict.values():
            metric_uuid = metric['uuid']
            response = self.client.delete(
                f'/api/health_metrics/{metric_uuid}',
                headers=self.headers
            )
            self.assertEqual(response.status_code, 200)

    def setUp(self):
        """为每个测试创建新会话和服务实例"""
        self.session = get_db_session()
        # 确保测试前表是空的
        self.cleanup_health_metrics()

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        self.session.close()
    
    def test_create_health_metric_success(self):
        """测试成功创建健康指标记录"""
        response = self.client.post(
            '/api/health_metrics',
            json={
                'user_id': self.user_id,
                'device_id': self.device_id,
                'heart_rate': 72,
                'systolic_pressure': 120,
                'diastolic_pressure': 80,
                'fall_detected': False
            },
            headers=self.headers
        )
        self.assertEqual(response.status_code, 201)
    
    def test_get_health_metric_success(self):
        """测试成功获取健康指标详情"""
        # 先创建健康指标记录
        create_response = self.client.post(
            '/api/health_metrics',
            json={
                'user_id': self.user_id,
                'device_id': self.device_id,
                'heart_rate': 72,
                'systolic_pressure': 120,
                'diastolic_pressure': 80,
                'fall_detected': False
            },
            headers=self.headers
        )
        self.assertEqual(create_response.status_code, 201)
        
        metric_uuid = create_response.json['data']['uuid']
        response = self.client.get(
            f'/api/health_metrics/{metric_uuid}',
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['data']['user_id'], self.user_id)
    
    def test_get_health_metric_not_found(self):
        """测试获取不存在的健康指标"""
        response = self.client.get(
            '/api/health_metrics/non-existent-uuid',
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 404)
        self.assertIn("未找到", response.json['message'])
    
    def test_update_health_metric_success(self):
        """测试成功更新健康指标信息"""
        # 先创建健康指标记录
        create_response = self.client.post(
            '/api/health_metrics',
            json={
                'user_id': self.user_id,
                'device_id': self.device_id,
                'heart_rate': 72,
                'systolic_pressure': 120,
                'diastolic_pressure': 80,
                'fall_detected': False
            },
            headers=self.headers
        )
        self.assertEqual(create_response.status_code, 201)
        
        metric_uuid = create_response.json['data']['uuid']
        
        # 更新健康指标信息
        response = self.client.put(
            f'/api/health_metrics/{metric_uuid}',
            json={
                'heart_rate': 75,
                'systolic_pressure': 125,
                'diastolic_pressure': 85,
                'fall_detected': True
            },
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['data']['heart_rate'], 75)
        
        # 验证数据库
        get_response = self.client.get(
            f'/api/health_metrics/{metric_uuid}',
            headers=self.headers
        )
        self.assertTrue(get_response.json['data']['fall_detected'])
    
    def test_delete_health_metric_success(self):
        """测试成功删除健康指标记录"""
        # 先创建健康指标记录
        create_response = self.client.post(
            '/api/health_metrics',
            json={
                'user_id': self.user_id,
                'device_id': self.device_id,
                'heart_rate': 72,
                'systolic_pressure': 120,
                'diastolic_pressure': 80,
                'fall_detected': False
            },
            headers=self.headers
        )
        self.assertEqual(create_response.status_code, 201)
        
        metric_uuid = create_response.json['data']['uuid']
        
        # 删除健康指标记录
        response = self.client.delete(
            f'/api/health_metrics/{metric_uuid}',
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertIn("删除成功", response.json['message'])
        
        # 验证数据库
        get_response = self.client.get(
            f'/api/health_metrics/{metric_uuid}',
            headers=self.headers
        )
        self.assertEqual(get_response.status_code, 404)
        self.assertIn("未找到", get_response.json['message'])
    
    def test_get_all_health_metrics_success(self):
        """测试成功获取所有健康指标记录"""
        # 创建两个健康指标记录
        self.client.post(
            '/api/health_metrics',
            json={
                'user_id': self.user_id,
                'device_id': self.device_id,
                'heart_rate': 72,
                'systolic_pressure': 120,
                'diastolic_pressure': 80,
                'fall_detected': False
            },
            headers=self.headers
        )
        self.client.post(
            '/api/health_metrics',
            json={
                'user_id': self.user_id,
                'device_id': self.device_id,
                'heart_rate': 75,
                'systolic_pressure': 125,
                'diastolic_pressure': 85,
                'fall_detected': True
            },
            headers=self.headers
        )
        
        response = self.client.get(
            '/api/health_metrics',
            headers=self.headers
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json['data']), 2)

if __name__ == '__main__':
    unittest.main()
