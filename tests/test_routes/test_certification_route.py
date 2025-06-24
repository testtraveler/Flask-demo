import unittest
from app import create_app
from app.db import init_db, get_db_session, drop_db
from flask_jwt_extended import create_access_token

class TestCertificationRoutesRealDB(unittest.TestCase):
    """使用真实数据库测试证书路由"""
    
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

    def cleanup_certifications(self):
        """删除所有证书"""
        response = self.client.get(
            '/api/certifications',
            headers=self.headers
        )
        certs_dict = response.json['data']
        
        for cert in certs_dict.values():
            cert_uuid = cert['uuid']
            response = self.client.delete(
                f'/api/certifications/{cert_uuid}',
                headers=self.headers
            )
            self.assertEqual(response.status_code, 200)

    def setUp(self):
        """为每个测试创建新会话和服务实例"""
        self.session = get_db_session()
        # 确保测试前表是空的
        self.cleanup_certifications()

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        self.session.close()
    
    def test_create_certification_success(self):
        """测试成功创建证书"""
        response = self.client.post(
            '/api/certifications',
            json={
                'name': '高级护理认证',
                'description': '具备高级护理技能的认证'
            },
            headers=self.headers
        )
        self.assertEqual(response.status_code, 201)
    
    def test_get_certification_success(self):
        """测试成功获取证书"""
        # 先创建证书
        create_response = self.client.post(
            '/api/certifications',
            json={
                'name': '医疗陪护认证',
                'description': '具备医疗陪护技能的认证'
            },
            headers=self.headers
        )
        self.assertEqual(create_response.status_code, 201)
        
        cert_uuid = create_response.json['data']['uuid']
        response = self.client.get(
            f'/api/certifications/{cert_uuid}',
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['data']['name'], '医疗陪护认证')
    
    def test_get_certification_not_found(self):
        """测试获取不存在的证书"""
        response = self.client.get(
            '/api/certifications/non-existent-uuid',
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 404)
        self.assertIn("未找到", response.json['message'])
    
    def test_update_certification_success(self):
        """测试成功更新证书"""
        # 先创建证书
        create_response = self.client.post(
            '/api/certifications',
            json={
                'name': '基础护理认证',
                'description': '具备基础护理技能的认证'
            },
            headers=self.headers
        )
        self.assertEqual(create_response.status_code, 201)
        
        cert_uuid = create_response.json['data']['uuid']
        
        # 更新证书
        response = self.client.put(
            f'/api/certifications/{cert_uuid}',
            json={
                'name': '高级护理认证',
                'description': '具备高级护理技能的认证'
            },
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['data']['name'], '高级护理认证')
        
        # 验证数据库
        get_response = self.client.get(
            f'/api/certifications/{cert_uuid}',
            headers=self.headers
        )
        self.assertEqual(get_response.json['data']['description'], '具备高级护理技能的认证')
    
    def test_delete_certification_success(self):
        """测试成功删除证书"""
        # 先创建证书
        create_response = self.client.post(
            '/api/certifications',
            json={
                'name': '临时认证',
                'description': '临时认证描述'
            },
            headers=self.headers
        )
        self.assertEqual(create_response.status_code, 201)
        
        cert_uuid = create_response.json['data']['uuid']
        
        # 删除证书
        response = self.client.delete(
            f'/api/certifications/{cert_uuid}',
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertIn("删除成功", response.json['message'])
        
        # 验证数据库
        get_response = self.client.get(
            f'/api/certifications/{cert_uuid}',
            headers=self.headers
        )
        self.assertEqual(get_response.status_code, 404)
        self.assertIn("未找到", get_response.json['message'])
    
    def test_get_all_certifications_success(self):
        """测试成功获取所有证书"""
        # 创建两个证书
        self.client.post(
            '/api/certifications',
            json={
                'name': '证书1',
                'description': '描述1'
            },
            headers=self.headers
        )
        self.client.post(
            '/api/certifications',
            json={
                'name': '证书2',
                'description': '描述2'
            },
            headers=self.headers
        )
        
        response = self.client.get(
            '/api/certifications',
            headers=self.headers
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json['data']), 2)

if __name__ == '__main__':
    unittest.main()
