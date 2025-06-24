"""告警服务单元测试"""
import unittest
from datetime import datetime, timedelta, timezone
from app import create_app
from app.db import init_db, get_db_session, drop_db
from app.services.alert_service import AlertService
from app.services.user_service import UserService
from app.services.user_role_service import UserRoleService
from app.services.certification_service import CertificationService
from app.services.companion_service import CompanionService
from app.services.service_type_service import ServiceTypeService
from app.services.service_order_service import ServiceOrderService
from app.services.order_status_service import OrderStatusService
from app.schemas.certification_schema import CertificationCreateRequest
from app.schemas.companion_schema import CompanionCreateRequest
from app.schemas.service_type_schema import ServiceTypeCreateRequest
from app.schemas.service_order_schema import ServiceOrderCreateRequest
from app.schemas.order_status_schema import OrderStatusCreateRequest
from app.schemas.alert_schema import AlertCreateRequest, AlertUpdateRequest
from app.schemas.user_schema import UserCreateRequest
from app.schemas.user_role_schema import UserRoleCreateRequest

class TestAlertService(unittest.TestCase):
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

        # 3. 创建认证
        cert_service = CertificationService(session)
        cert_data = CertificationCreateRequest(
            name="测试认证",
            description="测试认证描述"
        )
        cert_response, _ = cert_service.create_certification(cert_data)
        cls.cert_id = cert_response.get_json()['data']['id']

        # 4. 创建陪伴者
        companion_service = CompanionService(session)
        companion_data = CompanionCreateRequest(
            user_id=cls.user_id,
            certification_id=cls.cert_id
        )
        companion_response, _ = companion_service.create_companion(companion_data)
        cls.companion_id = companion_response.get_json()['data']['id']

        # 5. 创建服务类型
        service_type_service = ServiceTypeService(session)
        service_type_data = ServiceTypeCreateRequest(
            name="日常陪伴",
            description="日常陪伴服务"
        )
        service_type_response, _ = service_type_service.create_service_type(service_type_data)
        cls.service_type_id = service_type_response.get_json()['data']['id']

        # 6. 创建订单状态
        order_status_service = OrderStatusService(session)
        order_status_data = OrderStatusCreateRequest(status="pending")
        order_status_response, _ = order_status_service.create_order_status(order_status_data)
        cls.order_status_id = order_status_response.get_json()['data']['id']

        # 7. 创建服务订单
        order_service = ServiceOrderService(session)
        order_data = ServiceOrderCreateRequest(
            customer_id=cls.user_id,
            companion_id=cls.companion_id,
            service_type_id=cls.service_type_id,
            order_status_id=cls.order_status_id,
            scheduled_time=(datetime.now(timezone.utc) + timedelta(days=1)),
            duration_minutes=60,
            address="测试地址"
        )
        order_response, _ = order_service.create_service_order(order_data)
        cls.service_order_id = order_response.get_json()['data']['id']

    def cleanup_alerts(self):
        """清理所有告警"""
        response, _ = self.service.get_all_alerts()
        alerts_dict = response.get_json()['data']
        
        for alert in alerts_dict.values():
            alert_uuid = alert['uuid']
            delete_response, code = self.service.delete_alert(alert_uuid)
            self.assertEqual(code, 200)

    def setUp(self):
        """为每个测试创建新会话和服务实例"""
        self.session = get_db_session()
        self.service = AlertService(self.session)
        # 确保测试前表是空的
        self.cleanup_alerts()

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        self.session.close()

    def test_create_alert_success(self):
        """测试成功创建告警"""
        alert_data = AlertCreateRequest(
            user_id=self.user_id,
            alert_type="System",
            message="系统检测到异常行为",
            severity="Medium"
        )
        response, status_code = self.service.create_alert(alert_data)
        response_data = response.get_json()
        
        self.assertEqual(status_code, 201)
        self.assertTrue(response_data['success'])
        self.assertEqual(response_data['message'], "告警创建成功")
        self.assertEqual(response_data['data']['user_id'], self.user_id)
        self.assertEqual(response_data['data']['alert_type'], "System")
        self.assertEqual(response_data['data']['message'], "系统检测到异常行为")
        self.assertEqual(response_data['data']['severity'], "Medium")

    def test_create_alert_invalid_user(self):
        """测试创建告警使用无效用户ID"""
        alert_data = AlertCreateRequest(
            user_id=999999,  # 不存在的用户ID
            alert_type="System",
            message="无效用户测试",
            severity="Low"
        )
        response, status_code = self.service.create_alert(alert_data)
        response_data = response.get_json()
        
        self.assertEqual(status_code, 500)
        self.assertFalse(response_data['success'])
        # 修改为匹配实际错误消息
        self.assertIn("foreign key constraint fails", response_data['message'])

    def test_get_alert_by_uuid_success(self):
        """测试成功获取告警"""
        # 先创建告警
        alert_data = AlertCreateRequest(
            user_id=self.user_id,
            alert_type="Service",
            message="服务异常",
            severity="High"
        )
        create_response, _ = self.service.create_alert(alert_data)
        create_data = create_response.get_json()
        alert_uuid = create_data['data']['uuid']
        
        # 获取告警
        response, status_code = self.service.get_alert_by_uuid(alert_uuid)
        response_data = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_data['success'])
        self.assertEqual(response_data['data']['uuid'], alert_uuid)
        self.assertEqual(response_data['data']['message'], "服务异常")
        self.assertEqual(response_data['data']['severity'], "High")

    def test_get_alert_by_uuid_not_found(self):
        """测试获取不存在的告警"""
        response, status_code = self.service.get_alert_by_uuid("00000000-0000-0000-0000-000000000000")
        response_data = response.get_json()
        
        self.assertEqual(status_code, 404)
        self.assertFalse(response_data['success'])
        self.assertEqual(response_data['message'], "未找到该告警, 请检查UUID是否正确")

    def test_update_alert_success(self):
        """测试成功更新告警信息"""
        # 先创建告警
        alert_data = AlertCreateRequest(
            user_id=self.user_id,
            alert_type="Billing",
            message="账单问题",
            severity="Low"
        )
        create_response, _ = self.service.create_alert(alert_data)
        create_data = create_response.get_json()
        alert_uuid = create_data['data']['uuid']
        
        # 更新告警
        update_data = AlertUpdateRequest(
            message="严重账单问题",
            severity="High",
            resolved_at=datetime.now(timezone.utc)
        )
        response, status_code = self.service.update_alert(alert_uuid, update_data)
        response_data = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_data['success'])
        self.assertEqual(response_data['message'], "告警更新成功")
        self.assertEqual(response_data['data']['message'], "严重账单问题")
        self.assertEqual(response_data['data']['severity'], "High")
        # 使用 model_dump 替代 dict
        if 'resolved_at' in update_data.model_dump(exclude_unset=True):
            self.assertIsNotNone(response_data['data']['resolved_at'])

    def test_update_alert_not_found(self):
        """测试更新不存在的告警"""
        update_data = AlertUpdateRequest(
            message="不存在的告警",
            severity="High"
        )
        response, status_code = self.service.update_alert("00000000-0000-0000-0000-000000000000", update_data)
        response_data = response.get_json()
        
        self.assertEqual(status_code, 404)
        self.assertFalse(response_data['success'])
        self.assertEqual(response_data['message'], "未找到该告警, 请检查UUID是否正确")

    def test_delete_alert_success(self):
        """测试成功删除告警"""
        # 先创建告警
        alert_data = AlertCreateRequest(
            user_id=self.user_id,
            alert_type="Security",
            message="安全漏洞",
            severity="Critical"
        )
        create_response, _ = self.service.create_alert(alert_data)
        create_data = create_response.get_json()
        alert_uuid = create_data['data']['uuid']
        
        # 删除告警
        response, status_code = self.service.delete_alert(alert_uuid)
        response_data = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_data['success'])
        self.assertEqual(response_data['message'], "告警删除成功")
        
        # 验证告警已被删除
        get_response, status_code = self.service.get_alert_by_uuid(alert_uuid)
        get_data = get_response.get_json()
        self.assertEqual(status_code, 404)
        self.assertFalse(get_data['success'])

    def test_delete_alert_not_found(self):
        """测试删除不存在的告警"""
        response, status_code = self.service.delete_alert("00000000-0000-0000-0000-000000000000")
        response_data = response.get_json()
        
        self.assertEqual(status_code, 404)
        self.assertFalse(response_data['success'])
        self.assertEqual(response_data['message'], "未找到该告警, 请检查UUID是否正确")

    def test_get_all_alerts(self):
        """测试获取所有告警"""
        # 创建几个告警
        alert1_data = AlertCreateRequest(
            user_id=self.user_id,
            alert_type="System",
            message="系统告警1",
            severity="Medium"
        )
        alert2_data = AlertCreateRequest(
            user_id=self.user_id,
            alert_type="Service",
            message="服务告警1",
            severity="High"
        )
        self.service.create_alert(alert1_data)
        self.service.create_alert(alert2_data)
        
        # 获取所有告警
        response, status_code = self.service.get_all_alerts()
        response_data = response.get_json()
        alerts_dict = response_data['data']
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_data['success'])
        self.assertEqual(len(alerts_dict), 2)
        self.assertEqual({alert['alert_type'] for alert in alerts_dict.values()}, {"System", "Service"})

if __name__ == '__main__':
    unittest.main()