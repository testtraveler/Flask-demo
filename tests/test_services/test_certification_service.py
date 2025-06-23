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
        """删除所有认证"""
        certs = self.service.get_all_certifications()
        for cert in certs:
            self.service.delete_certification(cert[0].get_json()['data']['uuid'])

    def setUp(self):
        """为每个测试创建新会话和服务实例"""
        self.session = get_db_session()
        self.service = CertificationService(self.session)
        self.cleanup_certifications()

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        self.session.close()

    def test_create_certification_success(self):
        """测试成功创建认证"""
        cert_data = CertificationCreateRequest.model_validate({
            "name": "护理认证",
            "description": "基础护理技能认证"
        })
        response, status_code = self.service.create_certification(cert_data)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 201)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['message'], "证书创建成功")
        self.assertEqual(response_dict['data']['name'], "护理认证")
        
    def test_get_certification_by_uuid(self):
        """测试根据UUID获取认证"""
        # 先创建认证
        cert_data = CertificationCreateRequest.model_validate({
            "name": "医疗认证",
            "description": "医疗护理认证"
        })
        create_response, _ = self.service.create_certification(cert_data)
        cert_uuid = create_response.get_json()['data']['uuid']
        
        # 获取认证
        response, status_code = self.service.get_certification_by_uuid(cert_uuid)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['data']['name'], "医疗认证")

    def test_get_nonexistent_certification(self):
        """测试获取不存在的认证"""
        response, status_code = self.service.get_certification_by_uuid("00000000-0000-0000-0000-000000000000")
        response = response.get_json()
        
        self.assertEqual(status_code, 404)
        self.assertFalse(response['success'])

    def test_update_certification(self):
        """测试更新认证"""
        # 先创建认证
        cert_data = CertificationCreateRequest.model_validate({
            "name": "旧认证",
            "description": "旧描述"
        })
        create_response, _ = self.service.create_certification(cert_data)
        cert_uuid = create_response.get_json()['data']['uuid']
        
        # 更新认证
        update_data = CertificationUpdateRequest.model_validate({
            "name": "新认证",
            "description": "新描述"
        })
        response, status_code = self.service.update_certification(cert_uuid, update_data)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['data']['name'], "新认证")

    def test_delete_certification(self):
        """测试删除认证"""
        # 先创建认证
        cert_data = CertificationCreateRequest.model_validate({
            "name": "待删除认证",
            "description": "将被删除"
        })
        create_response, _ = self.service.create_certification(cert_data)
        cert_uuid = create_response.get_json()['data']['uuid']
        
        # 删除认证
        response, status_code = self.service.delete_certification(cert_uuid)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        
        # 验证已删除
        response, status_code = self.service.get_certification_by_uuid(cert_uuid)
        self.assertEqual(status_code, 404)

    def test_get_all_certifications(self):
        """测试获取所有认证"""
        # 创建几个认证
        self.service.create_certification(CertificationCreateRequest.model_validate({
            "name": "认证1",
            "description": "描述1"
        }))
        self.service.create_certification(CertificationCreateRequest.model_validate({
            "name": "认证2", 
            "description": "描述2"
        }))
        
        # 获取所有认证
        certs = self.service.get_all_certifications()
        
        self.assertEqual(len(certs), 2)
        self.assertEqual({c[0].get_json()['data']['name'] for c in certs}, {"认证1", "认证2"})

if __name__ == '__main__':
    unittest.main()
