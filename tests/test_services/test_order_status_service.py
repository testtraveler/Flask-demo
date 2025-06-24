"""订单状态服务单元测试"""
import unittest
from app import create_app
from app.db import init_db, get_db_session, drop_db
from app.services.order_status_service import OrderStatusService
from app.schemas.order_status_schema import (
    OrderStatusCreateRequest,
    OrderStatusUpdateRequest,
)

class TestOrderStatusService(unittest.TestCase):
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
        
    def cleanup_order_statuses(self):
        """使用OrderStatusService删除所有订单状态"""
        response, _ = self.service.get_all_order_statuses()
        statuses_dict = response.get_json()['data']
        
        for status in statuses_dict.values():
            status_uuid = status['uuid']
            delete_response, code = self.service.delete_order_status(status_uuid)
            self.assertEqual(code, 200, f"删除订单状态失败: {status_uuid}")

    def setUp(self):
        """为每个测试创建新会话和服务实例"""
        self.session = get_db_session()
        self.service = OrderStatusService(self.session)
        # 确保测试前表是空的
        self.cleanup_order_statuses()

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        self.session.close()

    def test_create_order_status_success(self):
        """测试成功创建订单状态"""
        status_data = OrderStatusCreateRequest(status="pending")
        
        response, status_code = self.service.create_order_status(status_data)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 201)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['message'], "订单状态创建成功")
        self.assertEqual(response_dict['data']['status'], "pending")
        self.assertIsNotNone(response_dict['data']['uuid'])

    def test_get_order_status_by_uuid_success(self):
        """测试成功获取订单状态"""
        # 先创建一个订单状态
        status_data = OrderStatusCreateRequest(status="in_progress")
        create_response, status_code = self.service.create_order_status(status_data)
        self.assertEqual(status_code, 201, "创建订单状态失败")
        
        create_data = create_response.get_json()
        status_uuid = create_data['data']['uuid']
        
        # 获取订单状态
        response, status_code = self.service.get_order_status_by_uuid(status_uuid)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['data']['status'], "in_progress")

    def test_get_order_status_by_uuid_not_found(self):
        """测试获取不存在的订单状态"""
        response, status_code = self.service.get_order_status_by_uuid("00000000-0000-0000-0000-000000000000")
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 404)
        self.assertFalse(response_dict['success'])
        self.assertEqual(response_dict['message'], "未找到该订单状态, 请检查UUID是否正确")

    def test_update_order_status_success(self):
        """测试成功更新订单状态"""
        # 先创建一个订单状态
        status_data = OrderStatusCreateRequest(status="completed")
        create_response, status_code = self.service.create_order_status(status_data)
        self.assertEqual(status_code, 201, "创建订单状态失败")
        
        create_data = create_response.get_json()
        status_uuid = create_data['data']['uuid']
        
        # 更新订单状态
        update_data = OrderStatusUpdateRequest(status="cancelled")
        response, status_code = self.service.update_order_status(status_uuid, update_data)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['data']['status'], "cancelled")
        self.assertEqual(response_dict['message'], "订单状态更新成功")

    def test_delete_order_status_success(self):
        """测试成功删除订单状态"""
        # 先创建一个订单状态
        status_data = OrderStatusCreateRequest(status="unpaid")
        create_response, status_code = self.service.create_order_status(status_data)
        self.assertEqual(status_code, 201, "创建订单状态失败")
        
        create_data = create_response.get_json()
        status_uuid = create_data['data']['uuid']
        
        # 删除订单状态
        response, status_code = self.service.delete_order_status(status_uuid)
        response_dict = response.get_json()
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_dict['success'])
        self.assertEqual(response_dict['message'], "订单状态删除成功")
        
        # 验证订单状态已被删除
        get_response, status_code = self.service.get_order_status_by_uuid(status_uuid)
        get_data = get_response.get_json()
        self.assertEqual(status_code, 404)
        self.assertFalse(get_data['success'])

    def test_get_all_order_statuses(self):
        """测试获取所有订单状态"""
        # 创建几个订单状态
        self.service.create_order_status(OrderStatusCreateRequest(status="pending"))
        self.service.create_order_status(OrderStatusCreateRequest(status="in_progress"))
        
        # 获取所有订单状态
        response, status_code = self.service.get_all_order_statuses()
        self.assertEqual(status_code, 200, "获取所有订单状态失败")
        
        statuses_dict = response.get_json()['data']
        statuses = list(statuses_dict.values())
        
        self.assertEqual(len(statuses), 2)
        status_names = {status['status'] for status in statuses}
        self.assertEqual(status_names, {"pending", "in_progress"})

if __name__ == '__main__':
    unittest.main()