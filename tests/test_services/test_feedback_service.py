"""反馈服务单元测试"""
import unittest
from datetime import datetime, timedelta, timezone
from app import create_app
from app.db import init_db, get_db_session, drop_db
from app.services.feedback_service import FeedbackService
from app.services.user_service import UserService
from app.services.user_role_service import UserRoleService
from app.services.companion_service import CompanionService
from app.services.certification_service import CertificationService
from app.services.service_order_service import ServiceOrderService
from app.services.service_type_service import ServiceTypeService
from app.services.order_status_service import OrderStatusService
from app.schemas.feedback_schema import (
    FeedbackCreateRequest,
    FeedbackUpdateRequest, 
)
from app.schemas.user_schema import UserCreateRequest
from app.schemas.user_role_schema import UserRoleCreateRequest
from app.schemas.companion_schema import CompanionCreateRequest
from app.schemas.certification_schema import CertificationCreateRequest
from app.schemas.service_order_schema import ServiceOrderCreateRequest
from app.schemas.service_type_schema import ServiceTypeCreateRequest
from app.schemas.order_status_schema import OrderStatusCreateRequest

class TestFeedbackService(unittest.TestCase):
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
        # 删除所有反馈
        feedbacks = self.feedback_service.get_all_feedbacks()
        for feedback in feedbacks:
            self.feedback_service.delete_feedback(feedback[0].get_json()['data']['uuid'])
        
        # 删除所有订单
        orders = self.order_service.get_all_service_orders()
        for order in orders:
            self.order_service.delete_service_order(order[0].get_json()['data']['uuid'])

            
        # 删除所有服务类型
        service_types = self.service_type_service.get_all_service_types()
        for service_type in service_types:
            self.service_type_service.delete_service_type(service_type[0].get_json()['data']['uuid'])
        
        # 删除所有订单状态
        order_statuses = self.order_status_service.get_all_order_statuses()
        for order_status in order_statuses:
            self.order_status_service.delete_order_status(order_status[0].get_json()['data']['uuid'])
            
        # 删除所有陪伴者
        companions = self.companion_service.get_all_companions()
        for companion in companions:
            self.companion_service.delete_companion(companion[0].get_json()['data']['uuid'])
            
        # 删除所有认证
        certifications = self.cert_service.get_all_certifications()
        for certification in certifications:
            self.cert_service.delete_certification(certification[0].get_json()['data']['uuid'])
            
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
        self.feedback_service = FeedbackService(self.session)
        self.user_service = UserService(self.session)
        self.role_service = UserRoleService(self.session)
        self.companion_service = CompanionService(self.session)
        self.cert_service = CertificationService(self.session)
        self.order_service = ServiceOrderService(self.session)
        self.service_type_service = ServiceTypeService(self.session)
        self.order_status_service = OrderStatusService(self.session)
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

        # 创建认证
        cert_data = CertificationCreateRequest(
            name="测试认证",
            description="测试认证描述"
        )
        cert_response, _ = self.cert_service.create_certification(cert_data)
        self.cert_id = cert_response.get_json()['data']['id']

        # 创建陪伴者
        companion_data = CompanionCreateRequest(
            user_id=self.test_user_id,
            certification_id=self.cert_id
        )
        companion_response, _ = self.companion_service.create_companion(companion_data)
        self.companion_id = companion_response.get_json()['data']['id']

        # 创建服务类型
        service_type_data = ServiceTypeCreateRequest(
            name="日常陪伴",
            description="日常陪伴服务"
        )
        service_type_response, _ = self.service_type_service.create_service_type(service_type_data)
        self.service_type_id = service_type_response.get_json()['data']['id']

        # 创建订单状态
        order_status_data = OrderStatusCreateRequest(status="completed")
        order_status_response, _ = self.order_status_service.create_order_status(order_status_data)
        self.order_status_id = order_status_response.get_json()['data']['id']

        # 创建服务订单
        order_data = ServiceOrderCreateRequest(
            customer_id=self.test_user_id,
            companion_id=self.companion_id,
            service_type_id=self.service_type_id,
            order_status_id=self.order_status_id,
            scheduled_time=datetime.now(timezone.utc) + timedelta(days=1),
            duration_minutes=60,
            address="测试地址"
        )
        order_response, _ = self.order_service.create_service_order(order_data)
        self.order_id = order_response.get_json()['data']['id']

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        self.session.close()

    def test_create_feedback_success(self):
        """测试成功创建反馈"""
        feedback_data = FeedbackCreateRequest(
            user_id=self.test_user_id,
            companion_id=self.companion_id,
            order_id=self.order_id,
            rating=5,
            comment="服务非常好"
        )
        response, status_code = self.feedback_service.create_feedback(feedback_data)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 201)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['message'], "反馈创建成功")
        self.assertEqual(response_dict['data']['order_id'], self.order_id)
        self.assertEqual(response_dict['data']['rating'], 5)
        self.assertEqual(response_dict['data']['comment'], "服务非常好")

    def test_get_feedback_by_uuid(self):
        """测试根据UUID获取反馈"""
        # 先创建反馈
        feedback_data = FeedbackCreateRequest(
            user_id=self.test_user_id,
            companion_id=self.companion_id,
            order_id=self.order_id,
            rating=5,
            comment="服务非常好"
        )
        create_response, _ = self.feedback_service.create_feedback(feedback_data)
        feedback_uuid = create_response.get_json()['data']['uuid']
        
        # 获取反馈
        response, status_code = self.feedback_service.get_feedback_by_uuid(feedback_uuid)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['data']['rating'], 5)
        self.assertEqual(response_dict['data']['comment'], "服务非常好")

    def test_get_nonexistent_feedback(self):
        """测试获取不存在的反馈"""
        response, status_code = self.feedback_service.get_feedback_by_uuid("00000000-0000-0000-0000-000000000000")
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 404)
        self.assertFalse(response_dict['success'])
        self.assertEqual(response_dict['message'], "未找到该反馈, 请检查UUID是否正确")

    def test_update_feedback(self):
        """测试更新反馈信息"""
        # 先创建反馈
        feedback_data = FeedbackCreateRequest(
            user_id=self.test_user_id,
            companion_id=self.companion_id,
            order_id=self.order_id,
            rating=5,
            comment="服务非常好"
        )
        create_response, _ = self.feedback_service.create_feedback(feedback_data)
        feedback_uuid = create_response.get_json()['data']['uuid']
        
        # 更新反馈
        update_data = FeedbackUpdateRequest(
            rating=4,
            comment="服务有所改善"
        )
        response, status_code = self.feedback_service.update_feedback(feedback_uuid, update_data)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['data']['rating'], 4)
        self.assertEqual(response_dict['data']['comment'], "服务有所改善")

    def test_delete_feedback(self):
        """测试删除反馈"""
        # 先创建反馈
        feedback_data = FeedbackCreateRequest(
            user_id=self.test_user_id,
            companion_id=self.companion_id,
            order_id=self.order_id,
            rating=5,
            comment="服务非常好"
        )
        create_response, _ = self.feedback_service.create_feedback(feedback_data)
        feedback_uuid = create_response.get_json()['data']['uuid']
        
        # 删除反馈
        response, status_code = self.feedback_service.delete_feedback(feedback_uuid)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['message'], "反馈删除成功")
        
        # 验证已删除
        response, status_code = self.feedback_service.get_feedback_by_uuid(feedback_uuid)
        self.assertEqual(status_code, 404)

    def test_get_all_feedbacks(self):
        """测试获取所有反馈"""
        # 创建几个反馈
        self.feedback_service.create_feedback(FeedbackCreateRequest(
            user_id=self.test_user_id,
            companion_id=self.companion_id,
            order_id=self.order_id,
            rating=5,
            comment="服务非常好"
        ))
        
        order_data = ServiceOrderCreateRequest(
            customer_id=self.test_user_id,
            companion_id=self.companion_id,
            service_type_id=self.service_type_id,
            order_status_id=self.order_status_id,
            scheduled_time=datetime.now(timezone.utc) + timedelta(days=2),
            duration_minutes=60,
            address="测试地址2"
        )
        order_response, _ = self.order_service.create_service_order(order_data)
        
        self.feedback_service.create_feedback(FeedbackCreateRequest(
            user_id=self.test_user_id,
            companion_id=self.companion_id,
            order_id=order_response.get_json()['data']['id'],
            rating=4,
            comment="服务不错"
        ))
        
        # 获取所有反馈
        feedbacks = self.feedback_service.get_all_feedbacks()
        
        self.assertEqual(len(feedbacks), 2)
        self.assertEqual({f[0].get_json()['data']['rating'] for f in feedbacks}, {4, 5})


if __name__ == '__main__':
    unittest.main()
