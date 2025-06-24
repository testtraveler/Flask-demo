# tests/test_services/test_service_order_service.py
import unittest
from datetime import datetime, timedelta, timezone
from app import create_app
from app.db import init_db, get_db_session, drop_db
from app.services.service_order_service import ServiceOrderService
from app.services.user_role_service import UserRoleService
from app.services.user_service import UserService
from app.services.certification_service import CertificationService
from app.services.companion_service import CompanionService
from app.services.service_type_service import ServiceTypeService
from app.services.order_status_service import OrderStatusService
from app.schemas.service_order_schema import (
    ServiceOrderCreateRequest,
    ServiceOrderUpdateRequest,
)
from app.schemas.user_role_schema import UserRoleCreateRequest
from app.schemas.user_schema import UserCreateRequest
from app.schemas.companion_schema import CompanionCreateRequest
from app.schemas.certification_schema import CertificationCreateRequest
from app.schemas.service_type_schema import ServiceTypeCreateRequest
from app.schemas.order_status_schema import OrderStatusCreateRequest


class TestServiceOrderService(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """设置测试应用和数据库"""
        cls.app = create_app('testing')
        cls.app_context = cls.app.app_context()
        cls.app_context.push()
        drop_db(cls.app)
        init_db(cls.app)
        cls.db_session = get_db_session()

    @classmethod
    def tearDownClass(cls):
        """清理测试数据库"""
        cls.db_session.close()
        drop_db(cls.app)
        cls.app_context.pop()

    def create_dependencies(self):
        """创建所有测试依赖项"""
        session = self.session
        
        # 1. 创建用户角色
        role_service = UserRoleService(session)
        role_data = UserRoleCreateRequest(role_name="admin")
        role_response, _ = role_service.create_role(role_data)
        role_id = role_response.get_json()['data']['id']

        # 2. 创建用户
        user_service = UserService(session)
        user_data = UserCreateRequest(
            user_role_id=role_id,
            password="Test@1234",
            full_name="测试用户",
            phone_number="13800138000",
            email="test@example.com"
        )
        user_response, _ = user_service.create_user(user_data)
        user_id = user_response.get_json()['data']['id']

        # 3. 创建认证
        cert_service = CertificationService(session)
        cert_data = CertificationCreateRequest(
            name="测试认证",
            description="测试认证描述"
        )
        cert_response, _ = cert_service.create_certification(cert_data)
        cert_id = cert_response.get_json()['data']['id']

        # 4. 创建陪伴者
        companion_service = CompanionService(session)
        companion_data = CompanionCreateRequest(
            user_id=user_id,
            certification_id=cert_id
        )
        companion_response, _ = companion_service.create_companion(companion_data)
        companion_id = companion_response.get_json()['data']['id']

        # 5. 创建服务类型
        service_type_service = ServiceTypeService(session)
        service_type_data = ServiceTypeCreateRequest(
            name="日常陪伴",
            description="日常陪伴服务"
        )
        service_type_response, _ = service_type_service.create_service_type(service_type_data)
        service_type_id = service_type_response.get_json()['data']['id']

        # 6. 创建订单状态
        order_status_service = OrderStatusService(session)
        order_status_data = OrderStatusCreateRequest(status="pending")
        order_status_response, _ = order_status_service.create_order_status(order_status_data)
        order_status_id = order_status_response.get_json()['data']['id']

        return {
            'user_id': user_id,
            'companion_id': companion_id,
            'service_type_id': service_type_id,
            'order_status_id': order_status_id
        }

    def cleanup_service_orders(self):
        """删除所有测试订单"""
        response, _ = self.service.get_all_service_orders()
        orders_dict = response.get_json()['data']
        
        for order in orders_dict.values():
            order_uuid = order['uuid']
            delete_response, code = self.service.delete_service_order(order_uuid)
            self.assertEqual(code, 200)

    def cleanup_dependencies(self):
        """清理所有依赖项（订单、陪伴者、用户等）"""
        # 1. 清理订单
        self.cleanup_service_orders()
        
        session = self.session
        user_service = UserService(session)
        companion_service = CompanionService(session)
        cert_service = CertificationService(session)
        service_type_service = ServiceTypeService(session)
        order_status_service = OrderStatusService(session)
        role_service = UserRoleService(session)
        
        # 2. 清理陪伴者
        response, _ = companion_service.get_all_companions()
        companions_dict = response.get_json()['data']
        for companion in companions_dict.values():
            companion_uuid = companion['uuid']
            companion_service.delete_companion(companion_uuid)
        
        # 3. 清理用户
        response, _ = user_service.get_all_users()
        users_dict = response.get_json()['data']
        for user in users_dict.values():
            user_uuid = user['uuid']
            user_service.delete_user(user_uuid)
        
        # 4. 清理认证
        response, _ = cert_service.get_all_certifications()
        certs_dict = response.get_json()['data']
        for cert in certs_dict.values():
            cert_uuid = cert['uuid']
            cert_service.delete_certification(cert_uuid)
        
        # 5. 清理服务类型
        response, _ = service_type_service.get_all_service_types()
        service_types_dict = response.get_json()['data']
        for service_type in service_types_dict.values():
            type_uuid = service_type['uuid']
            service_type_service.delete_service_type(type_uuid)
        
        # 6. 清理订单状态
        response, _ = order_status_service.get_all_order_statuses()
        statuses_dict = response.get_json()['data']
        for status in statuses_dict.values():
            status_uuid = status['uuid']
            order_status_service.delete_order_status(status_uuid)
        
        # 7. 清理角色
        response, _ = role_service.get_all_roles()
        roles_dict = response.get_json()['data']
        for role in roles_dict.values():
            role_uuid = role['uuid']
            role_service.delete_role(role_uuid)

    def setUp(self):
        """为每个测试创建新会话、服务实例和依赖项"""
        self.session = get_db_session()
        self.service = ServiceOrderService(self.session)
        self.dependencies = self.create_dependencies()
        self.cleanup_service_orders()

    def tearDown(self):
        """回滚并关闭会话，清理所有依赖项"""
        self.session.rollback()
        self.session.close()
        self.cleanup_dependencies()

    def test_create_service_order_success(self):
        """测试成功创建服务订单"""
        order_data = ServiceOrderCreateRequest(
            customer_id=self.dependencies['user_id'],
            companion_id=self.dependencies['companion_id'],
            service_type_id=self.dependencies['service_type_id'],
            order_status_id=self.dependencies['order_status_id'],
            scheduled_time=(datetime.now(timezone.utc) + timedelta(days=1)),
            duration_minutes=60,
            address="北京市朝阳区XX街道123号"
        )
        response, status_code = self.service.create_service_order(order_data)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 201)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['message'], "订单创建成功")
        self.assertEqual(response_dict['data']['customer_id'], self.dependencies['user_id'])
        self.assertIsNotNone(response_dict['data']['uuid'])

    def test_get_service_order_by_uuid_success(self):
        """测试成功获取服务订单"""
        # 先创建一个订单
        order_data = ServiceOrderCreateRequest(
            customer_id=self.dependencies['user_id'],
            companion_id=self.dependencies['companion_id'],
            service_type_id=self.dependencies['service_type_id'],
            order_status_id=self.dependencies['order_status_id'],
            scheduled_time=(datetime.now(timezone.utc) + timedelta(days=1)),
            duration_minutes=60,
            address="北京市朝阳区XX街道123号"
        )
        create_response, _ = self.service.create_service_order(order_data)
        order_uuid = create_response.get_json()['data']['uuid']
        
        # 获取订单
        response, status_code = self.service.get_service_order_by_uuid(order_uuid)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['data']['address'], "北京市朝阳区XX街道123号")

    def test_update_service_order_success(self):
        """测试成功更新服务订单"""
        # 先创建一个订单
        order_data = ServiceOrderCreateRequest(
            customer_id=self.dependencies['user_id'],
            companion_id=self.dependencies['companion_id'],
            service_type_id=self.dependencies['service_type_id'],
            order_status_id=self.dependencies['order_status_id'],
            scheduled_time=(datetime.now(timezone.utc) + timedelta(days=1)),
            duration_minutes=60,
            address="北京市朝阳区XX街道123号"
        )
        create_response, _ = self.service.create_service_order(order_data)
        order_uuid = create_response.get_json()['data']['uuid']
        
        # 更新订单
        update_data = ServiceOrderUpdateRequest(
            address="北京市海淀区XX街道456号",
            duration_minutes=90
        )
        response, status_code = self.service.update_service_order(order_uuid, update_data)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['data']['address'], "北京市海淀区XX街道456号")
        self.assertEqual(response_dict['data']['duration_minutes'], 90)

    def test_delete_service_order_success(self):
        """测试成功删除服务订单"""
        # 先创建一个订单
        order_data = ServiceOrderCreateRequest(
            customer_id=self.dependencies['user_id'],
            companion_id=self.dependencies['companion_id'],
            service_type_id=self.dependencies['service_type_id'],
            order_status_id=self.dependencies['order_status_id'],
            scheduled_time=datetime.now(timezone.utc) + timedelta(days=1),
            duration_minutes=60,
            address="北京市朝阳区XX街道123号"
        )
        create_response, _ = self.service.create_service_order(order_data)
        order_uuid = create_response.get_json()['data']['uuid']
        
        # 删除订单
        response, status_code = self.service.delete_service_order(order_uuid)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['message'], "订单删除成功")
        
        # 验证订单已被删除
        get_response, status_code = self.service.get_service_order_by_uuid(order_uuid)
        self.assertEqual(status_code, 404)

    def test_get_all_service_orders(self):
        """测试获取所有服务订单"""
        # 创建几个订单
        self.service.create_service_order(ServiceOrderCreateRequest(
            customer_id=self.dependencies['user_id'],
            companion_id=self.dependencies['companion_id'],
            service_type_id=self.dependencies['service_type_id'],
            order_status_id=self.dependencies['order_status_id'],
            scheduled_time=(datetime.now(timezone.utc) + timedelta(days=1)),
            duration_minutes=60,
            address="地址1"
        ))
        self.service.create_service_order(ServiceOrderCreateRequest(
            customer_id=self.dependencies['user_id'],
            companion_id=self.dependencies['companion_id'],
            service_type_id=self.dependencies['service_type_id'],
            order_status_id=self.dependencies['order_status_id'],
            scheduled_time=(datetime.now(timezone.utc) + timedelta(days=2)),
            duration_minutes=90,
            address="地址2"
        ))
        
        # 获取所有订单
        response, status_code = self.service.get_all_service_orders()
        self.assertEqual(status_code, 200)
        
        orders_dict = response.get_json()['data']
        service_orders = list(orders_dict.values())
        
        self.assertEqual(len(service_orders), 2)
        addresses = {order['address'] for order in service_orders}
        self.assertEqual(addresses, {"地址1", "地址2"})

if __name__ == '__main__':
    unittest.main()