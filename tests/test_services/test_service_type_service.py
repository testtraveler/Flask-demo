"""服务类型服务单元测试"""
import unittest
from app import create_app
from app.db import init_db, get_db_session, drop_db
from app.services.service_type_service import ServiceTypeService
from app.schemas.service_type_schema import (
    ServiceTypeCreate,
    ServiceTypeUpdate, 
    ServiceTypeRead,
    ServiceTypeResponse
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
        """使用ServiceTypeService删除所有服务类型"""
        service_types = self.service.get_all_service_types()
        for st in service_types:
            delete_response, _ = self.service.delete_service_type(st.uuid)
            delete_response = delete_response.get_json()
            self.assertTrue(delete_response['success'])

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
        service_type_data = ServiceTypeCreate.model_validate({
            "name": "日常陪伴"
        })
        response, status_code = self.service.create_service_type(service_type_data)
        response_dict = response.get_json()
        response_obj = ServiceTypeResponse.model_validate(response_dict)
        
        self.assertEqual(status_code, 201)
        self.assertTrue(response_obj.success)
        self.assertEqual(response_obj.message, "服务类型创建成功")
        self.assertEqual(response_obj.data['name'], "日常陪伴")
        self.assertIsNotNone(response_obj.data['uuid'])

    def test_get_service_type_by_uuid_success(self):
        """测试成功获取服务类型"""
        # 先创建一个服务类型
        service_type_data = ServiceTypeCreate.model_validate({
            "name": "医疗陪护"
        })
        create_response, _ = self.service.create_service_type(service_type_data)
        create_response = create_response.get_json()
        type_uuid = create_response['data']['uuid']
        
        # 获取服务类型
        response, status_code = self.service.get_service_type_by_uuid(type_uuid)
        response_dict = response.get_json()
        response_obj = ServiceTypeResponse.model_validate(response_dict)
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_obj.success)
        self.assertEqual(response_obj.data['name'], "医疗陪护")

    def test_get_service_type_by_uuid_not_found(self):
        """测试获取不存在的服务类型"""
        response, status_code = self.service.get_service_type_by_uuid("00000000-0000-0000-0000-000000000000")
        response = response.get_json()
        
        self.assertEqual(status_code, 404)
        self.assertFalse(response['success'])
        self.assertEqual(response['message'], "未找到该服务类型, 请检查UUID是否正确")

    def test_update_service_type_success(self):
        """测试成功更新服务类型"""
        # 先创建一个服务类型
        service_type_data = ServiceTypeCreate.model_validate({
            "name": "家政服务"
        })
        create_response, _ = self.service.create_service_type(service_type_data)
        create_response = create_response.get_json()
        
        type_uuid = create_response['data']['uuid']
        
        # 更新服务类型
        update_data = ServiceTypeUpdate.model_validate({
            "name": "代购服务"
        })
        response, status_code = self.service.update_service_type(type_uuid, update_data)
        response_dict = response.get_json()
        response_obj = ServiceTypeResponse.model_validate(response_dict)
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_obj.success)
        self.assertEqual(response_obj.data['name'], "代购服务")
        self.assertEqual(response_obj.message, "服务类型更新成功")

    def test_delete_service_type_success(self):
        """测试成功删除服务类型"""
        # 先创建一个服务类型
        service_type_data = ServiceTypeCreate.model_validate({
            "name": "其他"
        })
        create_response, _ = self.service.create_service_type(service_type_data)
        create_response = create_response.get_json()
        type_uuid = create_response['data']['uuid']
        
        # 删除服务类型
        response, status_code = self.service.delete_service_type(type_uuid)
        
        self.assertEqual(status_code, 200)
        response_dict = response.get_json()
        response_obj = ServiceTypeResponse.model_validate(response_dict)
        self.assertTrue(response_obj.success)
        self.assertEqual(response_obj.message, "服务类型删除成功")
        
        # 验证服务类型已被删除
        get_response, status_code = self.service.get_service_type_by_uuid(type_uuid)
        get_response = get_response.get_json()
        self.assertEqual(status_code, 404)
        self.assertFalse(get_response['success'])

    def test_get_all_service_types(self):
        """测试获取所有服务类型"""
        # 创建几个服务类型
        self.service.create_service_type(ServiceTypeCreate.model_validate({
            "name": "日常陪伴"
        }))
        self.service.create_service_type(ServiceTypeCreate.model_validate({
            "name": "医疗陪护"
        }))
        
        # 获取所有服务类型
        service_types = self.service.get_all_service_types()
        
        self.assertEqual(len(service_types), 2)
        self.assertEqual({st.name for st in service_types}, {"日常陪伴", "医疗陪护"})
        self.assertTrue(all(isinstance(st, ServiceTypeRead) for st in service_types))

if __name__ == '__main__':
    unittest.main()
