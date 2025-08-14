# tests/test_schemas/test_location_schema.py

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
    from app.schemas.location_schema import (
        LocationBase,
        LocationCreateRequest,
        LocationUpdateRequest,
        LocationResponse
    )
except ImportError as e:
    raise ImportError(f"无法导入location_schema模块。Python路径: {sys.path}\n错误: {e}")

class TestLocationSchema(unittest.TestCase):
    """位置模式测试"""
    
    def setUp(self):
        # 通用测试数据
        self.valid_uuid = uuid4().bytes
        self.valid_uuid_str = str(UUID(bytes=self.valid_uuid))
        self.valid_user_id = 1
        self.valid_order_id = 1
        self.valid_latitude = 39.9042
        self.valid_longitude = 116.4074
        
        # 边界值测试数据
        self.min_latitude = -90.0
        self.max_latitude = 90.0
        self.min_longitude = -180.0
        self.max_longitude = 180.0
        
        # 无效测试数据
        self.invalid_user_id = 0
        self.invalid_order_id = 0
        self.invalid_latitude_too_low = -90.000001
        self.invalid_latitude_too_high = 90.000001
        self.invalid_longitude_too_low = -180.000001
        self.invalid_longitude_too_high = 180.000001

    def test_location_base_model(self):
        """测试位置基础模型"""
        location_obj = LocationBase(
            id=1,
            uuid=self.valid_uuid,
            user_id=self.valid_user_id,
            order_id=self.valid_order_id,
            latitude=self.valid_latitude,
            longitude=self.valid_longitude
        )
        
        self.assertEqual(location_obj.id, 1)
        self.assertEqual(location_obj.uuid, self.valid_uuid)
        self.assertEqual(location_obj.user_id, self.valid_user_id)
        self.assertEqual(location_obj.order_id, self.valid_order_id)
        self.assertEqual(location_obj.latitude, self.valid_latitude)
        self.assertEqual(location_obj.longitude, self.valid_longitude)

    def test_location_create_request(self):
        """测试创建位置请求模型"""
        create_req = LocationCreateRequest(
            user_id=self.valid_user_id,
            order_id=self.valid_order_id,
            latitude=self.valid_latitude,
            longitude=self.valid_longitude
        )
        
        self.assertEqual(create_req.user_id, self.valid_user_id)
        self.assertEqual(create_req.order_id, self.valid_order_id)
        self.assertEqual(create_req.latitude, self.valid_latitude)
        self.assertEqual(create_req.longitude, self.valid_longitude)

    def test_location_update_request(self):
        """测试更新位置请求模型"""
        update_req = LocationUpdateRequest(
            latitude=self.valid_latitude,
            longitude=self.valid_longitude
        )
        
        self.assertEqual(update_req.latitude, self.valid_latitude)
        self.assertEqual(update_req.longitude, self.valid_longitude)

    def test_location_response_model(self):
        """测试位置响应模型"""
        response = LocationResponse(
            id=1,
            uuid=self.valid_uuid,
            user_id=self.valid_user_id,
            order_id=self.valid_order_id,
            latitude=self.valid_latitude,
            longitude=self.valid_longitude
        )
        
        self.assertEqual(response.id, 1)
        self.assertEqual(response.uuid, self.valid_uuid_str)  # 注意: 响应模型会将UUID转换为字符串
        self.assertEqual(response.user_id, self.valid_user_id)
        self.assertEqual(response.order_id, self.valid_order_id)
        self.assertEqual(response.latitude, self.valid_latitude)
        self.assertEqual(response.longitude, self.valid_longitude)

    def test_location_validation_valid_data(self):
        """测试有效位置数据验证"""
        # 测试基础模型
        valid_base = LocationBase(
            id=1,
            uuid=self.valid_uuid,
            user_id=self.valid_user_id,
            order_id=self.valid_order_id,
            latitude=self.valid_latitude,
            longitude=self.valid_longitude
        )
        
        # 测试创建请求模型
        valid_create = LocationCreateRequest(
            user_id=self.valid_user_id,
            order_id=self.valid_order_id,
            latitude=self.valid_latitude,
            longitude=self.valid_longitude
        )
        
        # 测试更新请求模型
        valid_update = LocationUpdateRequest(
            latitude=self.valid_latitude,
            longitude=self.valid_longitude
        )
        
        # 测试响应模型
        valid_response = LocationResponse(
            id=1,
            uuid=self.valid_uuid,
            user_id=self.valid_user_id,
            order_id=self.valid_order_id,
            latitude=self.valid_latitude,
            longitude=self.valid_longitude
        )
        
        # 所有验证应该通过
        self.assertIsInstance(valid_base, LocationBase)
        self.assertIsInstance(valid_create, LocationCreateRequest)
        self.assertIsInstance(valid_update, LocationUpdateRequest)
        self.assertIsInstance(valid_response, LocationResponse)

    def test_location_validation_invalid_user_id(self):
        """测试无效用户ID验证"""
        # 用户ID必须大于0
        with self.assertRaises(ValueError):
            LocationBase(
                id=1,
                uuid=self.valid_uuid,
                user_id=self.invalid_user_id,
                order_id=self.valid_order_id,
                latitude=self.valid_latitude,
                longitude=self.valid_longitude
            )
        
        with self.assertRaises(ValueError):
            LocationCreateRequest(
                user_id=self.invalid_user_id,
                order_id=self.valid_order_id,
                latitude=self.valid_latitude,
                longitude=self.valid_longitude
            )

    def test_location_validation_invalid_order_id(self):
        """测试无效订单ID验证"""
        # 订单ID必须大于0(如果提供)
        with self.assertRaises(ValueError):
            LocationBase(
                id=1,
                uuid=self.valid_uuid,
                user_id=self.valid_user_id,
                order_id=self.invalid_order_id,
                latitude=self.valid_latitude,
                longitude=self.valid_longitude
            )

    def test_location_validation_invalid_latitude(self):
        """测试无效纬度验证"""
        # 纬度必须在-90到90之间
        with self.assertRaises(ValueError):
            LocationBase(
                id=1,
                uuid=self.valid_uuid,
                user_id=self.valid_user_id,
                order_id=self.valid_order_id,
                latitude=self.invalid_latitude_too_low,
                longitude=self.valid_longitude
            )
        
        with self.assertRaises(ValueError):
            LocationBase(
                id=1,
                uuid=self.valid_uuid,
                user_id=self.valid_user_id,
                order_id=self.valid_order_id,
                latitude=self.invalid_latitude_too_high,
                longitude=self.valid_longitude
            )
        
        # 测试创建请求模型
        with self.assertRaises(ValueError):
            LocationCreateRequest(
                user_id=self.valid_user_id,
                order_id=self.valid_order_id,
                latitude=self.invalid_latitude_too_low,
                longitude=self.valid_longitude
            )
        
        with self.assertRaises(ValueError):
            LocationCreateRequest(
                user_id=self.valid_user_id,
                order_id=self.valid_order_id,
                latitude=self.invalid_latitude_too_high,
                longitude=self.valid_longitude
            )
        
        # 测试更新请求模型(可选字段)
        with self.assertRaises(ValueError):
            LocationUpdateRequest(
                latitude=self.invalid_latitude_too_low,
                longitude=self.valid_longitude
            )
        
        with self.assertRaises(ValueError):
            LocationUpdateRequest(
                latitude=self.invalid_latitude_too_high,
                longitude=self.valid_longitude
            )

    def test_location_validation_invalid_longitude(self):
        """测试无效经度验证"""
        # 经度必须在-180到180之间
        with self.assertRaises(ValueError):
            LocationBase(
                id=1,
                uuid=self.valid_uuid,
                user_id=self.valid_user_id,
                order_id=self.valid_order_id,
                latitude=self.valid_latitude,
                longitude=self.invalid_longitude_too_low
            )
        
        with self.assertRaises(ValueError):
            LocationBase(
                id=1,
                uuid=self.valid_uuid,
                user_id=self.valid_user_id,
                order_id=self.valid_order_id,
                latitude=self.valid_latitude,
                longitude=self.invalid_longitude_too_high
            )
        
        # 测试创建请求模型
        with self.assertRaises(ValueError):
            LocationCreateRequest(
                user_id=self.valid_user_id,
                order_id=self.valid_order_id,
                latitude=self.valid_latitude,
                longitude=self.invalid_longitude_too_low
            )
        
        with self.assertRaises(ValueError):
            LocationCreateRequest(
                user_id=self.valid_user_id,
                order_id=self.valid_order_id,
                latitude=self.valid_latitude,
                longitude=self.invalid_longitude_too_high
            )
        
        # 测试更新请求模型(可选字段)
        with self.assertRaises(ValueError):
            LocationUpdateRequest(
                latitude=self.valid_latitude,
                longitude=self.invalid_longitude_too_low
            )
        
        with self.assertRaises(ValueError):
            LocationUpdateRequest(
                latitude=self.valid_latitude,
                longitude=self.invalid_longitude_too_high
            )

    def test_location_response_uuid_conversion(self):
        """测试位置响应中UUID的转换"""
        # 使用bytes类型的UUID
        response_with_bytes = LocationResponse(
            id=1,
            uuid=self.valid_uuid,
            user_id=self.valid_user_id,
            order_id=self.valid_order_id,
            latitude=self.valid_latitude,
            longitude=self.valid_longitude
        )
        self.assertIsInstance(response_with_bytes.uuid, str)
        self.assertEqual(response_with_bytes.uuid, self.valid_uuid_str)
        
        # 使用字符串类型的UUID
        response_with_str = LocationResponse(
            id=1,
            uuid=self.valid_uuid_str,
            user_id=self.valid_user_id,
            order_id=self.valid_order_id,
            latitude=self.valid_latitude,
            longitude=self.valid_longitude
        )
        self.assertIsInstance(response_with_str.uuid, str)
        self.assertEqual(response_with_str.uuid, self.valid_uuid_str)

    def test_location_update_request_optional_fields(self):
        """测试更新请求模型中可选字段的行为"""
        # 只提供纬度
        update_req_lat_only = LocationUpdateRequest(
            latitude=self.valid_latitude,
            longitude=None
        )
        self.assertEqual(update_req_lat_only.latitude, self.valid_latitude)
        self.assertIsNone(update_req_lat_only.longitude)
        
        # 只提供经度
        update_req_lon_only = LocationUpdateRequest(
            latitude=None,
            longitude=self.valid_longitude
        )
        self.assertIsNone(update_req_lon_only.latitude)
        self.assertEqual(update_req_lon_only.longitude, self.valid_longitude)
        
        # 都不提供(虽然这可能不是实际用例，但测试边界情况)
        update_req_none = LocationUpdateRequest(
            latitude=None,
            longitude=None
        )
        self.assertIsNone(update_req_none.latitude)
        self.assertIsNone(update_req_none.longitude)

if __name__ == '__main__':
    # 直接运行测试
    unittest.main()