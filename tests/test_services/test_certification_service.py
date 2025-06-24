"""认证服务单元测试"""
import unittest
from app import create_app
from app.db import init_db, get_db_session, drop_db
from app.services.certification_service import CertificationService
from app.schemas.certification_schema import (
    CertificationCreateRequest,
    CertificationUpdateRequest, 
)

class TestCertificationService(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """设置测试应用和数据库"""
        cls.app = create_app('testing')
        cls.app_context = cls.app.app_context()
        cls.app_context.push()
        
        init_db(cls.app)
        cls.db_session = get_db_session()

    @classmethod
    def tearDownClass(cls):
        """清理测试数据库"""
        cls.db_session.close()
        drop_db(cls.app)
        cls.app_context.pop()
        
    def cleanup_certifications(self):
        """使用 CertificationService 删除所有认证"""
        response, _ = self.service.get_all_certifications()
        certs_dict = response.get_json()['data']
        
        for cert in certs_dict.values():
            cert_uuid = cert['uuid']
            self.service.delete_certification(cert_uuid)

    def setUp(self):
        """为每个测试创建新会话和服务实例"""
        self.session = get_db_session()
        self.service = CertificationService(self.session)
        # 确保测试前表是空的
        self.cleanup_certifications()

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        self.session.close()

    def test_create_certification_success(self):
        """测试成功创建认证"""
        cert_data = CertificationCreateRequest(
            name="护理认证",
            description="基础护理技能认证"
        )
        response, status_code = self.service.create_certification(cert_data)
        response_data = response.get_json()
        
        self.assertEqual(status_code, 201)
        self.assertTrue(response_data['success'])
        self.assertEqual(response_data['message'], "证书创建成功")
        self.assertEqual(response_data['data']['name'], "护理认证")
        self.assertEqual(response_data['data']['description'], "基础护理技能认证")
        self.assertIsNotNone(response_data['data']['id'])

    def test_create_certification_duplicate(self):
        """测试创建重复认证"""
        # 先创建一个认证
        cert_data = CertificationCreateRequest(
            name="医疗认证",
            description="医疗护理认证"
        )
        self.service.create_certification(cert_data)
        
        # 尝试创建重复认证
        response, status_code = self.service.create_certification(cert_data)
        response_data = response.get_json()
        
        self.assertEqual(status_code, 409)
        self.assertFalse(response_data['success'])
        self.assertEqual(response_data['message'], "该证书名称已存在")  # 修改了这里的预期消息

    def test_get_certification_by_uuid_success(self):
        """测试成功获取认证"""
        # 先创建一个认证
        cert_data = CertificationCreateRequest(
            name="医疗认证",
            description="医疗护理认证"
        )
        create_response, _ = self.service.create_certification(cert_data)
        create_data = create_response.get_json()
        cert_uuid = create_data['data']['uuid']
        
        # 获取认证
        response, status_code = self.service.get_certification_by_uuid(cert_uuid)
        response_data = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_data['success'])
        self.assertEqual(response_data['data']['name'], "医疗认证")
        self.assertEqual(response_data['data']['description'], "医疗护理认证")

    def test_get_certification_by_uuid_not_found(self):
        """测试获取不存在的认证"""
        response, status_code = self.service.get_certification_by_uuid("00000000-0000-0000-0000-000000000000")
        response_data = response.get_json()
        
        self.assertEqual(status_code, 404)
        self.assertFalse(response_data['success'])
        self.assertEqual(response_data['message'], "未找到该证书, 请检查UUID是否正确")

    def test_update_certification_success(self):
        """测试成功更新认证"""
        # 先创建一个认证
        cert_data = CertificationCreateRequest(
            name="旧认证",
            description="旧描述"
        )
        create_response, _ = self.service.create_certification(cert_data)
        create_data = create_response.get_json()
        cert_uuid = create_data['data']['uuid']
        
        # 更新认证
        update_data = CertificationUpdateRequest(
            name="新认证",
            description="新描述"
        )
        response, status_code = self.service.update_certification(cert_uuid, update_data)
        response_data = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_data['success'])
        self.assertEqual(response_data['message'], "证书更新成功")
        self.assertEqual(response_data['data']['name'], "新认证")
        self.assertEqual(response_data['data']['description'], "新描述")

    def test_update_certification_duplicate_name(self):
        """测试更新为重复认证名"""
        # 创建两个认证
        cert1_data = CertificationCreateRequest(
            name="认证1",
            description="描述1"
        )
        cert2_data = CertificationCreateRequest(
            name="认证2",
            description="描述2"
        )
        self.service.create_certification(cert1_data)
        cert2_response, _ = self.service.create_certification(cert2_data)
        cert2_data = cert2_response.get_json()
        
        # 尝试将第二个认证更新为"认证1"
        update_data = CertificationUpdateRequest(
            name="认证1",
            description="新描述"
        )
        response, status_code = self.service.update_certification(cert2_data['data']['uuid'], update_data)
        response_data = response.get_json()
        
        self.assertEqual(status_code, 409)
        self.assertFalse(response_data['success'])
        self.assertEqual(response_data['message'], "该证书名称已被使用")

    def test_delete_certification_success(self):
        """测试成功删除认证"""
        # 先创建一个认证
        cert_data = CertificationCreateRequest(
            name="待删除认证",
            description="将被删除"
        )
        create_response, _ = self.service.create_certification(cert_data)
        create_data = create_response.get_json()
        cert_uuid = create_data['data']['uuid']
        
        # 删除认证
        response, status_code = self.service.delete_certification(cert_uuid)
        response_data = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_data['success'])
        self.assertEqual(response_data['message'], "证书删除成功")
        
        # 验证认证已被删除
        get_response, status_code = self.service.get_certification_by_uuid(cert_uuid)
        get_data = get_response.get_json()
        self.assertEqual(status_code, 404)
        self.assertFalse(get_data['success'])

    def test_get_all_certifications(self):
        """测试获取所有认证"""
        # 创建几个认证
        self.service.create_certification(CertificationCreateRequest(
            name="认证1",
            description="描述1"
        ))
        self.service.create_certification(CertificationCreateRequest(
            name="认证2",
            description="描述2"
        ))
        
        # 获取所有认证
        response, _ = self.service.get_all_certifications()
        certs_dict = response.get_json()['data']
        
        self.assertEqual(len(certs_dict), 2)
        self.assertEqual({cert['name'] for cert in certs_dict.values()}, {"认证1", "认证2"})

if __name__ == '__main__':
    unittest.main()