"""订单状态服务单元测试"""
import unittest
from app import create_app
from app.db import init_db, get_db_session, drop_db
from app.services.order_status_service import OrderStatusService
from app.schemas.order_status_schema import (
    OrderStatusCreate,
    OrderStatusUpdate, 
    OrderStatusRead,
    OrderStatusResponse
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
        statuses = self.service.get_all_order_statuses()
        for status in statuses:
            delete_response, _ = self.service.delete_order_status(status.uuid)
            delete_response = delete_response.get_json()
            self.assertTrue(delete_response['success'])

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
        status_data = OrderStatusCreate.model_validate({
            "status": "pending"
        })
        response, status_code = self.service.create_order_status(status_data)
        response_dict = response.get_json()
        response_obj = OrderStatusResponse.model_validate(response_dict)
        
        self.assertEqual(status_code, 201)
        self.assertTrue(response_obj.success)
        self.assertEqual(response_obj.message, "订单状态创建成功")
        self.assertEqual(response_obj.data['status'], "pending")
        self.assertIsNotNone(response_obj.data['uuid'])

    def test_get_order_status_by_uuid_success(self):
        """测试成功获取订单状态"""
        # 先创建一个订单状态
        status_data = OrderStatusCreate.model_validate({
            "status": "in_progress"
        })
        create_response, _ = self.service.create_order_status(status_data)
        create_response = create_response.get_json()
        status_uuid = create_response['data']['uuid']
        
        # 获取订单状态
        response, status_code = self.service.get_order_status_by_uuid(status_uuid)
        response_dict = response.get_json()
        response_obj = OrderStatusResponse.model_validate(response_dict)
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_obj.success)
        self.assertEqual(response_obj.data['status'], "in_progress")

    def test_get_order_status_by_uuid_not_found(self):
        """测试获取不存在的订单状态"""
        response, status_code = self.service.get_order_status_by_uuid("00000000-0000-0000-0000-000000000000")
        response = response.get_json()
        
        self.assertEqual(status_code, 404)
        self.assertFalse(response['success'])
        self.assertEqual(response['message'], "未找到该订单状态, 请检查UUID是否正确")

    def test_update_order_status_success(self):
        """测试成功更新订单状态"""
        # 先创建一个订单状态
        status_data = OrderStatusCreate.model_validate({
            "status": "completed"
        })
        create_response, _ = self.service.create_order_status(status_data)
        create_response = create_response.get_json()
        
        status_uuid = create_response['data']['uuid']
        
        # 更新订单状态
        update_data = OrderStatusUpdate.model_validate({
            "status": "cancelled"
        })
        response, status_code = self.service.update_order_status(status_uuid, update_data)
        response_dict = response.get_json()
        response_obj = OrderStatusResponse.model_validate(response_dict)
        
        self.assertEqual(status_code, 200)
        self.assertTrue(response_obj.success)
        self.assertEqual(response_obj.data['status'], "cancelled")
        self.assertEqual(response_obj.message, "订单状态更新成功")

    def test_delete_order_status_success(self):
        """测试成功删除订单状态"""
        # 先创建一个订单状态
        status_data = OrderStatusCreate.model_validate({
            "status": "unpaid"
        })
        create_response, _ = self.service.create_order_status(status_data)
        create_response = create_response.get_json()
        status_uuid = create_response['data']['uuid']
        
        # 删除订单状态
        response, status_code = self.service.delete_order_status(status_uuid)
        
        self.assertEqual(status_code, 200)
        response_dict = response.get_json()
        response_obj = OrderStatusResponse.model_validate(response_dict)
        self.assertTrue(response_obj.success)
        self.assertEqual(response_obj.message, "订单状态删除成功")
        
        # 验证订单状态已被删除
        get_response, status_code = self.service.get_order_status_by_uuid(status_uuid)
        get_response = get_response.get_json()
        self.assertEqual(status_code, 404)
        self.assertFalse(get_response['success'])

    def test_get_all_order_statuses(self):
        """测试获取所有订单状态"""
        # 创建几个订单状态
        self.service.create_order_status(OrderStatusCreate.model_validate({
            "status": "pending"
        }))
        self.service.create_order_status(OrderStatusCreate.model_validate({
            "status": "in_progress"
        }))
        
        # 获取所有订单状态
        order_statuses = self.service.get_all_order_statuses()
        
        self.assertEqual(len(order_statuses), 2)
        self.assertEqual({os.status for os in order_statuses}, {"pending", "in_progress"})
        self.assertTrue(all(isinstance(os, OrderStatusRead) for os in order_statuses))

if __name__ == '__main__':
    unittest.main()
