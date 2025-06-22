"""陪伴者服务单元测试"""
import unittest
from app import create_app
from app.db import init_db, get_db_session, drop_db
from app.services.companion_service import CompanionService
from app.services.user_service import UserService
from app.services.user_role_service import UserRoleService
from app.services.certification_service import CertificationService
from app.schemas.companion_schema import (
    CompanionCreate,
    CompanionUpdate, 
    CompanionRead,
    CompanionResponse
)
from app.schemas.user_schema import UserCreate
from app.schemas.user_role_schema import UserRoleCreate
from app.schemas.certification_schema import CertificationCreate

class TestCompanionService(unittest.TestCase):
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
        
    def cleanup_test_data(self):
        """删除所有测试数据"""
        # 删除所有陪伴者
        companions = self.companion_service.get_all_companions()
        for comp in companions:
            self.companion_service.delete_companion(comp.uuid)
        
        # 删除所有测试用户
        users = self.user_service.get_all_users()
        for user in users:
            if user.email.endswith('@test.com'):
                self.user_service.delete_user(user.uuid)
        
        # 删除所有测试角色
        roles = self.role_service.get_all_roles()
        for role in roles:
            if role.role_name == "admin":
                self.role_service.delete_role(role.uuid)
        
        # 删除所有测试证书
        certs = self.cert_service.get_all_certifications()
        for cert in certs:
            if cert.name == "测试证书":
                self.cert_service.delete_certification(cert.uuid)

    def setUp(self):
        """为每个测试创建新会话和服务实例"""
        self.session = get_db_session()
        self.companion_service = CompanionService(self.session)
        self.user_service = UserService(self.session)
        self.role_service = UserRoleService(self.session)
        self.cert_service = CertificationService(self.session)
        self.cleanup_test_data()

        # 创建测试角色
        role_data = UserRoleCreate.model_validate({"role_name": "admin"})
        role_response, _ = self.role_service.create_role(role_data)
        self.test_role_id = role_response.get_json()['data']['id']

        # 创建测试用户
        user_data = UserCreate.model_validate({
            "user_role_id": self.test_role_id,
            "phone_number": "13800000001",
            "email": "test1@test.com",
            "password": "Test1234!",
            "full_name": "测试用户1"
        })
        user_response, _ = self.user_service.create_user(user_data)
        self.test_user_id = user_response.get_json()['data']['id']

        # 创建测试证书
        cert_data = CertificationCreate.model_validate({
            "name": "测试证书",
            "description": "测试用证书"
        })
        cert_response, _ = self.cert_service.create_certification(cert_data)
        self.test_cert_id = cert_response.get_json()['data']['id']

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        self.session.close()

    def test_create_companion_success(self):
        """测试成功创建陪伴者"""
        comp_data = CompanionCreate.model_validate({
            "user_id": self.test_user_id,
            "certification_id": self.test_cert_id
        })
        response, status_code = self.companion_service.create_companion(comp_data)
        response_dict = response.get_json()
        response_obj = CompanionResponse.model_validate(response_dict)
        
        self.assertEqual(status_code, 201)
        self.assertTrue(response_obj.success)
        self.assertEqual(response_obj.message, "陪伴者创建成功")
        self.assertIn('uuid', response_obj.data)

    def test_create_duplicate_companion(self):
        """测试创建重复陪伴者"""
        # 先创建陪伴者
        comp_data = CompanionCreate.model_validate({
            "user_id": self.test_user_id,
            "certification_id": self.test_cert_id
        })
        self.companion_service.create_companion(comp_data)
        
        # 尝试创建重复陪伴者
        response, status_code = self.companion_service.create_companion(comp_data)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 409)
        self.assertFalse(response_dict['success'])
        self.assertEqual(response_dict['message'], "该用户已是陪伴者")

    def test_get_companion_by_uuid(self):
        """测试根据UUID获取陪伴者"""
        # 先创建陪伴者
        comp_data = CompanionCreate.model_validate({
            "user_id": self.test_user_id,
            "certification_id": self.test_cert_id
        })
        create_response, _ = self.companion_service.create_companion(comp_data)
        companion_uuid = create_response.get_json()['data']['uuid']
        
        # 获取陪伴者
        response, status_code = self.companion_service.get_companion_by_uuid(companion_uuid)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['data']['uuid'], companion_uuid)

    def test_get_all_companions(self):
        """测试获取所有陪伴者列表"""
        # 创建多个陪伴者
        for i in range(3):
            user_data = UserCreate.model_validate({
                "user_role_id": self.test_role_id,
                "phone_number": f"1380000000{i+2}",
                "email": f"test{i+2}@test.com",
                "password": "Test1234!",
                "full_name": f"测试用户{i+2}"
            })
            user_response, _ = self.user_service.create_user(user_data)
            user_id = user_response.get_json()['data']['id']
            
            cert_data = CertificationCreate.model_validate({
                "name": f"测试证书{i+2}",
                "description": f"测试用证书{i+2}"
            })
            cert_response, _ = self.cert_service.create_certification(cert_data)
            cert_id = cert_response.get_json()['data']['id']
            
            comp_data = CompanionCreate.model_validate({
                "user_id": user_id,
                "certification_id": cert_id
            })
            self.companion_service.create_companion(comp_data)
        
        # 获取所有陪伴者
        companions = self.companion_service.get_all_companions()
        self.assertEqual(len(companions), 3)
        self.assertTrue(all(isinstance(c, CompanionRead) for c in companions))

    def test_get_nonexistent_companion(self):
        """测试获取不存在的陪伴者"""
        response, status_code = self.companion_service.get_companion_by_uuid("non-existent-uuid")
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 404)
        self.assertFalse(response_dict['success'])
        self.assertEqual(response_dict['message'], "未找到该陪伴者")

    def test_update_companion(self):
        """测试更新陪伴者"""
        # 先创建陪伴者
        comp_data = CompanionCreate.model_validate({
            "user_id": self.test_user_id,
            "certification_id": self.test_cert_id
        })
        create_response, _ = self.companion_service.create_companion(comp_data)
        companion_uuid = create_response.get_json()['data']['uuid']
        
        # 更新陪伴者
        update_data = CompanionUpdate.model_validate({
            "certification_id": self.test_cert_id
        })
        response, status_code = self.companion_service.update_companion(companion_uuid, update_data)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['message'], "陪伴者更新成功")

    def test_delete_companion(self):
        """测试删除陪伴者"""
        # 先创建陪伴者
        comp_data = CompanionCreate.model_validate({
            "user_id": self.test_user_id,
            "certification_id": self.test_cert_id
        })
        create_response, _ = self.companion_service.create_companion(comp_data)
        companion_uuid = create_response.get_json()['data']['uuid']
        
        # 删除陪伴者
        response, status_code = self.companion_service.delete_companion(companion_uuid)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['message'], "陪伴者删除成功")
        
        # 验证已删除
        response, status_code = self.companion_service.get_companion_by_uuid(companion_uuid)
        self.assertEqual(status_code, 404)

    def test_update_companion_stats(self):
        """测试更新陪伴者统计数据"""
        # 先创建陪伴者
        comp_data = CompanionCreate.model_validate({
            "user_id": self.test_user_id,
            "certification_id": self.test_cert_id
        })
        create_response, _ = self.companion_service.create_companion(comp_data)
        companion_uuid = create_response.get_json()['data']['uuid']
        
        # 更新统计数据
        response, status_code = self.companion_service.update_companion_stats(companion_uuid, 4.5)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['data']['service_count'], 1)
        self.assertEqual(float(response_dict['data']['avg_rating']), 4.5)

if __name__ == '__main__':
    unittest.main()
