import unittest
from app import create_app
from app.db import init_db, get_db_session, drop_db
from app.services.user_role_service import UserRoleService
from app.schemas.user_role_schema import UserRoleCreateRequest
from flask_jwt_extended import create_access_token

class TestUserRoleRoutesRealDB(unittest.TestCase):
    """使用真实数据库测试用户角色路由"""
    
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
        from flask_jwt_extended import create_access_token
        cls.token = create_access_token(identity='test_user')
        
        # 创建所有依赖项
        cls.create_dependencies(cls.db_session)
    
    @classmethod
    def tearDownClass(cls):
        """清理测试数据库"""
        cls.db_session.close()
        drop_db(cls.app)
        cls.app_context.pop()
        
    @classmethod
    def create_dependencies(cls, session):
        """创建所有测试依赖项"""
        pass

    def cleanup_roles(self):
        """使用 UserRoleService 删除所有角色"""
        response = self.service.get_all_roles()
        if response is not None:
            roles_response, _ = response
            roles_dict = roles_response.json['data']
            for role in roles_dict.values():
                self.service.delete_role(role['uuid'])


    def setUp(self):
        """为每个测试创建新会话和服务实例"""
        self.session = get_db_session()
        self.service = UserRoleService(self.session)
        # 确保测试前表是空的
        self.cleanup_roles()

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        self.session.close()
    
    def get_auth_headers(self):
        """获取认证头"""
        return {
            'Authorization': f'Bearer {self.token}'
        }
    
    def test_create_role_success(self):
        """测试成功创建角色"""
        response = self.client.post(
            '/api/user_roles',
            json={'role_name': 'customer'},
            headers=self.get_auth_headers()
        )
        self.assertEqual(response.status_code, 201)
    
    def test_get_role_success(self):
        """测试成功获取角色"""
        response = self.client.post(
            '/api/user_roles',
            json={'role_name': 'customer'},
            headers=self.get_auth_headers()
        )
        self.assertEqual(response.status_code, 201)
        
        role_uuid = response.json['data']['uuid']
        response = self.client.get(
            f'/api/user_roles/{role_uuid}',
            headers=self.get_auth_headers()
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['data']['role_name'], 'customer')
    
    def test_get_role_not_found(self):
        """测试获取不存在的角色"""
        response = self.client.get(
            '/api/user_roles/non-existent-uuid',
            headers=self.get_auth_headers()
        )
        
        self.assertEqual(response.status_code, 404)
        self.assertIn("未找到", response.json['message'])
    
    def test_update_role_success(self):
        """测试成功更新角色"""
        response = self.client.post(
            '/api/user_roles',
            json={'role_name': 'customer'},
            headers=self.get_auth_headers()
        )
        self.assertEqual(response.status_code, 201)
        
        role_uuid = response.json['data']['uuid']
        
        response = self.client.put(
            f'/api/user_roles/{role_uuid}',
            json={'role_name': 'companion'},
            headers=self.get_auth_headers()
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['data']['role_name'], 'companion')
        
        # 验证数据库
        get_response = self.client.get(
            f'/api/user_roles/{role_uuid}',
            headers=self.get_auth_headers()
        )
        self.assertEqual(get_response.json['data']['role_name'], 'companion')
    
    def test_delete_role_success(self):
        """测试成功删除角色"""
        response = self.client.post(
            '/api/user_roles',
            json={'role_name': 'customer'},
            headers=self.get_auth_headers()
        )
        self.assertEqual(response.status_code, 201)
        
        role_uuid = response.json['data']['uuid']
        
        response = self.client.delete(
            f'/api/user_roles/{role_uuid}',
            headers=self.get_auth_headers()
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertIn("删除成功", response.json['message'])
        
        # 验证数据库
        get_response = self.client.get(
            f'/api/user_roles/{role_uuid}',
            headers=self.get_auth_headers()
        )
        self.assertEqual(get_response.status_code, 404)
        self.assertIn("未找到", get_response.json['message'])
        
    def test_get_all_roles_success(self):
        """测试成功获取所有角色"""
        response = self.client.post(
            '/api/user_roles',
            json={'role_name': 'customer'},
            headers=self.get_auth_headers()
        )
        self.assertEqual(response.status_code, 201)
        
        response = self.client.post(
            '/api/user_roles',
            json={'role_name': 'admin'},
            headers=self.get_auth_headers()
        )
        self.assertEqual(response.status_code, 201)
        
        response = self.client.get(
            '/api/user_roles',
            headers=self.get_auth_headers()
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json['data']), 2)
        self.assertEqual(response.json['data']['0']['role_name'], 'customer')
        self.assertEqual(response.json['data']['1']['role_name'], 'admin')

if __name__ == '__main__':
    unittest.main()
