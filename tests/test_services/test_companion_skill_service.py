"""陪伴者技能服务单元测试"""
import unittest
import random
from datetime import datetime
from uuid import uuid4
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

    @classmethod
    def tearDownClass(cls):
        """清理测试数据库"""
        cls.db_session.close()
        drop_db(cls.app)
        cls.app_context.pop()

    def cleanup_companion_skills(self):
        """删除所有技能记录"""
        try:
            response, _ = self.service.get_all_companion_skills()
            skills_dict = response.get_json()['data']
            for skill in skills_dict.values():
                self.service.delete_companion_skill_by_uuid(skill['uuid'])
        except Exception as e:
            print(f"清理技能记录时出错: {e}")

    def cleanup_service_types(self):
        """删除所有服务类型记录"""
        try:
            service_type_service = ServiceTypeService(self.session)
            response, _ = service_type_service.get_all_service_types()
            service_types_dict = response.get_json()['data']
            for service_type in service_types_dict.values():
                service_type_service.delete_service_type(service_type['uuid'])
        except Exception as e:
            print(f"清理服务类型记录时出错: {e}")

    def cleanup_companions(self):
        """删除所有陪伴者记录"""
        try:
            companion_service = CompanionService(self.session)
            response, _ = companion_service.get_all_companions()
            companions_dict = response.get_json()['data']
            for companion in companions_dict.values():
                companion_service.delete_companion(companion['uuid'])
        except Exception as e:
            print(f"清理陪伴者记录时出错: {e}")

    def cleanup_certifications(self):
        """删除所有认证记录"""
        try:
            cert_service = CertificationService(self.session)
            response, _ = cert_service.get_all_certifications()
            certs_dict = response.get_json()['data']
            for cert in certs_dict.values():
                cert_service.delete_certification(cert['uuid'])
        except Exception as e:
            print(f"清理认证记录时出错: {e}")

    def cleanup_users(self):
        """删除所有用户记录"""
        try:
            user_service = UserService(self.session)
            response, _ = user_service.get_all_users()
            users_dict = response.get_json()['data']
            for user in users_dict.values():
                user_service.delete_user(user['uuid'])
        except Exception as e:
            print(f"清理用户记录时出错: {e}")

    def cleanup_roles(self):
        """删除所有角色记录"""
        try:
            role_service = UserRoleService(self.session)
            response, _ = role_service.get_all_roles()
            roles_dict = response.get_json()['data']
            for role in roles_dict.values():
                role_service.delete_role(role['uuid'])
        except Exception as e:
            print(f"清理角色记录时出错: {e}")

    def cleanup_dependencies(self):
        """按正确顺序清理所有依赖项"""
        self.cleanup_companion_skills()
        self.cleanup_service_types()
        self.cleanup_companions()
        self.cleanup_certifications()
        self.cleanup_users()
        self.cleanup_roles()

    def create_dependencies(self):
        """创建测试所需的依赖项"""
        # 使用有效的角色名称
        role_name = "admin"
        
        # 创建用户角色
        role_service = UserRoleService(self.session)
        role_data = UserRoleCreateRequest(role_name=role_name)
        
        # 检查角色是否已存在
        response, status_code = role_service.get_all_roles()
        if status_code == 200:
            roles = response.get_json()['data']
            existing_role = next((r for r in roles.values() if r['role_name'] == role_name), None)
            if existing_role:
                role_id = existing_role['id']
            else:
                role_response, status_code = role_service.create_role(role_data)
                self.assertEqual(status_code, 201, "角色创建失败")
                role_id = role_response.get_json()['data']['id']
        else:
            role_response, status_code = role_service.create_role(role_data)
            self.assertEqual(status_code, 201, "角色创建失败")
            role_id = role_response.get_json()['data']['id']
        
        # 创建用户 (使用唯一且有效的手机号)
        unique_id = uuid4().hex[:8]
        phone_suffix = ''.join([str(random.randint(0, 9)) for _ in range(8)])
        phone_number = f"138{phone_suffix}"
        
        user_data = UserCreateRequest(
            user_role_id=role_id,
            password="Test@1234",
            full_name="测试用户",
            phone_number=phone_number,
            email=f"test_{unique_id}@example.com"
        )
        
        user_response, status_code = UserService(self.session).create_user(user_data)
        if status_code != 201:
            self.cleanup_dependencies()
            user_response, status_code = UserService(self.session).create_user(user_data)
        self.assertEqual(status_code, 201, "用户创建失败")
        user_id = user_response.get_json()['data']['id']
        user_uuid = user_response.get_json()['data']['uuid']
        
        # 创建认证
        cert_data = CertificationCreateRequest(
            name="测试认证",
            description="测试认证描述"
        )
        cert_response, status_code = CertificationService(self.session).create_certification(cert_data)
        self.assertEqual(status_code, 201, "认证创建失败")
        cert_id = cert_response.get_json()['data']['id']
        cert_uuid = cert_response.get_json()['data']['uuid']
        
        # 创建陪伴者
        companion_data = CompanionCreateRequest(
            user_id=user_id,
            certification_id=cert_id
        )
        companion_response, status_code = CompanionService(self.session).create_companion(companion_data)
        self.assertEqual(status_code, 201, "陪伴者创建失败")
        companion_id = companion_response.get_json()['data']['id']
        companion_uuid = companion_response.get_json()['data']['uuid']
        
        # 创建服务类型
        service_type_data = ServiceTypeCreateRequest(
            name="日常陪伴",
            description="日常陪伴服务"
        )
        service_type_response, status_code = ServiceTypeService(self.session).create_service_type(service_type_data)
        self.assertEqual(status_code, 201, "服务类型创建失败")
        service_type_id = service_type_response.get_json()['data']['id']
        service_type_uuid = service_type_response.get_json()['data']['uuid']
        
        return {
            'role_id': role_id,
            'user_id': user_id,
            'user_uuid': user_uuid,
            'cert_id': cert_id,
            'cert_uuid': cert_uuid,
            'companion_id': companion_id,
            'companion_uuid': companion_uuid,
            'service_type_id': service_type_id,
            'service_type_uuid': service_type_uuid
        }

    def setUp(self):
        """为每个测试创建新会话和服务实例"""
        self.session = get_db_session()
        self.service = CompanionSkillService(self.session)
        
        # 清理之前的测试数据
        self.cleanup_dependencies()
        
        # 创建新的测试依赖项
        self.dependencies = self.create_dependencies()

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        self.session.close()
        self.cleanup_dependencies()

    def test_create_companion_skill_success(self):
        """测试成功创建技能"""
        skill_data = CompanionSkillCreateRequest(
            companion_id=self.dependencies['companion_id'],
            service_type_id=self.dependencies['service_type_id'],
            proficiency_level="Skilled"
        )
        response, status_code = self.service.create_companion_skill(skill_data)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 201)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['message'], "技能创建成功")
        self.assertEqual(response_dict['data']['companion_id'], self.dependencies['companion_id'])
        self.assertEqual(response_dict['data']['service_type_id'], self.dependencies['service_type_id'])
        self.assertEqual(response_dict['data']['proficiency_level'], "Skilled")
        self.assertIsNotNone(response_dict['data']['uuid'])

        # 验证技能存在
        skill_uuid = response_dict['data']['uuid']
        get_response, get_status = self.service.get_companion_skill_by_uuid(skill_uuid)
        self.assertEqual(get_status, 200)
        self.assertEqual(get_response.get_json()['data']['uuid'], skill_uuid)

    def test_create_companion_skill_conflict(self):
        """测试创建已存在的技能"""
        skill_data = CompanionSkillCreateRequest(
            companion_id=self.dependencies['companion_id'],
            service_type_id=self.dependencies['service_type_id'],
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
        skill_data = CompanionSkillCreateRequest(
            companion_id=self.dependencies['companion_id'],
            service_type_id=self.dependencies['service_type_id'],
            proficiency_level="Skilled"
        )
        create_response, _ = self.service.create_companion_skill(skill_data)
        skill_uuid = create_response.get_json()['data']['uuid']
        
        response, status_code = self.service.get_companion_skill_by_uuids(
            self.dependencies['companion_uuid'], self.dependencies['service_type_uuid']
        )
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['data']['proficiency_level'], "Skilled")
        self.assertEqual(response_dict['data']['uuid'], skill_uuid)

    def test_get_companion_skill_by_uuid_success(self):
        """测试通过uuid成功获取技能"""
        skill_data = CompanionSkillCreateRequest(
            companion_id=self.dependencies['companion_id'],
            service_type_id=self.dependencies['service_type_id'],
            proficiency_level="Skilled"
        )
        create_response, _ = self.service.create_companion_skill(skill_data)
        skill_uuid = create_response.get_json()['data']['uuid']
        
        response, status_code = self.service.get_companion_skill_by_uuid(skill_uuid)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['data']['uuid'], skill_uuid)

    def test_update_companion_skill_by_uuids_success(self):
        """测试成功更新技能"""
        skill_data = CompanionSkillCreateRequest(
            companion_id=self.dependencies['companion_id'],
            service_type_id=self.dependencies['service_type_id'],
            proficiency_level="Skilled"
        )
        self.service.create_companion_skill(skill_data)
        
        update_data = CompanionSkillUpdateRequest(proficiency_level="Advanced")
        response, status_code = self.service.update_companion_skill_by_uuids(
            self.dependencies['companion_uuid'], self.dependencies['service_type_uuid'], update_data
        )
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['data']['proficiency_level'], "Advanced")

        # 验证更新结果
        get_response, _ = self.service.get_companion_skill_by_uuids(
            self.dependencies['companion_uuid'], self.dependencies['service_type_uuid']
        )
        self.assertEqual(get_response.get_json()['data']['proficiency_level'], "Advanced")

    def test_update_companion_skill_by_uuid_success(self):
        """测试通过uuid成功更新技能"""
        skill_data = CompanionSkillCreateRequest(
            companion_id=self.dependencies['companion_id'],
            service_type_id=self.dependencies['service_type_id'],
            proficiency_level="Skilled"
        )
        create_response, _ = self.service.create_companion_skill(skill_data)
        skill_uuid = create_response.get_json()['data']['uuid']
        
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
        skill_data = CompanionSkillCreateRequest(
            companion_id=self.dependencies['companion_id'],
            service_type_id=self.dependencies['service_type_id'],
            proficiency_level="Skilled"
        )
        self.service.create_companion_skill(skill_data)
        
        response, status_code = self.service.delete_companion_skill_by_uuids(
            self.dependencies['companion_uuid'], self.dependencies['service_type_uuid']
        )
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['message'], "技能删除成功")
        
        # 验证技能已被删除
        get_response, status_code = self.service.get_companion_skill_by_uuids(
            self.dependencies['companion_uuid'], self.dependencies['service_type_uuid']
        )
        self.assertEqual(status_code, 404)

    def test_delete_companion_skill_by_uuid_success(self):
        """测试通过uuid成功删除技能"""
        skill_data = CompanionSkillCreateRequest(
            companion_id=self.dependencies['companion_id'],
            service_type_id=self.dependencies['service_type_id'],
            proficiency_level="Skilled"
        )
        create_response, _ = self.service.create_companion_skill(skill_data)
        skill_uuid = create_response.get_json()['data']['uuid']
        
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
        # 创建第一个技能
        self.service.create_companion_skill(CompanionSkillCreateRequest(
            companion_id=self.dependencies['companion_id'],
            service_type_id=self.dependencies['service_type_id'],
            proficiency_level="Skilled"
        ))
        
        # 创建另一个服务类型和技能
        service_type_data = ServiceTypeCreateRequest(
            name="医疗陪护",
            description="医疗陪护服务"
        )
        service_type_response, _ = ServiceTypeService(self.session).create_service_type(service_type_data)
        new_service_type_id = service_type_response.get_json()['data']['id']
        
        self.service.create_companion_skill(CompanionSkillCreateRequest(
            companion_id=self.dependencies['companion_id'],
            service_type_id=new_service_type_id,
            proficiency_level="Advanced"
        ))
        
        # 获取所有技能
        response, status_code = self.service.get_all_companion_skills()
        self.assertEqual(status_code, 200)
        
        skills_dict = response.get_json()['data']
        skills = list(skills_dict.values())
        
        self.assertEqual(len(skills), 2)
        proficiency_levels = {skill['proficiency_level'] for skill in skills}
        self.assertEqual(proficiency_levels, {"Skilled", "Advanced"})

if __name__ == '__main__':
    unittest.main()