import unittest
from app import create_app
from app.db import init_db, get_db_session, drop_db
from flask_jwt_extended import create_access_token

class TestUserRoutesRealDB(unittest.TestCase):
    """使用真实数据库测试用户路由"""
    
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
        response = cls.client.post(
            '/api/user_roles',
            json={'role_name': 'admin'},
            headers=cls.headers
        )
        cls.user_role_id = response.json['data']['id']
        assert response.status_code == 201

    def cleanup_users(self):
        """删除所有用户"""
        response = self.client.get(
            '/api/users',
            headers=self.headers
        )
        users_dict = response.json['data']
        
        for user in users_dict.values():
            user_uuid = user['uuid']
            response = self.client.delete(
                f'/api/users/{user_uuid}',
                headers=self.headers
            )
            assert response.status_code == 200
            self.assertEqual(response.status_code, 200)

    def setUp(self):
        """为每个测试创建新会话和服务实例"""
        self.session = get_db_session()
        # 确保测试前表是空的
        self.cleanup_users()

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        self.session.close()
    
    
    def test_create_user_success(self):
        """测试成功创建用户"""
        response = self.client.post(
            '/api/users',
            json={
                'user_role_id': self.user_role_id,
                'phone_number': '13800138000',
                'email': 'test@example.com',
                'full_name': '测试用户',
                'password': 'Test1234!'
            },
            headers=self.headers
        )
        self.assertEqual(response.status_code, 201)
    
    def test_get_user_success(self):
        """测试成功获取用户"""
        # 先创建用户
        create_response = self.client.post(
            '/api/users',
            json={
                'user_role_id': self.user_role_id,
                'phone_number': '13800138001',
                'email': 'test1@example.com',
                'full_name': '测试用户1',
                'password': 'Test1234!'
            },
            headers=self.headers
        )
        self.assertEqual(create_response.status_code, 201)
        
        user_uuid = create_response.json['data']['uuid']
        response = self.client.get(
            f'/api/users/{user_uuid}',
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['data']['full_name'], '测试用户1')
    
    def test_get_user_not_found(self):
        """测试获取不存在的用户"""
        response = self.client.get(
            '/api/users/non-existent-uuid',
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 404)
        self.assertIn("未找到", response.json['message'])
    
    def test_update_user_success(self):
        """测试成功更新用户"""
        # 先创建用户
        create_response = self.client.post(
            '/api/users',
            json={
                'user_role_id': self.user_role_id,
                'phone_number': '13800138002',
                'email': 'test2@example.com',
                'full_name': '测试用户2',
                'password': 'Test1234!'
            },
            headers=self.headers
        )
        self.assertEqual(create_response.status_code, 201)
        
        user_uuid = create_response.json['data']['uuid']
        
        # 更新用户
        response = self.client.put(
            f'/api/users/{user_uuid}',
            json={
                'full_name': '更新后的用户',
                'email': 'updated@example.com'
            },
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['data']['full_name'], '更新后的用户')
        
        # 验证数据库
        get_response = self.client.get(
            f'/api/users/{user_uuid}',
            headers=self.headers
        )
        self.assertEqual(get_response.json['data']['email'], 'updated@example.com')
    
    def test_delete_user_success(self):
        """测试成功删除用户"""
        # 先创建用户
        create_response = self.client.post(
            '/api/users',
            json={
                'user_role_id': self.user_role_id,
                'phone_number': '13800138003',
                'email': 'test3@example.com',
                'full_name': '测试用户3',
                'password': 'Test1234!'
            },
            headers=self.headers
        )
        self.assertEqual(create_response.status_code, 201)
        
        user_uuid = create_response.json['data']['uuid']
        
        # 删除用户
        response = self.client.delete(
            f'/api/users/{user_uuid}',
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertIn("删除成功", response.json['message'])
        
        # 验证数据库
        get_response = self.client.get(
            f'/api/users/{user_uuid}',
            headers=self.headers
        )
        self.assertEqual(get_response.status_code, 404)
        self.assertIn("未找到", get_response.json['message'])
    
    def test_get_all_users_success(self):
        """测试成功获取所有用户"""
        # 创建两个用户
        self.client.post(
            '/api/users',
            json={
                'user_role_id': self.user_role_id,
                'phone_number': '13800138004',
                'email': 'test4@example.com',
                'full_name': '测试用户4',
                'password': 'Test1234!'
            },
            headers=self.headers
        )
        self.client.post(
            '/api/users',
            json={
                'user_role_id': self.user_role_id,
                'phone_number': '13800138005',
                'email': 'test5@example.com',
                'full_name': '测试用户5',
                'password': 'Test1234!'
            },
            headers=self.headers
        )
        
        response = self.client.get(
            '/api/users',
            headers=self.headers
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json['data']), 2)
    
    def test_reset_password_success(self):
        """测试成功重置密码"""
        # 先创建用户
        create_response = self.client.post(
            '/api/users',
            json={
                'user_role_id': self.user_role_id,
                'phone_number': '13800138006',
                'email': 'test6@example.com',
                'full_name': '测试用户6',
                'password': 'Test1234!'
            },
            headers=self.headers
        )
        self.assertEqual(create_response.status_code, 201)
        
        user_uuid = create_response.json['data']['uuid']
        
        # 重置密码
        response = self.client.put(
            f'/api/users/{user_uuid}/password',
            json={
                'current_password': 'Test1234!',
                'new_password': 'NewPassword123!'
            },
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertIn("重置成功", response.json['message'])

if __name__ == '__main__':
    unittest.main()
