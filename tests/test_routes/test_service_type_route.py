import unittest
from app import create_app
from app.db import init_db, get_db_session, drop_db
from flask_jwt_extended import create_access_token

class TestServiceTypeRoutesRealDB(unittest.TestCase):
    """使用真实数据库测试服务类型路由"""
    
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

    def cleanup_service_types(self):
        """删除所有服务类型"""
        response = self.client.get(
            '/api/service_types',
            headers=self.headers
        )
        types_dict = response.json['data']
        
        for service_type in types_dict.values():
            type_uuid = service_type['uuid']
            response = self.client.delete(
                f'/api/service_types/{type_uuid}',
                headers=self.headers
            )
            self.assertEqual(response.status_code, 200)

    def setUp(self):
        """为每个测试创建新会话和服务实例"""
        self.session = get_db_session()
        # 确保测试前表是空的
        self.cleanup_service_types()

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        self.session.close()
    
    def test_create_service_type_success(self):
        """测试成功创建服务类型"""
        response = self.client.post(
            '/api/service_types',
            json={
                'name': '日常陪伴',
                'description': '提供日常陪伴、聊天、散步等服务'
            },
            headers=self.headers
        )
        self.assertEqual(response.status_code, 201)
    
    def test_get_service_type_success(self):
        """测试成功获取服务类型"""
        # 先创建服务类型
        create_response = self.client.post(
            '/api/service_types',
            json={
                'name': '医疗陪护',
                'description': '提供医疗陪护、服药提醒等服务'
            },
            headers=self.headers
        )
        self.assertEqual(create_response.status_code, 201)
        
        type_uuid = create_response.json['data']['uuid']
        response = self.client.get(
            f'/api/service_types/{type_uuid}',
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['data']['name'], '医疗陪护')
    
    def test_get_service_type_not_found(self):
        """测试获取不存在的服务类型"""
        response = self.client.get(
            '/api/service_types/non-existent-uuid',
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 404)
        self.assertIn("未找到", response.json['message'])
    
    def test_update_service_type_success(self):
        """测试成功更新服务类型"""
        # 先创建服务类型
        create_response = self.client.post(
            '/api/service_types',
            json={
                'name': '日常陪伴',
                'description': '提供日常陪伴、聊天、散步等服务'
            },
            headers=self.headers
        )
        self.assertEqual(create_response.status_code, 201)
        
        type_uuid = create_response.json['data']['uuid']
        
        # 更新服务类型
        response = self.client.put(
            f'/api/service_types/{type_uuid}',
            json={
                'name': '家政服务',
                'description': '家政服务描述'
            },
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json['data']['name'], '家政服务')
        
        # 验证数据库
        get_response = self.client.get(
            f'/api/service_types/{type_uuid}',
            headers=self.headers
        )
        self.assertEqual(get_response.json['data']['description'], '家政服务描述')
    
    def test_delete_service_type_success(self):
        """测试成功删除服务类型"""
        # 先创建服务类型
        create_response = self.client.post(
            '/api/service_types',
            json={
                'name': '其他',
                'description': '其他服务描述'
            },
            headers=self.headers
        )
        self.assertEqual(create_response.status_code, 201)
        
        type_uuid = create_response.json['data']['uuid']
        
        # 删除服务类型
        response = self.client.delete(
            f'/api/service_types/{type_uuid}',
            headers=self.headers
        )
        
        self.assertEqual(response.status_code, 200)
        self.assertIn("删除成功", response.json['message'])
        
        # 验证数据库
        get_response = self.client.get(
            f'/api/service_types/{type_uuid}',
            headers=self.headers
        )
        self.assertEqual(get_response.status_code, 404)
        self.assertIn("未找到", get_response.json['message'])
    
    def test_get_all_service_types_success(self):
        """测试成功获取所有服务类型"""
        # 创建两个服务类型
        self.client.post(
            '/api/service_types',
            json={
                'name': '日常陪伴',
                'description': '描述1'
            },
            headers=self.headers
        )
        self.client.post(
            '/api/service_types',
            json={
                'name': '医疗陪护',
                'description': '描述2'
            },
            headers=self.headers
        )
        
        response = self.client.get(
            '/api/service_types',
            headers=self.headers
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json['data']), 2)

if __name__ == '__main__':
    unittest.main()
