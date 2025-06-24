import unittest
from app import create_app
from app.db import init_db, get_db_session, drop_db
from flask_jwt_extended import create_access_token

class TestOrderStatusRoutesRealDB(unittest.TestCase):
    """使用真实数据库测试订单状态路由"""
    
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
    
    @classmethod
    def tearDownClass(cls):
        """清理测试数据库"""
        cls.db_session.close()
        drop_db(cls.app)
        cls.app_context.pop()

    def cleanup_order_statuses(self):
        """删除所有订单状态"""
        response = self.client.get(
            '/api/order_statuses',
            headers=self.headers
        )
        statuses_dict = response.json['data']
        
        for status in statuses_dict.values():
            status_uuid = status['uuid']
            response = self.client.delete(
                f'/api/order_statuses/{status_uuid}',
                headers=self.headers
            )
            self.assertEqual(response.status_code, 200)

    def setUp(self):
        """为每个测试创建新会话和服务实例"""
        self.session = get_db_session()
        # 确保测试前表是空的
        self.cleanup_order_statuses()

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        self.session.close()
    
    def test_create_order_status_success(self):
        """测试成功创建订单状态"""
        response = self.client.post(
            '/api/order_statuses',
            json={
                'status': 'pending'
            },
            headers=self.headers
        )
        self.assertEqual(response.status_code, 201)
    
    def test_get_order_status_success(self):
        """测试成功获取订单状态"""
        # 先创建订单状态
        create_response = self.client.post(
            '/api/order_statuses',
            json={
                'status': 'completed'
            },
            headers=self.headers
        )
        self.assertEqual(create_response.status_code, 201)
        
        status_uuid = create_response.json['data']['uuid']
        response = self.client.get(
            f'/api/order_statuses/{status_uuid}',
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['data']['status'], 'completed')
    
    def test_get_order_status_not_found(self):
        """测试获取不存在的订单状态"""
        response = self.client.get(
            '/api/order_statuses/non-existent-uuid',
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 404)
        self.assertIn("未找到", response.json['message'])
    
    def test_update_order_status_success(self):
        """测试成功更新订单状态"""
        # 先创建订单状态
        create_response = self.client.post(
            '/api/order_statuses',
            json={
                'status': 'pending'
            },
            headers=self.headers
        )
        self.assertEqual(create_response.status_code, 201)
        
        status_uuid = create_response.json['data']['uuid']
        
        # 更新订单状态
        response = self.client.put(
            f'/api/order_statuses/{status_uuid}',
            json={
                'status': 'completed'
            },
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['data']['status'], 'completed')
        
        # 验证数据库
        get_response = self.client.get(
            f'/api/order_statuses/{status_uuid}',
            headers=self.headers
        )
        self.assertEqual(get_response.json['data']['status'], 'completed')
    
    def test_delete_order_status_success(self):
        """测试成功删除订单状态"""
        # 先创建订单状态
        create_response = self.client.post(
            '/api/order_statuses',
            json={
                'status': 'pending'
            },
            headers=self.headers
        )
        self.assertEqual(create_response.status_code, 201)
        
        status_uuid = create_response.json['data']['uuid']
        
        # 删除订单状态
        response = self.client.delete(
            f'/api/order_statuses/{status_uuid}',
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertIn("删除成功", response.json['message'])
        
        # 验证数据库
        get_response = self.client.get(
            f'/api/order_statuses/{status_uuid}',
            headers=self.headers
        )
        self.assertEqual(get_response.status_code, 404)
        self.assertIn("未找到", get_response.json['message'])
    
    def test_get_all_order_statuses_success(self):
        """测试成功获取所有订单状态"""
        # 创建两个订单状态
        self.client.post(
            '/api/order_statuses',
            json={
                'status': 'pending'
            },
            headers=self.headers
        )
        self.client.post(
            '/api/order_statuses',
            json={
                'status': 'completed'
            },
            headers=self.headers
        )
        
        response = self.client.get(
            '/api/order_statuses',
            headers=self.headers
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json['data']), 2)

if __name__ == '__main__':
    unittest.main()
