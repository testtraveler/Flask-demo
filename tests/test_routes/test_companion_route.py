import unittest
from app import create_app
from app.db import init_db, get_db_session, drop_db
from flask_jwt_extended import create_access_token

class TestCompanionRoutesRealDB(unittest.TestCase):
    """使用真实数据库测试陪伴者路由"""
    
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
        # 先创建用户角色
        role_response = cls.client.post(
            '/api/user_roles',
            json={'role_name': 'companion'},
            headers=cls.headers
        )
        cls.user_role_id = role_response.json['data']['id']
        assert role_response.status_code == 201
        
        # 创建用户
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
        assert user_response.status_code == 201
        
        # 创建证书
        cert_response = cls.client.post(
            '/api/certifications',
            json={
                'name': '测试证书',
                'description': '测试用证书'
            },
            headers=cls.headers
        )
        cls.cert_id = cert_response.json['data']['id']
        assert cert_response.status_code == 201

    def cleanup_companions(self):
        """删除所有陪伴者"""
        response = self.client.get(
            '/api/companions',
            headers=self.headers
        )
        companions_dict = response.json['data']
        
        for companion in companions_dict.values():
            companion_uuid = companion['uuid']
            response = self.client.delete(
                f'/api/companions/{companion_uuid}',
                headers=self.headers
            )
            self.assertEqual(response.status_code, 200)

    def setUp(self):
        """为每个测试创建新会话和服务实例"""
        self.session = get_db_session()
        # 确保测试前表是空的
        self.cleanup_companions()

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        self.session.close()
    
    def test_create_companion_success(self):
        """测试成功创建陪伴者"""
        response = self.client.post(
            '/api/companions',
            json={
                'user_id': self.user_id,
                'certification_id': self.cert_id
            },
            headers=self.headers
        )
        self.assertEqual(response.status_code, 201)
    
    def test_get_companion_success(self):
        """测试成功获取陪伴者"""
        # 先创建陪伴者
        create_response = self.client.post(
            '/api/companions',
            json={
                'user_id': self.user_id,
                'certification_id': self.cert_id
            },
            headers=self.headers
        )
        self.assertEqual(create_response.status_code, 201)
        
        companion_uuid = create_response.json['data']['uuid']
        response = self.client.get(
            f'/api/companions/{companion_uuid}',
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['data']['certification_id'], self.cert_id)
    
    def test_get_companion_not_found(self):
        """测试获取不存在的陪伴者"""
        response = self.client.get(
            '/api/companions/non-existent-uuid',
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 404)
        self.assertIn("未找到", response.json['message'])
    
    def test_update_companion_success(self):
        """测试成功更新陪伴者"""
        # 先创建陪伴者
        create_response = self.client.post(
            '/api/companions',
            json={
                'user_id': self.user_id,
                'certification_id': self.cert_id
            },
            headers=self.headers
        )
        self.assertEqual(create_response.status_code, 201)
        
        companion_uuid = create_response.json['data']['uuid']
        
        # 创建新证书
        new_cert_response = self.client.post(
            '/api/certifications',
            json={
                'name': '新测试证书',
                'description': '更新用证书'
            },
            headers=self.headers
        )
        new_cert_id = new_cert_response.json['data']['id']
        
        # 更新陪伴者
        response = self.client.put(
            f'/api/companions/{companion_uuid}',
            json={
                'certification_id': new_cert_id
            },
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['data']['certification_id'], new_cert_id)
        
        # 验证数据库
        get_response = self.client.get(
            f'/api/companions/{companion_uuid}',
            headers=self.headers
        )
        self.assertEqual(get_response.json['data']['certification_id'], new_cert_id)
    
    def test_delete_companion_success(self):
        """测试成功删除陪伴者"""
        # 先创建陪伴者
        create_response = self.client.post(
            '/api/companions',
            json={
                'user_id': self.user_id,
                'certification_id': self.cert_id
            },
            headers=self.headers
        )
        self.assertEqual(create_response.status_code, 201)
        
        companion_uuid = create_response.json['data']['uuid']
        
        # 删除陪伴者
        response = self.client.delete(
            f'/api/companions/{companion_uuid}',
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertIn("删除成功", response.json['message'])
        
        # 验证数据库
        get_response = self.client.get(
            f'/api/companions/{companion_uuid}',
            headers=self.headers
        )
        self.assertEqual(get_response.status_code, 404)
        self.assertIn("未找到", get_response.json['message'])
    
    def test_get_all_companions_success(self):
        """测试成功获取所有陪伴者"""
        
        user_response = self.client.post(
            '/api/users',
            json={
                'user_role_id': self.user_role_id,
                'phone_number': '13800138002',
                'email': 'user2@example.com',
                'full_name': '测试用户34',
                'password': 'Test1234!'
            },
            headers=self.headers
        )
        user_id = user_response.json['data']['id']
        
        cert_response = self.client.post(
            '/api/certifications',
            json={
                'name': '测试证书2',
                'description': '测试用证书2'
            },
            headers=self.headers
        )
        cert_id = cert_response.json['data']['id']
        
        # 创建两个陪伴者
        create_response = self.client.post(
            '/api/companions',
            json={
                'user_id': self.user_id,
                'certification_id': self.cert_id
            },
            headers=self.headers
        )
        self.assertEqual(create_response.status_code, 201)
        
        create_response = self.client.post(
            '/api/companions',
            json={
                'user_id': user_id,
                'certification_id': cert_id
            },
            headers=self.headers
        )
        self.assertEqual(create_response.status_code, 201)
        
        response = self.client.get(
            '/api/companions',
            headers=self.headers
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json['data']), 2)

if __name__ == '__main__':
    unittest.main()
