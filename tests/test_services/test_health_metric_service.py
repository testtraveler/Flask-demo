"""健康指标服务单元测试"""
import unittest
from datetime import datetime, timedelta, timezone
from app import create_app
from app.db import init_db, get_db_session, drop_db
from app.services.health_metric_service import HealthMetricService
from app.services.user_service import UserService
from app.services.user_role_service import UserRoleService
from app.services.device_registry_service import DeviceRegistryService
from app.schemas.health_metric_schema import (
    HealthMetricCreateRequest,
    HealthMetricUpdateRequest, 
)
from app.schemas.user_schema import UserCreateRequest
from app.schemas.user_role_schema import UserRoleCreateRequest
from app.schemas.device_registry_schema import DeviceRegistryCreateRequest

class TestHealthMetricService(unittest.TestCase):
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
        # 删除所有健康指标记录
        metrics = self.health_service.get_all_health_metrics()
        for metric in metrics:
            self.health_service.delete_health_metric(metric[0].get_json()['data']['uuid'])
        
        # 删除所有测试设备
        devices = self.device_service.get_all_devices()
        for device in devices:
            self.device_service.delete_device(device[0].get_json()['data']['uuid'])
            
        # 删除所有测试用户
        users = self.user_service.get_all_users()
        for user in users:
            self.user_service.delete_user(user[0].get_json()['data']['uuid'])
            
        # 删除所有测试角色
        roles = self.role_service.get_all_roles()
        for role in roles:
            self.role_service.delete_role(role[0].get_json()['data']['uuid'])

    def setUp(self):
        """为每个测试创建新会话和服务实例"""
        self.session = get_db_session()
        self.health_service = HealthMetricService(self.session)
        self.user_service = UserService(self.session)
        self.role_service = UserRoleService(self.session)
        self.device_service = DeviceRegistryService(self.session)
        self.cleanup_test_data()

        # 创建测试角色
        role_data = UserRoleCreateRequest(role_name="admin")
        role_response, _ = self.role_service.create_role(role_data)
        self.test_role_id = role_response.get_json()['data']['id']

        # 创建测试用户
        user_data = UserCreateRequest(
            user_role_id=self.test_role_id,
            password="Test@1234",
            full_name="测试用户",
            phone_number="13800138000",
            email="test@example.com"
        )
        user_response, _ = self.user_service.create_user(user_data)
        self.test_user_id = user_response.get_json()['data']['id']

        # 创建测试设备
        device_data = DeviceRegistryCreateRequest(
            user_id=self.test_user_id,
            device_name="测试设备",
            device_type="smart_watch",
            mac_address="00:1A:2B:3C:4D:5E"
        )
        device_response, _ = self.device_service.create_device(device_data)
        self.test_device_id = device_response.get_json()['data']['id']

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        self.session.close()

    def test_create_health_metric_success(self):
        """测试成功创建健康指标记录"""
        metric_data = HealthMetricCreateRequest(
            user_id=self.test_user_id,
            device_id=self.test_device_id,
            heart_rate=72,
            systolic_pressure=120,
            diastolic_pressure=80,
            fall_detected=False
        )
        response, status_code = self.health_service.create_health_metric(metric_data)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 201)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['message'], "健康指标记录创建成功")
        self.assertEqual(response_dict['data']['user_id'], self.test_user_id)
        self.assertEqual(response_dict['data']['heart_rate'], 72)
        self.assertEqual(response_dict['data']['systolic_pressure'], 120)
        self.assertEqual(response_dict['data']['diastolic_pressure'], 80)

    def test_get_health_metric_by_uuid(self):
        """测试根据UUID获取健康指标记录"""
        # 先创建健康指标记录
        metric_data = HealthMetricCreateRequest(
            user_id=self.test_user_id,
            device_id=self.test_device_id,
            heart_rate=72,
            systolic_pressure=120,
            diastolic_pressure=80,
            fall_detected=False
        )
        create_response, _ = self.health_service.create_health_metric(metric_data)
        metric_uuid = create_response.get_json()['data']['uuid']
        
        # 获取健康指标记录
        response, status_code = self.health_service.get_health_metric_by_uuid(metric_uuid)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['data']['heart_rate'], 72)
        self.assertEqual(response_dict['data']['systolic_pressure'], 120)

    def test_get_nonexistent_health_metric(self):
        """测试获取不存在的健康指标记录"""
        response, status_code = self.health_service.get_health_metric_by_uuid("00000000-0000-0000-0000-000000000000")
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 404)
        self.assertFalse(response_dict['success'])
        self.assertEqual(response_dict['message'], "未找到该健康指标记录, 请检查UUID是否正确")

    def test_update_health_metric(self):
        """测试更新健康指标记录"""
        # 先创建健康指标记录
        metric_data = HealthMetricCreateRequest(
            user_id=self.test_user_id,
            device_id=self.test_device_id,
            heart_rate=72,
            systolic_pressure=120,
            diastolic_pressure=80,
            fall_detected=False
        )
        create_response, _ = self.health_service.create_health_metric(metric_data)
        metric_uuid = create_response.get_json()['data']['uuid']
        
        # 更新健康指标记录
        update_data = HealthMetricUpdateRequest(
            heart_rate=75,
            systolic_pressure=125,
            diastolic_pressure=85,
            fall_detected=True
        )
        response, status_code = self.health_service.update_health_metric(metric_uuid, update_data)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['data']['heart_rate'], 75)
        self.assertEqual(response_dict['data']['systolic_pressure'], 125)
        self.assertEqual(response_dict['data']['fall_detected'], True)

    def test_delete_health_metric(self):
        """测试删除健康指标记录"""
        # 先创建健康指标记录
        metric_data = HealthMetricCreateRequest(
            user_id=self.test_user_id,
            device_id=self.test_device_id,
            heart_rate=72,
            systolic_pressure=120,
            diastolic_pressure=80,
            fall_detected=False
        )
        create_response, _ = self.health_service.create_health_metric(metric_data)
        metric_uuid = create_response.get_json()['data']['uuid']
        
        # 删除健康指标记录
        response, status_code = self.health_service.delete_health_metric(metric_uuid)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['message'], "健康指标记录删除成功")
        
        # 验证已删除
        response, status_code = self.health_service.get_health_metric_by_uuid(metric_uuid)
        self.assertEqual(status_code, 404)

    def test_get_all_health_metrics(self):
        """测试获取所有健康指标记录"""
        # 创建几个健康指标记录
        self.health_service.create_health_metric(HealthMetricCreateRequest(
            user_id=self.test_user_id,
            device_id=self.test_device_id,
            heart_rate=72,
            systolic_pressure=120,
            diastolic_pressure=80,
            fall_detected=False
        ))
        self.health_service.create_health_metric(HealthMetricCreateRequest(
            user_id=self.test_user_id,
            device_id=self.test_device_id,
            heart_rate=75,
            systolic_pressure=125,
            diastolic_pressure=85,
            fall_detected=True
        ))
        
        # 获取所有健康指标记录
        metrics = self.health_service.get_all_health_metrics()
        
        self.assertEqual(len(metrics), 2)
        self.assertEqual({m[0].get_json()['data']['heart_rate'] for m in metrics}, {72, 75})

if __name__ == '__main__':
    unittest.main()
