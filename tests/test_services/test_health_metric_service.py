"""健康指标服务单元测试"""
import unittest
import random
from datetime import datetime, timedelta, timezone
from uuid import uuid4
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
        
    def cleanup_health_metrics(self):
        """删除所有健康指标记录"""
        try:
            response, _ = self.health_service.get_all_health_metrics()
            metrics_dict = response.get_json()['data']
            
            for metric in metrics_dict.values():
                metric_uuid = metric['uuid']
                self.health_service.delete_health_metric(metric_uuid)
        except Exception as e:
            print(f"清理健康指标记录时出错: {e}")

    def cleanup_devices(self):
        """删除所有设备记录"""
        try:
            response, _ = self.device_service.get_all_devices()
            devices_dict = response.get_json()['data']
            
            for device in devices_dict.values():
                device_uuid = device['uuid']
                self.device_service.delete_device(device_uuid)
        except Exception as e:
            print(f"清理设备记录时出错: {e}")

    def cleanup_users(self):
        """删除所有用户记录"""
        try:
            response, _ = self.user_service.get_all_users()
            users_dict = response.get_json()['data']
            
            for user in users_dict.values():
                user_uuid = user['uuid']
                self.user_service.delete_user(user_uuid)
        except Exception as e:
            print(f"清理用户记录时出错: {e}")

    def cleanup_roles(self):
        """删除所有角色记录"""
        try:
            response, _ = self.role_service.get_all_roles()
            roles_dict = response.get_json()['data']
            
            for role in roles_dict.values():
                role_uuid = role['uuid']
                self.role_service.delete_role(role_uuid)
        except Exception as e:
            print(f"清理角色记录时出错: {e}")

    def cleanup_dependencies(self):
        """按正确顺序清理所有依赖项"""
        self.cleanup_health_metrics()
        self.cleanup_devices()
        self.cleanup_users()
        self.cleanup_roles()

    def create_dependencies(self):
        """创建测试所需的依赖项（角色、用户、设备）"""
        unique_id = uuid4().hex[:8]
        
        # 创建用户角色 (使用有效角色名称)
        role_service = UserRoleService(self.session)
        role_name = "admin"
        role_data = UserRoleCreateRequest(role_name=role_name)
        
        # 检查角色是否已存在 - 使用get_all_roles方法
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
        user_service = UserService(self.session)
        
        # 生成有效的11位手机号（以138开头，后跟8位随机数字）
        phone_suffix = ''.join([str(random.randint(0, 9)) for _ in range(8)])
        phone_number = f"138{phone_suffix}"
        
        user_data = UserCreateRequest(
            user_role_id=role_id,
            password="Test@1234",
            full_name="测试用户",
            phone_number=phone_number,
            email=f"test_{unique_id}@example.com"
        )
        
        # 创建用户
        user_response, status_code = user_service.create_user(user_data)
        if status_code != 201:
            # 尝试清理并重新创建
            self.cleanup_users()
            user_response, status_code = user_service.create_user(user_data)
        
        self.assertEqual(status_code, 201, "用户创建失败")
        user_id = user_response.get_json()['data']['id']
        
        # 创建设备
        device_service = DeviceRegistryService(self.session)
        device_data = DeviceRegistryCreateRequest(
            user_id=user_id,
            device_name="测试设备",
            device_type="smart_watch",
            mac_address=f"00:1A:2B:3C:4D:{unique_id[:2].upper()}"
        )
        
        device_response, status_code = device_service.create_device(device_data)
        self.assertEqual(status_code, 201, "设备创建失败")
        device_id = device_response.get_json()['data']['id']
        
        return {
            'role_id': role_id,
            'user_id': user_id,
            'device_id': device_id
        }

    def setUp(self):
        """为每个测试创建新会话、服务实例和依赖项"""
        self.session = get_db_session()
        self.health_service = HealthMetricService(self.session)
        self.user_service = UserService(self.session)
        self.role_service = UserRoleService(self.session)
        self.device_service = DeviceRegistryService(self.session)
        
        # 清理之前的测试数据
        self.cleanup_dependencies()
        
        # 创建新的测试依赖项
        self.dependencies = self.create_dependencies()

    def tearDown(self):
        """回滚并关闭会话，清理所有依赖项"""
        self.session.rollback()
        self.session.close()
        self.cleanup_dependencies()

    def test_create_health_metric_success(self):
        """测试成功创建健康指标记录"""
        metric_data = HealthMetricCreateRequest(
            user_id=self.dependencies['user_id'],
            device_id=self.dependencies['device_id'],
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
        self.assertEqual(response_dict['data']['user_id'], self.dependencies['user_id'])
        self.assertEqual(response_dict['data']['heart_rate'], 72)
        self.assertEqual(response_dict['data']['systolic_pressure'], 120)
        self.assertEqual(response_dict['data']['diastolic_pressure'], 80)

    def test_get_health_metric_by_uuid(self):
        """测试根据UUID获取健康指标记录"""
        # 先创建健康指标记录
        metric_data = HealthMetricCreateRequest(
            user_id=self.dependencies['user_id'],
            device_id=self.dependencies['device_id'],
            heart_rate=72,
            systolic_pressure=120,
            diastolic_pressure=80,
            fall_detected=False
        )
        create_response, status_code = self.health_service.create_health_metric(metric_data)
        self.assertEqual(status_code, 201, "创建健康指标记录失败")
        
        create_data = create_response.get_json()
        metric_uuid = create_data['data']['uuid']
        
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
            user_id=self.dependencies['user_id'],
            device_id=self.dependencies['device_id'],
            heart_rate=72,
            systolic_pressure=120,
            diastolic_pressure=80,
            fall_detected=False
        )
        create_response, status_code = self.health_service.create_health_metric(metric_data)
        self.assertEqual(status_code, 201, "创建健康指标记录失败")
        
        create_data = create_response.get_json()
        metric_uuid = create_data['data']['uuid']
        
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
            user_id=self.dependencies['user_id'],
            device_id=self.dependencies['device_id'],
            heart_rate=72,
            systolic_pressure=120,
            diastolic_pressure=80,
            fall_detected=False
        )
        create_response, status_code = self.health_service.create_health_metric(metric_data)
        self.assertEqual(status_code, 201, "创建健康指标记录失败")
        
        create_data = create_response.get_json()
        metric_uuid = create_data['data']['uuid']
        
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
            user_id=self.dependencies['user_id'],
            device_id=self.dependencies['device_id'],
            heart_rate=72,
            systolic_pressure=120,
            diastolic_pressure=80,
            fall_detected=False
        ))
        self.health_service.create_health_metric(HealthMetricCreateRequest(
            user_id=self.dependencies['user_id'],
            device_id=self.dependencies['device_id'],
            heart_rate=75,
            systolic_pressure=125,
            diastolic_pressure=85,
            fall_detected=True
        ))
        
        # 获取所有健康指标记录
        response, status_code = self.health_service.get_all_health_metrics()
        self.assertEqual(status_code, 200, "获取所有健康指标记录失败")
        
        metrics_dict = response.get_json()['data']
        metrics = list(metrics_dict.values())
        
        self.assertEqual(len(metrics), 2)
        heart_rates = {metric['heart_rate'] for metric in metrics}
        self.assertEqual(heart_rates, {72, 75})

if __name__ == '__main__':
    unittest.main()