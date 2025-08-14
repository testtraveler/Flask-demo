# tests/test_schemas/test_health_metric_schema.py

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
    from app.schemas.health_metric_schema import (
        HealthMetricBase,
        HealthMetricCreateRequest,
        HealthMetricUpdateRequest,
        HealthMetricResponse
    )
except ImportError as e:
    raise ImportError(f"无法导入health_metric_schema模块。Python路径: {sys.path}\n错误: {e}")

class TestHealthMetricSchema(unittest.TestCase):
    """健康指标模式测试"""
    
    def setUp(self):
        # 通用测试数据
        self.valid_uuid = uuid4().bytes
        self.valid_uuid_str = str(UUID(bytes=self.valid_uuid))
        self.valid_user_id = 1
        self.valid_device_id = 1
        self.valid_heart_rate = 72
        self.valid_systolic_pressure = 120
        self.valid_diastolic_pressure = 80
        self.valid_fall_detected = False
        
        # 边界值测试数据
        self.min_heart_rate = 30
        self.max_heart_rate = 200
        self.min_systolic_pressure = 70
        self.max_systolic_pressure = 250
        self.min_diastolic_pressure = 40
        self.max_diastolic_pressure = 150
        
        # 无效测试数据
        self.invalid_user_id = 0
        self.invalid_device_id = 0
        self.invalid_heart_rate_too_low = 29
        self.invalid_heart_rate_too_high = 201
        self.invalid_systolic_pressure_too_low = 69
        self.invalid_systolic_pressure_too_high = 251
        self.invalid_diastolic_pressure_too_low = 39
        self.invalid_diastolic_pressure_too_high = 151

    def test_health_metric_base_model(self):
        """测试健康指标基础模型"""
        health_metric_obj = HealthMetricBase(
            id=1,
            uuid=self.valid_uuid,
            user_id=self.valid_user_id,
            device_id=self.valid_device_id,
            heart_rate=self.valid_heart_rate,
            systolic_pressure=self.valid_systolic_pressure,
            diastolic_pressure=self.valid_diastolic_pressure,
            fall_detected=self.valid_fall_detected
        )
        
        self.assertEqual(health_metric_obj.id, 1)
        self.assertEqual(health_metric_obj.uuid, self.valid_uuid)
        self.assertEqual(health_metric_obj.user_id, self.valid_user_id)
        self.assertEqual(health_metric_obj.device_id, self.valid_device_id)
        self.assertEqual(health_metric_obj.heart_rate, self.valid_heart_rate)
        self.assertEqual(health_metric_obj.systolic_pressure, self.valid_systolic_pressure)
        self.assertEqual(health_metric_obj.diastolic_pressure, self.valid_diastolic_pressure)
        self.assertEqual(health_metric_obj.fall_detected, self.valid_fall_detected)

    def test_health_metric_create_request(self):
        """测试创建健康指标请求模型"""
        create_req = HealthMetricCreateRequest(
            user_id=self.valid_user_id,
            device_id=self.valid_device_id,
            heart_rate=self.valid_heart_rate,
            systolic_pressure=self.valid_systolic_pressure,
            diastolic_pressure=self.valid_diastolic_pressure,
            fall_detected=self.valid_fall_detected
        )
        
        self.assertEqual(create_req.user_id, self.valid_user_id)
        self.assertEqual(create_req.device_id, self.valid_device_id)
        self.assertEqual(create_req.heart_rate, self.valid_heart_rate)
        self.assertEqual(create_req.systolic_pressure, self.valid_systolic_pressure)
        self.assertEqual(create_req.diastolic_pressure, self.valid_diastolic_pressure)
        self.assertEqual(create_req.fall_detected, self.valid_fall_detected)

    def test_health_metric_update_request(self):
        """测试更新健康指标请求模型"""
        update_req = HealthMetricUpdateRequest(
            heart_rate=self.valid_heart_rate,
            systolic_pressure=self.valid_systolic_pressure,
            diastolic_pressure=self.valid_diastolic_pressure,
            fall_detected=self.valid_fall_detected
        )
        
        self.assertEqual(update_req.heart_rate, self.valid_heart_rate)
        self.assertEqual(update_req.systolic_pressure, self.valid_systolic_pressure)
        self.assertEqual(update_req.diastolic_pressure, self.valid_diastolic_pressure)
        self.assertEqual(update_req.fall_detected, self.valid_fall_detected)

    def test_health_metric_response_model(self):
        """测试健康指标响应模型"""
        response = HealthMetricResponse(
            id=1,
            uuid=self.valid_uuid,
            user_id=self.valid_user_id,
            device_id=self.valid_device_id,
            heart_rate=self.valid_heart_rate,
            systolic_pressure=self.valid_systolic_pressure,
            diastolic_pressure=self.valid_diastolic_pressure,
            fall_detected=self.valid_fall_detected
        )
        
        self.assertEqual(response.id, 1)
        self.assertEqual(response.uuid, self.valid_uuid_str)  # 注意: 响应模型会将UUID转换为字符串
        self.assertEqual(response.user_id, self.valid_user_id)
        self.assertEqual(response.device_id, self.valid_device_id)
        self.assertEqual(response.heart_rate, self.valid_heart_rate)
        self.assertEqual(response.systolic_pressure, self.valid_systolic_pressure)
        self.assertEqual(response.diastolic_pressure, self.valid_diastolic_pressure)
        self.assertEqual(response.fall_detected, self.valid_fall_detected)

    def test_health_metric_validation_valid_data(self):
        """测试有效健康指标数据验证"""
        # 测试基础模型
        valid_base = HealthMetricBase(
            id=1,
            uuid=self.valid_uuid,
            user_id=self.valid_user_id,
            device_id=self.valid_device_id,
            heart_rate=self.valid_heart_rate,
            systolic_pressure=self.valid_systolic_pressure,
            diastolic_pressure=self.valid_diastolic_pressure,
            fall_detected=self.valid_fall_detected
        )
        
        # 测试创建请求模型
        valid_create = HealthMetricCreateRequest(
            user_id=self.valid_user_id,
            device_id=self.valid_device_id,
            heart_rate=self.valid_heart_rate,
            systolic_pressure=self.valid_systolic_pressure,
            diastolic_pressure=self.valid_diastolic_pressure,
            fall_detected=self.valid_fall_detected
        )
        
        # 测试更新请求模型
        valid_update = HealthMetricUpdateRequest(
            heart_rate=self.valid_heart_rate,
            systolic_pressure=self.valid_systolic_pressure,
            diastolic_pressure=self.valid_diastolic_pressure,
            fall_detected=self.valid_fall_detected
        )
        
        # 测试响应模型
        valid_response = HealthMetricResponse(
            id=1,
            uuid=self.valid_uuid,
            user_id=self.valid_user_id,
            device_id=self.valid_device_id,
            heart_rate=self.valid_heart_rate,
            systolic_pressure=self.valid_systolic_pressure,
            diastolic_pressure=self.valid_diastolic_pressure,
            fall_detected=self.valid_fall_detected
        )
        
        # 所有验证应该通过
        self.assertIsInstance(valid_base, HealthMetricBase)
        self.assertIsInstance(valid_create, HealthMetricCreateRequest)
        self.assertIsInstance(valid_update, HealthMetricUpdateRequest)
        self.assertIsInstance(valid_response, HealthMetricResponse)

    def test_health_metric_validation_invalid_user_id(self):
        """测试无效用户ID验证"""
        # 用户ID必须大于0
        with self.assertRaises(ValueError):
            HealthMetricBase(
                id=1,
                uuid=self.valid_uuid,
                user_id=self.invalid_user_id,
                device_id=self.valid_device_id,
                heart_rate=self.valid_heart_rate,
                systolic_pressure=self.valid_systolic_pressure,
                diastolic_pressure=self.valid_diastolic_pressure,
                fall_detected=self.valid_fall_detected
            )
        
        with self.assertRaises(ValueError):
            HealthMetricCreateRequest(
                user_id=self.invalid_user_id,
                device_id=self.valid_device_id,
                heart_rate=self.valid_heart_rate,
                systolic_pressure=self.valid_systolic_pressure,
                diastolic_pressure=self.valid_diastolic_pressure,
                fall_detected=self.valid_fall_detected
            )

    def test_health_metric_validation_invalid_device_id(self):
        """测试无效设备ID验证"""
        # 设备ID必须大于0
        with self.assertRaises(ValueError):
            HealthMetricBase(
                id=1,
                uuid=self.valid_uuid,
                user_id=self.valid_user_id,
                device_id=self.invalid_device_id,
                heart_rate=self.valid_heart_rate,
                systolic_pressure=self.valid_systolic_pressure,
                diastolic_pressure=self.valid_diastolic_pressure,
                fall_detected=self.valid_fall_detected
            )

    def test_health_metric_validation_invalid_heart_rate(self):
        """测试无效心率验证"""
        # 心率必须在30-200之间
        with self.assertRaises(ValueError):
            HealthMetricBase(
                id=1,
                uuid=self.valid_uuid,
                user_id=self.valid_user_id,
                device_id=self.valid_device_id,
                heart_rate=self.invalid_heart_rate_too_low,
                systolic_pressure=self.valid_systolic_pressure,
                diastolic_pressure=self.valid_diastolic_pressure,
                fall_detected=self.valid_fall_detected
            )
        
        with self.assertRaises(ValueError):
            HealthMetricBase(
                id=1,
                uuid=self.valid_uuid,
                user_id=self.valid_user_id,
                device_id=self.valid_device_id,
                heart_rate=self.invalid_heart_rate_too_high,
                systolic_pressure=self.valid_systolic_pressure,
                diastolic_pressure=self.valid_diastolic_pressure,
                fall_detected=self.valid_fall_detected
            )
        
        # 测试创建请求模型
        with self.assertRaises(ValueError):
            HealthMetricCreateRequest(
                user_id=self.valid_user_id,
                device_id=self.valid_device_id,
                heart_rate=self.invalid_heart_rate_too_low,
                systolic_pressure=self.valid_systolic_pressure,
                diastolic_pressure=self.valid_diastolic_pressure,
                fall_detected=self.valid_fall_detected
            )
        
        with self.assertRaises(ValueError):
            HealthMetricCreateRequest(
                user_id=self.valid_user_id,
                device_id=self.valid_device_id,
                heart_rate=self.invalid_heart_rate_too_high,
                systolic_pressure=self.valid_systolic_pressure,
                diastolic_pressure=self.valid_diastolic_pressure,
                fall_detected=self.valid_fall_detected
            )
        
        # 测试更新请求模型(可选字段)
        with self.assertRaises(ValueError):
            HealthMetricUpdateRequest(
                heart_rate=self.invalid_heart_rate_too_low,
                systolic_pressure=self.valid_systolic_pressure,
                diastolic_pressure=self.valid_diastolic_pressure,
                fall_detected=self.valid_fall_detected
            )
        
        with self.assertRaises(ValueError):
            HealthMetricUpdateRequest(
                heart_rate=self.invalid_heart_rate_too_high,
                systolic_pressure=self.valid_systolic_pressure,
                diastolic_pressure=self.valid_diastolic_pressure,
                fall_detected=self.valid_fall_detected
            )

    def test_health_metric_validation_invalid_systolic_pressure(self):
        """测试无效收缩压验证"""
        # 收缩压必须在70-250之间
        with self.assertRaises(ValueError):
            HealthMetricBase(
                id=1,
                uuid=self.valid_uuid,
                user_id=self.valid_user_id,
                device_id=self.valid_device_id,
                heart_rate=self.valid_heart_rate,
                systolic_pressure=self.invalid_systolic_pressure_too_low,
                diastolic_pressure=self.valid_diastolic_pressure,
                fall_detected=self.valid_fall_detected
            )
        
        with self.assertRaises(ValueError):
            HealthMetricBase(
                id=1,
                uuid=self.valid_uuid,
                user_id=self.valid_user_id,
                device_id=self.valid_device_id,
                heart_rate=self.valid_heart_rate,
                systolic_pressure=self.invalid_systolic_pressure_too_high,
                diastolic_pressure=self.valid_diastolic_pressure,
                fall_detected=self.valid_fall_detected
            )
        
        # 测试创建请求模型
        with self.assertRaises(ValueError):
            HealthMetricCreateRequest(
                user_id=self.valid_user_id,
                device_id=self.valid_device_id,
                heart_rate=self.valid_heart_rate,
                systolic_pressure=self.invalid_systolic_pressure_too_low,
                diastolic_pressure=self.valid_diastolic_pressure,
                fall_detected=self.valid_fall_detected
            )
        
        with self.assertRaises(ValueError):
            HealthMetricCreateRequest(
                user_id=self.valid_user_id,
                device_id=self.valid_device_id,
                heart_rate=self.valid_heart_rate,
                systolic_pressure=self.invalid_systolic_pressure_too_high,
                diastolic_pressure=self.valid_diastolic_pressure,
                fall_detected=self.valid_fall_detected
            )
        
        # 测试更新请求模型(可选字段)
        with self.assertRaises(ValueError):
            HealthMetricUpdateRequest(
                heart_rate=self.valid_heart_rate,
                systolic_pressure=self.invalid_systolic_pressure_too_low,
                diastolic_pressure=self.valid_diastolic_pressure,
                fall_detected=self.valid_fall_detected
            )
        
        with self.assertRaises(ValueError):
            HealthMetricUpdateRequest(
                heart_rate=self.valid_heart_rate,
                systolic_pressure=self.invalid_systolic_pressure_too_high,
                diastolic_pressure=self.valid_diastolic_pressure,
                fall_detected=self.valid_fall_detected
            )

    def test_health_metric_validation_invalid_diastolic_pressure(self):
        """测试无效舒张压验证"""
        # 舒张压必须在40-150之间
        with self.assertRaises(ValueError):
            HealthMetricBase(
                id=1,
                uuid=self.valid_uuid,
                user_id=self.valid_user_id,
                device_id=self.valid_device_id,
                heart_rate=self.valid_heart_rate,
                systolic_pressure=self.valid_systolic_pressure,
                diastolic_pressure=self.invalid_diastolic_pressure_too_low,
                fall_detected=self.valid_fall_detected
            )
        
        with self.assertRaises(ValueError):
            HealthMetricBase(
                id=1,
                uuid=self.valid_uuid,
                user_id=self.valid_user_id,
                device_id=self.valid_device_id,
                heart_rate=self.valid_heart_rate,
                systolic_pressure=self.valid_systolic_pressure,
                diastolic_pressure=self.invalid_diastolic_pressure_too_high,
                fall_detected=self.valid_fall_detected
            )
        
        # 测试创建请求模型
        with self.assertRaises(ValueError):
            HealthMetricCreateRequest(
                user_id=self.valid_user_id,
                device_id=self.valid_device_id,
                heart_rate=self.valid_heart_rate,
                systolic_pressure=self.valid_systolic_pressure,
                diastolic_pressure=self.invalid_diastolic_pressure_too_low,
                fall_detected=self.valid_fall_detected
            )
        
        with self.assertRaises(ValueError):
            HealthMetricCreateRequest(
                user_id=self.valid_user_id,
                device_id=self.valid_device_id,
                heart_rate=self.valid_heart_rate,
                systolic_pressure=self.valid_systolic_pressure,
                diastolic_pressure=self.invalid_diastolic_pressure_too_high,
                fall_detected=self.valid_fall_detected
            )
        
        # 测试更新请求模型(可选字段)
        with self.assertRaises(ValueError):
            HealthMetricUpdateRequest(
                heart_rate=self.valid_heart_rate,
                systolic_pressure=self.valid_systolic_pressure,
                diastolic_pressure=self.invalid_diastolic_pressure_too_low,
                fall_detected=self.valid_fall_detected
            )
        
        with self.assertRaises(ValueError):
            HealthMetricUpdateRequest(
                heart_rate=self.valid_heart_rate,
                systolic_pressure=self.valid_systolic_pressure,
                diastolic_pressure=self.invalid_diastolic_pressure_too_high,
                fall_detected=self.valid_fall_detected
            )

    def test_health_metric_response_uuid_conversion(self):
        """测试健康指标响应中UUID的转换"""
        # 使用bytes类型的UUID
        response_with_bytes = HealthMetricResponse(
            id=1,
            uuid=self.valid_uuid,
            user_id=self.valid_user_id,
            device_id=self.valid_device_id,
            heart_rate=self.valid_heart_rate,
            systolic_pressure=self.valid_systolic_pressure,
            diastolic_pressure=self.valid_diastolic_pressure,
            fall_detected=self.valid_fall_detected
        )
        self.assertIsInstance(response_with_bytes.uuid, str)
        self.assertEqual(response_with_bytes.uuid, self.valid_uuid_str)
        
        # 使用字符串类型的UUID
        response_with_str = HealthMetricResponse(
            id=1,
            uuid=self.valid_uuid_str,
            user_id=self.valid_user_id,
            device_id=self.valid_device_id,
            heart_rate=self.valid_heart_rate,
            systolic_pressure=self.valid_systolic_pressure,
            diastolic_pressure=self.valid_diastolic_pressure,
            fall_detected=self.valid_fall_detected
        )
        self.assertIsInstance(response_with_str.uuid, str)
        self.assertEqual(response_with_str.uuid, self.valid_uuid_str)

    def test_health_metric_update_request_optional_fields(self):
        """测试更新请求模型中可选字段的行为"""
        # 只提供心率
        update_req_hr_only = HealthMetricUpdateRequest(
            heart_rate=self.valid_heart_rate,
            systolic_pressure=None,
            diastolic_pressure=None,
            fall_detected=None
        )
        self.assertEqual(update_req_hr_only.heart_rate, self.valid_heart_rate)
        self.assertIsNone(update_req_hr_only.systolic_pressure)
        self.assertIsNone(update_req_hr_only.diastolic_pressure)
        self.assertIsNone(update_req_hr_only.fall_detected)
        
        # 只提供收缩压
        update_req_sp_only = HealthMetricUpdateRequest(
            heart_rate=None,
            systolic_pressure=self.valid_systolic_pressure,
            diastolic_pressure=None,
            fall_detected=None
        )
        self.assertIsNone(update_req_sp_only.heart_rate)
        self.assertEqual(update_req_sp_only.systolic_pressure, self.valid_systolic_pressure)
        self.assertIsNone(update_req_sp_only.diastolic_pressure)
        self.assertIsNone(update_req_sp_only.fall_detected)
        
        # 只提供舒张压
        update_req_dp_only = HealthMetricUpdateRequest(
            heart_rate=None,
            systolic_pressure=None,
            diastolic_pressure=self.valid_diastolic_pressure,
            fall_detected=None
        )
        self.assertIsNone(update_req_dp_only.heart_rate)
        self.assertIsNone(update_req_dp_only.systolic_pressure)
        self.assertEqual(update_req_dp_only.diastolic_pressure, self.valid_diastolic_pressure)
        self.assertIsNone(update_req_dp_only.fall_detected)
        
        # 只提供跌倒检测状态
        update_req_fd_only = HealthMetricUpdateRequest(
            heart_rate=None,
            systolic_pressure=None,
            diastolic_pressure=None,
            fall_detected=True
        )
        self.assertIsNone(update_req_fd_only.heart_rate)
        self.assertIsNone(update_req_fd_only.systolic_pressure)
        self.assertIsNone(update_req_fd_only.diastolic_pressure)
        self.assertEqual(update_req_fd_only.fall_detected, True)
        
        # 都不提供(虽然这可能不是实际用例，但测试边界情况)
        update_req_none = HealthMetricUpdateRequest(
            heart_rate=None,
            systolic_pressure=None,
            diastolic_pressure=None,
            fall_detected=None
        )
        self.assertIsNone(update_req_none.heart_rate)
        self.assertIsNone(update_req_none.systolic_pressure)
        self.assertIsNone(update_req_none.diastolic_pressure)
        self.assertIsNone(update_req_none.fall_detected)

if __name__ == '__main__':
    # 直接运行测试
    unittest.main()