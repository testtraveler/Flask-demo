"""服务类型服务单元测试"""
import unittest
from app import create_app
from app.db import init_db, get_db_session, drop_db
from app.services.service_type_service import ServiceTypeService
from app.schemas.service_type_schema import (
    ServiceTypeCreateRequest,
    ServiceTypeUpdateRequest,
)

class TestServiceTypeService(unittest.TestCase):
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
        
    def cleanup_service_types(self):
        """删除所有服务类型"""
        responses = self.service.get_all_service_types()
        for response, _ in responses:
            response_data = response.get_json()['data']
            delete_response, _ = self.service.delete_service_type(response_data['uuid'])
            self.assertEqual(delete_response.get_json()['success'], True)

    def setUp(self):
        """为每个测试创建新会话和服务实例"""
        self.session = get_db_session()
        self.service = ServiceTypeService(self.session)
        # 确保测试前表是空的
        self.cleanup_service_types()

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        self.session.close()

    def test_create_service_type_success(self):
        """测试成功创建服务类型"""
        service_type_data = ServiceTypeCreateRequest(
            name="日常陪伴",
            description="提供日常陪伴服务"
        )
        response, status_code = self.service.create_service_type(service_type_data)
        response_data = response.get_json()
        
        self.assertEqual(status_code, 201)
        self.assertTrue(response_data['success'])
        self.assertEqual(response_data['message'], "服务类型创建成功")
        self.assertEqual(response_data['data']['name'], "日常陪伴")
        self.assertEqual(response_data['data']['description'], "提供日常陪伴服务")
        self.assertIsNotNone(response_data['data']['id'])

    def test_create_service_type_duplicate(self):
        """测试创建重复服务类型"""
        # 先创建一个服务类型
        service_type_data = ServiceTypeCreateRequest(
            name="日常陪伴"
        )
        self.service.create_service_type(service_type_data)
        
        # 尝试创建重复服务类型
        response, status_code = self.service.create_service_type(service_type_data)
        response_data = response.get_json()
        
        self.assertEqual(status_code, 409)
        self.assertFalse(response_data['success'])
        self.assertEqual(response_data['message'], "该服务类型已存在")

    def test_get_service_type_by_uuid_success(self):
        """测试成功获取服务类型"""
        # 先创建一个服务类型
        service_type_data = ServiceTypeCreateRequest(
            name="医疗陪护",
            description="提供医疗陪护服务"
        )
        create_response, _ = self.service.create_service_type(service_type_data)
        create_data = create_response.get_json()
        type_uuid = create_data['data']['uuid']
        
        # 获取服务类型
        response, status_code = self.service.get_service_type_by_uuid(type_uuid)
        response_data = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_data['success'])
        self.assertEqual(response_data['data']['name'], "医疗陪护")
        self.assertEqual(response_data['data']['description'], "提供医疗陪护服务")

    def test_get_service_type_by_uuid_not_found(self):
        """测试获取不存在的服务类型"""
        response, status_code = self.service.get_service_type_by_uuid("00000000-0000-0000-0000-000000000000")
        response_data = response.get_json()
        
        self.assertEqual(status_code, 404)
        self.assertFalse(response_data['success'])
        self.assertEqual(response_data['message'], "未找到该服务类型, 请检查UUID是否正确")

    def test_update_service_type_success(self):
        """测试成功更新服务类型"""
        # 先创建一个服务类型
        service_type_data = ServiceTypeCreateRequest(
            name="家政服务"
        )
        create_response, _ = self.service.create_service_type(service_type_data)
        create_data = create_response.get_json()
        type_uuid = create_data['data']['uuid']
        
        # 更新服务类型
        update_data = ServiceTypeUpdateRequest(
            name="代购服务",
            description="提供代购服务"
        )
        response, status_code = self.service.update_service_type(type_uuid, update_data)
        response_data = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_data['success'])
        self.assertEqual(response_data['data']['name'], "代购服务")
        self.assertEqual(response_data['data']['description'], "提供代购服务")
        self.assertEqual(response_data['message'], "服务类型更新成功")

    def test_update_service_type_duplicate_name(self):
        """测试更新为重复服务类型名"""
        # 创建两个服务类型
        self.service.create_service_type(ServiceTypeCreateRequest(name="日常陪伴"))
        st2_response, _ = self.service.create_service_type(ServiceTypeCreateRequest(name="医疗陪护"))
        st2_data = st2_response.get_json()
        
        # 尝试将第二个服务类型更新为"日常陪伴"
        update_data = ServiceTypeUpdateRequest(name="日常陪伴")
        response, status_code = self.service.update_service_type(st2_data['data']['uuid'], update_data)
        response_data = response.get_json()
        
        self.assertEqual(status_code, 409)
        self.assertFalse(response_data['success'])
        self.assertEqual(response_data['message'], "该服务类型名称已被使用")

    def test_delete_service_type_success(self):
        """测试成功删除服务类型"""
        # 先创建一个服务类型
        service_type_data = ServiceTypeCreateRequest(
            name="其他"
        )
        create_response, _ = self.service.create_service_type(service_type_data)
        create_data = create_response.get_json()
        type_uuid = create_data['data']['uuid']
        
        # 删除服务类型
        response, status_code = self.service.delete_service_type(type_uuid)
        response_data = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_data['success'])
        self.assertEqual(response_data['message'], "服务类型删除成功")
        
        # 验证服务类型已被删除
        get_response, status_code = self.service.get_service_type_by_uuid(type_uuid)
        get_data = get_response.get_json()
        self.assertEqual(status_code, 404)
        self.assertFalse(get_data['success'])

    def test_get_all_service_types(self):
        """测试获取所有服务类型"""
        # 创建几个服务类型
        self.service.create_service_type(ServiceTypeCreateRequest(name="日常陪伴"))
        self.service.create_service_type(ServiceTypeCreateRequest(name="医疗陪护"))
        self.service.create_service_type(ServiceTypeCreateRequest(name="代购服务"))
        
        # 获取所有服务类型
        responses = self.service.get_all_service_types()
        
        self.assertEqual(len(responses), 3)
        names = {r.get_json()['data']['name'] for r, _ in responses}
        self.assertEqual(names, {"日常陪伴", "医疗陪护", "代购服务"})

    def test_service_type_name_validation(self):
        """测试服务类型名称验证"""
        # 测试空名称
        with self.assertRaises(ValueError):
            ServiceTypeCreateRequest(name="")

        # 测试过长名称
        with self.assertRaises(ValueError):
            ServiceTypeCreateRequest(name="a"*51)

if __name__ == '__main__':
    unittest.main()
