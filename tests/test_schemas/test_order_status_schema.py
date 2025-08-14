# tests/test_schemas/test_order_status_schema.py

import unittest
import sys
import os
from uuid import uuid4, UUID
from datetime import datetime

# 修复模块导入路径
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, '../../'))
sys.path.insert(0, project_root)

# 导入需要测试的模型
try:
    from app.schemas.order_status_schema import (
        OrderStatusBase,
        OrderStatusCreateRequest,
        OrderStatusUpdateRequest,
        OrderStatusResponse
    )
except ImportError as e:
    raise ImportError(f"无法导入order_status_schema模块。Python路径: {sys.path}\n错误: {e}")

class TestOrderStatusSchema(unittest.TestCase):
    """订单状态模式测试"""
    
    def setUp(self):
        # 通用测试数据
        self.valid_uuid = uuid4().bytes
        self.valid_uuid_str = str(UUID(bytes=self.valid_uuid))
        self.valid_status = 'pending'
        self.invalid_status = 'invalid_status'
        
        # 有效测试数据
        self.valid_data = {
            'status': self.valid_status
        }
        
        # 无效测试数据
        self.invalid_data = {
            'invalid_status': self.invalid_status
        }

    def test_order_status_base_model(self):
        """测试订单状态基础模型"""
        status_obj = OrderStatusBase(
            id=1,
            uuid=self.valid_uuid,
            status=self.valid_status
        )
        
        self.assertEqual(status_obj.id, 1)
        self.assertEqual(status_obj.uuid, self.valid_uuid)
        self.assertEqual(status_obj.status, self.valid_status)

    def test_order_status_create_request(self):
        """测试创建订单状态请求模型"""
        create_req = OrderStatusCreateRequest(
            status=self.valid_status
        )
        
        self.assertEqual(create_req.status, self.valid_status)

    def test_order_status_update_request(self):
        """测试更新订单状态请求模型"""
        update_req = OrderStatusUpdateRequest(
            status=self.valid_status
        )
        
        self.assertEqual(update_req.status, self.valid_status)

    def test_order_status_response_model(self):
        """测试订单状态响应模型"""
        response = OrderStatusResponse(
            id=1,
            uuid=self.valid_uuid,
            status=self.valid_status
        )
        
        self.assertEqual(response.id, 1)
        self.assertEqual(response.uuid, self.valid_uuid_str)  # 注意: 响应模型会将UUID转换为字符串
        self.assertEqual(response.status, self.valid_status)

    def test_order_status_validation(self):
        """测试订单状态验证"""
        # 测试有效状态
        valid_status_obj = OrderStatusBase(
            id=1,
            uuid=self.valid_uuid,
            status=self.valid_status
        )
        self.assertEqual(valid_status_obj.status, self.valid_status)
        
        # 测试无效状态 (应该抛出ValidationError)
        with self.assertRaises(ValueError):
            OrderStatusBase(
                id=1,
                uuid=self.valid_uuid,
                status=self.invalid_status
            )

    def test_order_status_response_uuid_conversion(self):
        """测试订单状态响应中UUID的转换"""
        # 使用bytes类型的UUID
        response_with_bytes = OrderStatusResponse(
            id=1,
            uuid=self.valid_uuid,
            status=self.valid_status
        )
        self.assertIsInstance(response_with_bytes.uuid, str)
        self.assertEqual(response_with_bytes.uuid, self.valid_uuid_str)
        
        # 使用字符串类型的UUID
        response_with_str = OrderStatusResponse(
            id=1,
            uuid=self.valid_uuid_str,
            status=self.valid_status
        )
        self.assertIsInstance(response_with_str.uuid, str)
        self.assertEqual(response_with_str.uuid, self.valid_uuid_str)

if __name__ == '__main__':
    # 直接运行测试
    unittest.main()