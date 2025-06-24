import unittest
from app import create_app
from app.db import init_db, get_db_session, drop_db
from flask_jwt_extended import create_access_token

class TestPetRoutesRealDB(unittest.TestCase):
    """使用真实数据库测试宠物路由"""
    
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
            json={'role_name': 'admin'},
            headers=cls.headers
        )
        cls.user_role_id = role_response.json['data']['id']
        assert role_response.status_code == 201
        
        # 创建owner用户
        user_response = cls.client.post(
            '/api/users',
            json={
                'user_role_id': cls.user_role_id,
                'phone_number': '13800138000',
                'email': 'owner@example.com',
                'full_name': '宠物主人',
                'password': 'Test1234!'
            },
            headers=cls.headers
        )
        cls.owner_id = user_response.json['data']['id']
        assert user_response.status_code == 201

    def cleanup_pets(self):
        """删除所有宠物"""
        response = self.client.get(
            '/api/pets',
            headers=self.headers
        )
        pets_dict = response.json['data']
        
        for pet in pets_dict.values():
            pet_uuid = pet['uuid']
            response = self.client.delete(
                f'/api/pets/{pet_uuid}',
                headers=self.headers
            )
            self.assertEqual(response.status_code, 200)

    def setUp(self):
        """为每个测试创建新会话和服务实例"""
        self.session = get_db_session()
        # 确保测试前表是空的
        self.cleanup_pets()

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        self.session.close()
    
    def test_create_pet_success(self):
        """测试成功创建宠物"""
        response = self.client.post(
            '/api/pets',
            json={
                'owner_id': self.owner_id,
                'name': '豆豆',
                'pet_type': 'dog',
                'special_notes': '对花生过敏'
            },
            headers=self.headers
        )
        self.assertEqual(response.status_code, 201)
    
    def test_get_pet_success(self):
        """测试成功获取宠物"""
        # 先创建宠物
        create_response = self.client.post(
            '/api/pets',
            json={
                'owner_id': self.owner_id,
                'name': '毛毛',
                'pet_type': 'cat',
                'special_notes': '对牛奶过敏'
            },
            headers=self.headers
        )
        self.assertEqual(create_response.status_code, 201)
        
        pet_uuid = create_response.json['data']['uuid']
        response = self.client.get(
            f'/api/pets/{pet_uuid}',
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['data']['name'], '毛毛')
    
    def test_get_pet_not_found(self):
        """测试获取不存在的宠物"""
        response = self.client.get(
            '/api/pets/non-existent-uuid',
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 404)
        self.assertIn("未找到", response.json['message'])
    
    def test_update_pet_success(self):
        """测试成功更新宠物"""
        # 先创建宠物
        create_response = self.client.post(
            '/api/pets',
            json={
                'owner_id': self.owner_id,
                'name': '豆豆',
                'pet_type': 'dog',
                'special_notes': '对花生过敏'
            },
            headers=self.headers
        )
        self.assertEqual(create_response.status_code, 201)
        
        pet_uuid = create_response.json['data']['uuid']
        
        # 更新宠物
        response = self.client.put(
            f'/api/pets/{pet_uuid}',
            json={
                'name': '豆豆2号',
                'special_notes': '对花生和牛奶都过敏'
            },
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['data']['name'], '豆豆2号')
        
        # 验证数据库
        get_response = self.client.get(
            f'/api/pets/{pet_uuid}',
            headers=self.headers
        )
        self.assertEqual(get_response.json['data']['special_notes'], '对花生和牛奶都过敏')
    
    def test_delete_pet_success(self):
        """测试成功删除宠物"""
        # 先创建宠物
        create_response = self.client.post(
            '/api/pets',
            json={
                'owner_id': self.owner_id,
                'name': '临时宠物',
                'pet_type': 'other',
                'special_notes': '测试用'
            },
            headers=self.headers
        )
        self.assertEqual(create_response.status_code, 201)
        
        pet_uuid = create_response.json['data']['uuid']
        
        # 删除宠物
        response = self.client.delete(
            f'/api/pets/{pet_uuid}',
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertIn("删除成功", response.json['message'])
        
        # 验证数据库
        get_response = self.client.get(
            f'/api/pets/{pet_uuid}',
            headers=self.headers
        )
        self.assertEqual(get_response.status_code, 404)
        self.assertIn("未找到", get_response.json['message'])
    
    def test_get_all_pets_success(self):
        """测试成功获取所有宠物"""
        # 创建两个宠物
        self.client.post(
            '/api/pets',
            json={
                'owner_id': self.owner_id,
                'name': '宠物1',
                'pet_type': 'dog',
                'special_notes': '描述1'
            },
            headers=self.headers
        )
        self.client.post(
            '/api/pets',
            json={
                'owner_id': self.owner_id,
                'name': '宠物2',
                'pet_type': 'cat',
                'special_notes': '描述2'
            },
            headers=self.headers
        )
        
        response = self.client.get(
            '/api/pets',
            headers=self.headers
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json['data']), 2)

if __name__ == '__main__':
    unittest.main()
