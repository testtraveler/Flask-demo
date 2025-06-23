# tests/test_services/test_companion_skill_service.py
import unittest
from datetime import datetime
from app import create_app
from app.db import init_db, get_db_session, drop_db
from app.services.companion_skill_service import CompanionSkillService
from app.services.user_role_service import UserRoleService
from app.services.user_service import UserService
from app.services.certification_service import CertificationService
from app.services.companion_service import CompanionService
from app.services.service_type_service import ServiceTypeService
from app.schemas.companion_skill_schema import (
    CompanionSkillCreateRequest,
    CompanionSkillUpdateRequest,
)
from app.schemas.user_role_schema import UserRoleCreateRequest
from app.schemas.user_schema import UserCreateRequest
from app.schemas.companion_schema import CompanionCreateRequest
from app.schemas.certification_schema import CertificationCreateRequest
from app.schemas.service_type_schema import ServiceTypeCreateRequest

class TestCompanionSkillService(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """设置测试应用和数据库"""
        cls.app = create_app('testing')
        cls.app_context = cls.app.app_context()
        cls.app_context.push()
        
        init_db(cls.app)
        cls.db_session = get_db_session()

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
        # 1. 创建用户角色
        role_service = UserRoleService(session)
        role_data = UserRoleCreateRequest(role_name="admin")
        role_response, _ = role_service.create_role(role_data)
        cls.role_id = role_response.get_json()['data']['id']

        # 2. 创建用户
        user_service = UserService(session)
        user_data = UserCreateRequest(
            user_role_id=cls.role_id,
            password="Test@1234",
            full_name="测试用户",
            phone_number="13800138000",
            email="test@example.com"
        )
        user_response, _ = user_service.create_user(user_data)
        cls.user_id = user_response.get_json()['data']['id']
        cls.user_uuid = user_response.get_json()['data']['uuid']

        # 3. 创建认证
        cert_service = CertificationService(session)
        cert_data = CertificationCreateRequest(
            name="测试认证",
            description="测试认证描述"
        )
        cert_response, _ = cert_service.create_certification(cert_data)
        cls.cert_id = cert_response.get_json()['data']['id']
        cls.cert_uuid = cert_response.get_json()['data']['uuid']

        # 4. 创建陪伴者
        companion_service = CompanionService(session)
        companion_data = CompanionCreateRequest(
            user_id=cls.user_id,
            certification_id=cls.cert_id
        )
        companion_response, _ = companion_service.create_companion(companion_data)
        cls.companion_id = companion_response.get_json()['data']['id']
        cls.companion_uuid = companion_response.get_json()['data']['uuid']

        # 5. 创建服务类型
        service_type_service = ServiceTypeService(session)
        service_type_data = ServiceTypeCreateRequest(
            name="日常陪伴",
            description="日常陪伴服务"
        )
        service_type_response, _ = service_type_service.create_service_type(service_type_data)
        cls.service_type_id = service_type_response.get_json()['data']['id']
        cls.service_type_uuid = service_type_response.get_json()['data']['uuid']

    def setUp(self):
        """为每个测试创建新会话和服务实例"""
        self.session = get_db_session()
        self.service = CompanionSkillService(self.session)
        self.cleanup_companion_skills()

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        self.session.close()

    def cleanup_companion_skills(self):
        """通过服务层删除所有技能"""
        skills = self.service.get_all_companion_skills()
        for skill in skills:
            self.service.delete_companion_skill_by_uuid(skill[0].get_json()['data']['uuid'])

    def test_create_companion_skill_success(self):
        """测试成功创建技能"""
        # 通过服务层创建技能
        skill_data = CompanionSkillCreateRequest(
            companion_id=self.companion_id,
            service_type_id=self.service_type_id,
            proficiency_level="Skilled"
        )
        response, status_code = self.service.create_companion_skill(skill_data)
        response_dict = response.get_json()
        
        # 验证结果
        self.assertEqual(status_code, 201)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['message'], "技能创建成功")
        self.assertEqual(response_dict['data']['companion_id'], self.companion_id)
        self.assertEqual(response_dict['data']['service_type_id'], self.service_type_id)
        self.assertEqual(response_dict['data']['proficiency_level'], "Skilled")
        self.assertIsNotNone(response_dict['data']['uuid'])

        # 通过服务层验证技能存在
        skill_uuid = response_dict['data']['uuid']
        get_response, get_status = self.service.get_companion_skill_by_uuid(skill_uuid)
        self.assertEqual(get_status, 200)
        self.assertEqual(get_response.get_json()['data']['uuid'], skill_uuid)

    def test_create_companion_skill_conflict(self):
        """测试创建已存在的技能"""
        # 先通过服务层创建技能
        skill_data = CompanionSkillCreateRequest(
            companion_id=self.companion_id,
            service_type_id=self.service_type_id,
            proficiency_level="Skilled"
        )
        self.service.create_companion_skill(skill_data)
        
        # 尝试创建相同技能
        response, status_code = self.service.create_companion_skill(skill_data)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 409)
        self.assertFalse(response_dict['success'])
        self.assertEqual(response_dict['message'], "该技能已存在")

    def test_get_companion_skill_by_uuids_success(self):
        """测试成功获取技能"""
        # 通过服务层创建技能
        skill_data = CompanionSkillCreateRequest(
            companion_id=self.companion_id,
            service_type_id=self.service_type_id,
            proficiency_level="Skilled"
        )
        create_response, _ = self.service.create_companion_skill(skill_data)
        skill_uuid = create_response.get_json()['data']['uuid']
        
        # 通过服务层获取技能
        response, status_code = self.service.get_companion_skill_by_uuids(
            self.companion_uuid, self.service_type_uuid
        )
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['data']['proficiency_level'], "Skilled")
        self.assertEqual(response_dict['data']['uuid'], skill_uuid)

    def test_get_companion_skill_by_uuid_success(self):
        """测试通过uuid成功获取技能"""
        # 通过服务层创建技能
        skill_data = CompanionSkillCreateRequest(
            companion_id=self.companion_id,
            service_type_id=self.service_type_id,
            proficiency_level="Skilled"
        )
        create_response, _ = self.service.create_companion_skill(skill_data)
        skill_uuid = create_response.get_json()['data']['uuid']
        
        # 通过服务层获取技能
        response, status_code = self.service.get_companion_skill_by_uuid(skill_uuid)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['data']['uuid'], skill_uuid)

    def test_update_companion_skill_by_uuids_success(self):
        """测试成功更新技能"""
        # 通过服务层创建技能
        skill_data = CompanionSkillCreateRequest(
            companion_id=self.companion_id,
            service_type_id=self.service_type_id,
            proficiency_level="Skilled"
        )
        create_response, _ = self.service.create_companion_skill(skill_data)
        
        # 通过服务层更新技能
        update_data = CompanionSkillUpdateRequest(proficiency_level="Advanced")
        response, status_code = self.service.update_companion_skill_by_uuids(
            self.companion_uuid, self.service_type_uuid, update_data
        )
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['data']['proficiency_level'], "Advanced")

        # 验证更新结果
        get_response, _ = self.service.get_companion_skill_by_uuids(
            self.companion_uuid, self.service_type_uuid
        )
        self.assertEqual(get_response.get_json()['data']['proficiency_level'], "Advanced")

    def test_update_compannion_skill_by_uuid_success(self):
        """测试通过uuid成功更新技能"""
        # 通过服务层创建技能
        skill_data = CompanionSkillCreateRequest(
            companion_id=self.companion_id,
            service_type_id=self.service_type_id,
            proficiency_level="Skilled"
        )
        create_response, _ = self.service.create_companion_skill(skill_data)
        skill_uuid = create_response.get_json()['data']['uuid']
        
        # 通过服务层更新技能
        update_data = CompanionSkillUpdateRequest(proficiency_level="Expert")
        response, status_code = self.service.update_companion_skill_by_uuid(
            skill_uuid, update_data
        )
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['data']['proficiency_level'], "Expert")

        # 验证更新结果
        get_response, _ = self.service.get_companion_skill_by_uuid(skill_uuid)
        self.assertEqual(get_response.get_json()['data']['proficiency_level'], "Expert")

    def test_delete_companion_skill_by_uuids_success(self):
        """测试成功删除技能"""
        # 通过服务层创建技能
        skill_data = CompanionSkillCreateRequest(
            companion_id=self.companion_id,
            service_type_id=self.service_type_id,
            proficiency_level="Skilled"
        )
        create_response, _ = self.service.create_companion_skill(skill_data)
        
        # 通过服务层删除技能
        response, status_code = self.service.delete_companion_skill_by_uuids(
            self.companion_uuid, self.service_type_uuid
        )
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['message'], "技能删除成功")
        
        # 验证技能已被删除
        get_response, status_code = self.service.get_companion_skill_by_uuids(
            self.companion_uuid, self.service_type_uuid
        )
        self.assertEqual(status_code, 404)

    def test_delete_companion_skill_by_uuid_success(self):
        """测试通过uuid成功删除技能"""
        # 通过服务层创建技能
        skill_data = CompanionSkillCreateRequest(
            companion_id=self.companion_id,
            service_type_id=self.service_type_id,
            proficiency_level="Skilled"
        )
        create_response, _ = self.service.create_companion_skill(skill_data)
        skill_uuid = create_response.get_json()['data']['uuid']
        
        # 通过服务层删除技能
        response, status_code = self.service.delete_companion_skill_by_uuid(skill_uuid)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['message'], "技能删除成功")
        
        # 验证技能已被删除
        get_response, status_code = self.service.get_companion_skill_by_uuid(skill_uuid)
        self.assertEqual(status_code, 404)

    def test_get_all_companion_skills(self):
        """测试获取所有技能"""
        # 通过服务层创建几个技能
        self.service.create_companion_skill(CompanionSkillCreateRequest(
            companion_id=self.companion_id,
            service_type_id=self.service_type_id,
            proficiency_level="Skilled"
        ))
        
        # 创建另一个服务类型
        service_type_data = ServiceTypeCreateRequest(
            name="医疗陪护",
            description="医疗陪护服务"
        )
        service_type_response, _ = ServiceTypeService(self.session).create_service_type(service_type_data)
        new_service_type_id = service_type_response.get_json()['data']['id']
        
        self.service.create_companion_skill(CompanionSkillCreateRequest(
            companion_id=self.companion_id,
            service_type_id=new_service_type_id,
            proficiency_level="Advanced"
        ))
        
        # 通过服务层获取所有技能
        companion_skills = self.service.get_all_companion_skills()
        
        self.assertEqual(len(companion_skills), 2)
        self.assertEqual({cs[0].get_json()['data']['proficiency_level'] for cs in companion_skills}, {"Skilled", "Advanced"})

if __name__ == '__main__':
    unittest.main()