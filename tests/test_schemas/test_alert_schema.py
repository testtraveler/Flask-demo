# tests/test_schemas/test_alert_schema.py

import unittest
import sys
import os
from datetime import datetime, timedelta
from uuid import uuid4, UUID

# 修复模块导入路径
current_dir = os.path.dirname(os.path.abspath(__file__))
project_root = os.path.abspath(os.path.join(current_dir, '../../'))
sys.path.insert(0, project_root)

# 导入需要测试的模型
try:
    from app.schemas.alert_schema import (
        AlertBase,
        AlertCreateRequest,
        AlertUpdateRequest,
        AlertResponse
    )
except ImportError as e:
    raise ImportError(f"无法导入alert_schema模块。Python路径: {sys.path}\n错误: {e}")

class TestAlertSchema(unittest.TestCase):
    """告警模式测试"""
    
    def setUp(self):
        # 通用测试数据
        self.valid_uuid = uuid4().bytes
        self.valid_uuid_str = str(UUID(bytes=self.valid_uuid))
        self.valid_user_id = 1
        self.valid_service_order_id = 1
        self.valid_alert_type = 'System'
        self.valid_message = "系统检测到异常行为"
        self.valid_severity = 'Medium'
        self.valid_triggered_at = datetime.now()
        self.valid_resolved_at = datetime.now() + timedelta(hours=1)
        
        # 边界值测试数据
        self.min_user_id = 1
        self.valid_alert_types = ['System', 'Service', 'Billing', 'Security']
        self.valid_severities = ['Low', 'Medium', 'High', 'Critical']
        
        # 无效测试数据
        self.invalid_user_id = 0
        self.invalid_service_order_id = 0
        self.invalid_alert_type = 'InvalidType'
        self.invalid_message_too_long = "a" * 513  # 大于最大长度512
        self.invalid_severity = 'InvalidSeverity'

    def test_alert_base_model(self):
        """测试告警基础模型"""
        alert_obj = AlertBase(
            id=1,
            uuid=self.valid_uuid,
            user_id=self.valid_user_id,
            service_order_id=self.valid_service_order_id,
            alert_type=self.valid_alert_type,
            message=self.valid_message,
            severity=self.valid_severity,
            triggered_at=self.valid_triggered_at,
            resolved_at=self.valid_resolved_at
        )
        
        self.assertEqual(alert_obj.id, 1)
        self.assertEqual(alert_obj.uuid, self.valid_uuid)
        self.assertEqual(alert_obj.user_id, self.valid_user_id)
        self.assertEqual(alert_obj.service_order_id, self.valid_service_order_id)
        self.assertEqual(alert_obj.alert_type, self.valid_alert_type)
        self.assertEqual(alert_obj.message, self.valid_message)
        self.assertEqual(alert_obj.severity, self.valid_severity)
        self.assertEqual(alert_obj.triggered_at, self.valid_triggered_at)
        self.assertEqual(alert_obj.resolved_at, self.valid_resolved_at)

    def test_alert_update_request(self):
        """测试更新告警请求模型"""
        update_req = AlertUpdateRequest(
            resolved_at=self.valid_resolved_at,
            message=self.valid_message,
            severity=self.valid_severity,
            alert_type=self.valid_alert_type
        )
        
        self.assertEqual(update_req.resolved_at, self.valid_resolved_at)
        self.assertEqual(update_req.message, self.valid_message)
        self.assertEqual(update_req.severity, self.valid_severity)
        self.assertEqual(update_req.alert_type, self.valid_alert_type)

        # 部分更新
        partial_update_req = AlertUpdateRequest(
            resolved_at=self.valid_resolved_at,
            message=self.valid_message
        )
        self.assertEqual(partial_update_req.resolved_at, self.valid_resolved_at)
        self.assertEqual(partial_update_req.message, self.valid_message)
        self.assertIsNone(partial_update_req.severity)
        self.assertIsNone(partial_update_req.alert_type)

    def test_alert_response_model(self):
        """测试告警响应模型"""
        response = AlertResponse(
            id=1,
            uuid=self.valid_uuid,
            user_id=self.valid_user_id,
            service_order_id=self.valid_service_order_id,
            alert_type=self.valid_alert_type,
            message=self.valid_message,
            severity=self.valid_severity,
            triggered_at=self.valid_triggered_at,
            resolved_at=self.valid_resolved_at
        )
        
        self.assertEqual(response.id, 1)
        self.assertEqual(response.uuid, self.valid_uuid_str)  # 注意: 响应模型会将UUID转换为字符串
        self.assertEqual(response.user_id, self.valid_user_id)
        self.assertEqual(response.service_order_id, self.valid_service_order_id)
        self.assertEqual(response.alert_type, self.valid_alert_type)
        self.assertEqual(response.message, self.valid_message)
        self.assertEqual(response.severity, self.valid_severity)
        self.assertEqual(response.triggered_at, self.valid_triggered_at)
        self.assertEqual(response.resolved_at, self.valid_resolved_at)

    def test_alert_validation_valid_data(self):
        """测试有效告警数据验证"""
        # 测试基础模型
        valid_base = AlertBase(
            id=1,
            uuid=self.valid_uuid,
            user_id=self.valid_user_id,
            service_order_id=self.valid_service_order_id,
            alert_type=self.valid_alert_type,
            message=self.valid_message,
            severity=self.valid_severity,
            triggered_at=self.valid_triggered_at,
            resolved_at=self.valid_resolved_at
        )
        
        # 测试创建请求模型
        valid_create = AlertCreateRequest(
            user_id=self.valid_user_id,
            alert_type=self.valid_alert_type,
            message=self.valid_message,
            severity=self.valid_severity
        )
        
        # 测试更新请求模型
        valid_update = AlertUpdateRequest(
            resolved_at=self.valid_resolved_at,
            message=self.valid_message,
            severity=self.valid_severity,
            alert_type=self.valid_alert_type
        )
        
        # 测试响应模型
        valid_response = AlertResponse(
            id=1,
            uuid=self.valid_uuid,
            user_id=self.valid_user_id,
            service_order_id=self.valid_service_order_id,
            alert_type=self.valid_alert_type,
            message=self.valid_message,
            severity=self.valid_severity,
            triggered_at=self.valid_triggered_at,
            resolved_at=self.valid_resolved_at
        )
        
        # 所有验证应该通过
        self.assertIsInstance(valid_base, AlertBase)
        self.assertIsInstance(valid_create, AlertCreateRequest)
        self.assertIsInstance(valid_update, AlertUpdateRequest)
        self.assertIsInstance(valid_response, AlertResponse)

    def test_alert_validation_invalid_user_id(self):
        """测试无效用户ID验证"""
        # 用户ID必须大于0 (在AlertBase和AlertCreateRequest中验证)
        with self.assertRaises(ValueError):
            AlertBase(
                id=1,
                uuid=self.valid_uuid,
                user_id=self.invalid_user_id,
                service_order_id=self.valid_service_order_id,
                alert_type=self.valid_alert_type,
                message=self.valid_message,
                severity=self.valid_severity,
                triggered_at=self.valid_triggered_at,
                resolved_at=self.valid_resolved_at
            )
        
        with self.assertRaises(ValueError):
            AlertCreateRequest(
                user_id=self.invalid_user_id,
                alert_type=self.valid_alert_type,
                message=self.valid_message,
                severity=self.valid_severity
            )

    def test_alert_validation_invalid_service_order_id(self):
        """测试无效订单ID验证"""
        # 订单ID必须大于0 (只在AlertBase中验证)
        with self.assertRaises(ValueError):
            AlertBase(
                id=1,
                uuid=self.valid_uuid,
                user_id=self.valid_user_id,
                service_order_id=self.invalid_service_order_id,
                alert_type=self.valid_alert_type,
                message=self.valid_message,
                severity=self.valid_severity,
                triggered_at=self.valid_triggered_at,
                resolved_at=self.valid_resolved_at
            )

    def test_alert_validation_invalid_alert_type(self):
        """测试无效告警类型验证"""
        # 告警类型必须在允许的列表中
        with self.assertRaises(ValueError):
            AlertBase(
                id=1,
                uuid=self.valid_uuid,
                user_id=self.valid_user_id,
                service_order_id=self.valid_service_order_id,
                alert_type=self.invalid_alert_type,
                message=self.valid_message,
                severity=self.valid_severity,
                triggered_at=self.valid_triggered_at,
                resolved_at=self.valid_resolved_at
            )
        
        with self.assertRaises(ValueError):
            AlertCreateRequest(
                user_id=self.valid_user_id,
                alert_type=self.invalid_alert_type,
                message=self.valid_message,
                severity=self.valid_severity
            )

    def test_alert_validation_invalid_message(self):
        """测试无效告警信息验证"""
        # 告警信息长度必须小于等于512
        with self.assertRaises(ValueError):
            AlertBase(
                id=1,
                uuid=self.valid_uuid,
                user_id=self.valid_user_id,
                service_order_id=self.valid_service_order_id,
                alert_type=self.valid_alert_type,
                message=self.invalid_message_too_long,
                severity=self.valid_severity,
                triggered_at=self.valid_triggered_at,
                resolved_at=self.valid_resolved_at
            )
        
        with self.assertRaises(ValueError):
            AlertCreateRequest(
                user_id=self.valid_user_id,
                alert_type=self.valid_alert_type,
                message=self.invalid_message_too_long,
                severity=self.valid_severity
            )

    def test_alert_validation_invalid_severity(self):
        """测试无效严重程度验证"""
        # 严重程度必须在允许的列表中
        with self.assertRaises(ValueError):
            AlertBase(
                id=1,
                uuid=self.valid_uuid,
                user_id=self.valid_user_id,
                service_order_id=self.valid_service_order_id,
                alert_type=self.valid_alert_type,
                message=self.valid_message,
                severity=self.invalid_severity,
                triggered_at=self.valid_triggered_at,
                resolved_at=self.valid_resolved_at
            )
        
        with self.assertRaises(ValueError):
            AlertCreateRequest(
                user_id=self.valid_user_id,
                alert_type=self.valid_alert_type,
                message=self.valid_message,
                severity=self.invalid_severity
            )

    def test_alert_response_uuid_conversion(self):
        """测试告警响应中UUID的转换"""
        # 使用bytes类型的UUID
        response_with_bytes = AlertResponse(
            id=1,
            uuid=self.valid_uuid,
            user_id=self.valid_user_id,
            service_order_id=self.valid_service_order_id,
            alert_type=self.valid_alert_type,
            message=self.valid_message,
            severity=self.valid_severity,
            triggered_at=self.valid_triggered_at,
            resolved_at=self.valid_resolved_at
        )
        self.assertIsInstance(response_with_bytes.uuid, str)
        self.assertEqual(response_with_bytes.uuid, self.valid_uuid_str)
        
        # 使用字符串类型的UUID
        response_with_str = AlertResponse(
            id=1,
            uuid=self.valid_uuid_str,
            user_id=self.valid_user_id,
            service_order_id=self.valid_service_order_id,
            alert_type=self.valid_alert_type,
            message=self.valid_message,
            severity=self.valid_severity,
            triggered_at=self.valid_triggered_at,
            resolved_at=self.valid_resolved_at
        )
        self.assertIsInstance(response_with_str.uuid, str)
        self.assertEqual(response_with_str.uuid, self.valid_uuid_str)

    def test_alert_update_request_optional_fields(self):
        """测试更新请求模型中可选字段的行为"""
        # 只提供resolved_at
        update_req_resolved_only = AlertUpdateRequest(
            resolved_at=self.valid_resolved_at
        )
        self.assertEqual(update_req_resolved_only.resolved_at, self.valid_resolved_at)
        self.assertIsNone(update_req_resolved_only.message)
        self.assertIsNone(update_req_resolved_only.severity)
        self.assertIsNone(update_req_resolved_only.alert_type)
        
        # 只提供message
        update_req_message_only = AlertUpdateRequest(
            message=self.valid_message
        )
        self.assertEqual(update_req_message_only.message, self.valid_message)
        self.assertIsNone(update_req_message_only.resolved_at)
        self.assertIsNone(update_req_message_only.severity)
        self.assertIsNone(update_req_message_only.alert_type)
        
        # 提供多个字段
        update_req_multiple = AlertUpdateRequest(
            resolved_at=self.valid_resolved_at,
            message=self.valid_message,
            severity=self.valid_severity
        )
        self.assertEqual(update_req_multiple.resolved_at, self.valid_resolved_at)
        self.assertEqual(update_req_multiple.message, self.valid_message)
        self.assertEqual(update_req_multiple.severity, self.valid_severity)
        self.assertIsNone(update_req_multiple.alert_type)

if __name__ == '__main__':
    # 直接运行测试
    unittest.main()