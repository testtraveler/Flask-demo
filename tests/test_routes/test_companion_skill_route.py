import unittest
from datetime import datetime, timedelta
from app import create_app
from app.db import init_db, get_db_session, drop_db
from flask_jwt_extended import create_access_token

class TestCompanionSkillRoutesRealDB(unittest.TestCase):
    """使用真实数据库测试陪伴者技能路由"""
    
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
            json={'role_name': 'companion'},
            headers=cls.headers
        )
        cls.role_id = role_response.json['data']['id']
        
        # 2. 创建用户
        user_response = cls.client.post(
            '/api/users',
            json={
                'user_role_id': cls.role_id,
                'phone_number': '13800138000',
                'email': 'companion@example.com',
                'full_name': '测试陪伴者',
                'password': 'Test1234!'
            },
            headers=cls.headers
        )
        cls.user_id = user_response.json['data']['id']
        

        user_response = cls.client.post(
            '/api/users',
            json={
                'user_role_id': cls.role_id,
                'phone_number': '13800138001',
                'email': 'companion1@example.com',
                'full_name': '测试陪伴者1',
                'password': 'Test1234!'
            },
            headers=cls.headers
        )
        cls.user_id2 = user_response.json['data']['id']
        
        # 3. 创建证书
        cert_response = cls.client.post(
            '/api/certifications',
            json={
                'name': '测试证书',
                'description': '测试用证书'
            },
            headers=cls.headers
        )
        cls.cert_id = cert_response.json['data']['id']
        
        
        cert_response = cls.client.post(
            '/api/certifications',
            json={
                'name': '测试证书2',
                'description': '测试用证书2'
            },
            headers=cls.headers
        )
        cls.cert_id2 = cert_response.json['data']['id']
        # 4. 创建陪伴者
        companion_response = cls.client.post(
            '/api/companions',
            json={
                'user_id': cls.user_id,
                'certification_id': cls.cert_id
            },
            headers=cls.headers
        )
        cls.companion_id = companion_response.json['data']['id']
        
        companion_response = cls.client.post(
            '/api/companions',
            json={
                'user_id': cls.user_id2,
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

    def cleanup_companion_skills(self):
        """删除所有技能记录"""
        response = self.client.get(
            '/api/companion_skills',
            headers=self.headers
        )
        skills_dict = response.json['data']
        
        for skill in skills_dict.values():
            skill_uuid = skill['uuid']
            response = self.client.delete(
                f'/api/companion_skills/{skill_uuid}',
                headers=self.headers
            )
            self.assertEqual(response.status_code, 200)

    def setUp(self):
        """为每个测试创建新会话和服务实例"""
        self.session = get_db_session()
        # 确保测试前表是空的
        self.cleanup_companion_skills()

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        self.session.close()
    
    def test_create_companion_skill_success(self):
        """测试成功创建技能记录"""
        response = self.client.post(
            '/api/companion_skills',
            json={
                'companion_id': self.companion_id,
                'service_type_id': self.service_type_id,
                'proficiency_level': 'Skilled'
            },
            headers=self.headers
        )
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json['data']['proficiency_level'], 'Skilled')
    
    def test_get_companion_skill_success(self):
        """测试成功获取技能详情"""
        # 先创建技能记录
        create_response = self.client.post(
            '/api/companion_skills',
            json={
                'companion_id': self.companion_id,
                'service_type_id': self.service_type_id,
                'proficiency_level': 'Skilled'
            },
            headers=self.headers
        )
        self.assertEqual(create_response.status_code, 201)
        
        skill_uuid = create_response.json['data']['uuid']
        response = self.client.get(
            f'/api/companion_skills/{skill_uuid}',
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['data']['companion_id'], self.companion_id)
        self.assertEqual(response.json['data']['service_type_id'], self.service_type_id)
    
    def test_get_companion_skill_not_found(self):
        """测试获取不存在的技能"""
        response = self.client.get(
            '/api/companion_skills/non-existent-uuid',
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 404)
        self.assertIn("未找到", response.json['message'])
    
    def test_update_companion_skill_success(self):
        """测试成功更新技能信息"""
        # 先创建技能记录
        create_response = self.client.post(
            '/api/companion_skills',
            json={
                'companion_id': self.companion_id,
                'service_type_id': self.service_type_id,
                'proficiency_level': 'Skilled'
            },
            headers=self.headers
        )
        self.assertEqual(create_response.status_code, 201)
        
        skill_uuid = create_response.json['data']['uuid']
        
        # 更新技能信息
        response = self.client.put(
            f'/api/companion_skills/{skill_uuid}',
            json={
                'proficiency_level': 'Advanced'
            },
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['data']['proficiency_level'], 'Advanced')
        
        # 验证数据库
        get_response = self.client.get(
            f'/api/companion_skills/{skill_uuid}',
            headers=self.headers
        )
        self.assertEqual(get_response.json['data']['proficiency_level'], 'Advanced')
    
    def test_delete_companion_skill_success(self):
        """测试成功删除技能记录"""
        # 先创建技能记录
        create_response = self.client.post(
            '/api/companion_skills',
            json={
                'companion_id': self.companion_id,
                'service_type_id': self.service_type_id,
                'proficiency_level': 'Skilled'
            },
            headers=self.headers
        )
        self.assertEqual(create_response.status_code, 201)
        
        skill_uuid = create_response.json['data']['uuid']
        
        # 删除技能记录
        response = self.client.delete(
            f'/api/companion_skills/{skill_uuid}',
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertIn("删除成功", response.json['message'])
        
        # 验证数据库
        get_response = self.client.get(
            f'/api/companion_skills/{skill_uuid}',
            headers=self.headers
        )
        self.assertEqual(get_response.status_code, 404)
        self.assertIn("未找到", get_response.json['message'])
    
    def test_get_all_companion_skills_success(self):
        """测试成功获取所有技能记录"""
        # 创建两个技能记录
        self.client.post(
            '/api/companion_skills',
            json={
                'companion_id': self.companion_id,
                'service_type_id': self.service_type_id,
                'proficiency_level': 'Skilled'
            },
            headers=self.headers
        )
        self.client.post(
            '/api/companion_skills',
            json={
                'companion_id': self.companion_id2,
                'service_type_id': self.service_type_id,
                'proficiency_level': 'Advanced'
            },
            headers=self.headers
        )
        
        response = self.client.get(
            '/api/companion_skills',
            headers=self.headers
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json['data']), 2)

if __name__ == '__main__':
    unittest.main()
