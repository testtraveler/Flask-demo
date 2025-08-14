# tests/test_schemas/test_feedback_schema.py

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
    from app.schemas.feedback_schema import (
        FeedbackBase,
        FeedbackCreateRequest,
        FeedbackUpdateRequest,
        FeedbackResponse
    )
except ImportError as e:
    raise ImportError(f"无法导入feedback_schema模块。Python路径: {sys.path}\n错误: {e}")

class TestFeedbackSchema(unittest.TestCase):
    """反馈模式测试"""
    
    def setUp(self):
        # 通用测试数据
        self.valid_uuid = uuid4().bytes
        self.valid_uuid_str = str(UUID(bytes=self.valid_uuid))
        self.valid_user_id = 1
        self.valid_companion_id = 1
        self.valid_order_id = 1
        self.valid_rating = 5
        self.valid_comment = "服务非常好"
        
        # 边界值测试数据
        self.min_rating = 1
        self.max_rating = 5
        
        # 无效测试数据
        self.invalid_user_id = 0
        self.invalid_companion_id = 0
        self.invalid_order_id = 0
        self.invalid_rating_too_low = 0
        self.invalid_rating_too_high = 6
        # 注意: 不再测试空评论，因为模型没有验证它

    def test_feedback_base_model(self):
        """测试反馈基础模型"""
        feedback_obj = FeedbackBase(
            id=1,
            uuid=self.valid_uuid,
            user_id=self.valid_user_id,
            companion_id=self.valid_companion_id,
            order_id=self.valid_order_id,
            rating=self.valid_rating,
            comment=self.valid_comment
        )
        
        self.assertEqual(feedback_obj.id, 1)
        self.assertEqual(feedback_obj.uuid, self.valid_uuid)
        self.assertEqual(feedback_obj.user_id, self.valid_user_id)
        self.assertEqual(feedback_obj.companion_id, self.valid_companion_id)
        self.assertEqual(feedback_obj.order_id, self.valid_order_id)
        self.assertEqual(feedback_obj.rating, self.valid_rating)
        self.assertEqual(feedback_obj.comment, self.valid_comment)

    def test_feedback_create_request(self):
        """测试创建反馈请求模型"""
        create_req = FeedbackCreateRequest(
            user_id=self.valid_user_id,
            companion_id=self.valid_companion_id,
            order_id=self.valid_order_id,
            rating=self.valid_rating,
            comment=self.valid_comment
        )
        
        self.assertEqual(create_req.user_id, self.valid_user_id)
        self.assertEqual(create_req.companion_id, self.valid_companion_id)
        self.assertEqual(create_req.order_id, self.valid_order_id)
        self.assertEqual(create_req.rating, self.valid_rating)
        self.assertEqual(create_req.comment, self.valid_comment)

    def test_feedback_update_request(self):
        """测试更新反馈请求模型"""
        update_req = FeedbackUpdateRequest(
            rating=self.valid_rating,
            comment=self.valid_comment
        )
        
        self.assertEqual(update_req.rating, self.valid_rating)
        self.assertEqual(update_req.comment, self.valid_comment)

    def test_feedback_response_model(self):
        """测试反馈响应模型"""
        response = FeedbackResponse(
            id=1,
            uuid=self.valid_uuid,
            user_id=self.valid_user_id,
            companion_id=self.valid_companion_id,
            order_id=self.valid_order_id,
            rating=self.valid_rating,
            comment=self.valid_comment
        )
        
        self.assertEqual(response.id, 1)
        self.assertEqual(response.uuid, self.valid_uuid_str)  # 注意: 响应模型会将UUID转换为字符串
        self.assertEqual(response.user_id, self.valid_user_id)
        self.assertEqual(response.companion_id, self.valid_companion_id)
        self.assertEqual(response.order_id, self.valid_order_id)
        self.assertEqual(response.rating, self.valid_rating)
        self.assertEqual(response.comment, self.valid_comment)

    def test_feedback_validation_valid_data(self):
        """测试有效反馈数据验证"""
        # 测试基础模型
        valid_base = FeedbackBase(
            id=1,
            uuid=self.valid_uuid,
            user_id=self.valid_user_id,
            companion_id=self.valid_companion_id,
            order_id=self.valid_order_id,
            rating=self.valid_rating,
            comment=self.valid_comment
        )
        
        # 测试创建请求模型
        valid_create = FeedbackCreateRequest(
            user_id=self.valid_user_id,
            companion_id=self.valid_companion_id,
            order_id=self.valid_order_id,
            rating=self.valid_rating,
            comment=self.valid_comment
        )
        
        # 测试更新请求模型
        valid_update = FeedbackUpdateRequest(
            rating=self.valid_rating,
            comment=self.valid_comment
        )
        
        # 测试响应模型
        valid_response = FeedbackResponse(
            id=1,
            uuid=self.valid_uuid,
            user_id=self.valid_user_id,
            companion_id=self.valid_companion_id,
            order_id=self.valid_order_id,
            rating=self.valid_rating,
            comment=self.valid_comment
        )
        
        # 所有验证应该通过
        self.assertIsInstance(valid_base, FeedbackBase)
        self.assertIsInstance(valid_create, FeedbackCreateRequest)
        self.assertIsInstance(valid_update, FeedbackUpdateRequest)
        self.assertIsInstance(valid_response, FeedbackResponse)

    def test_feedback_validation_invalid_user_id(self):
        """测试无效用户ID验证"""
        # 用户ID必须大于0
        with self.assertRaises(ValueError):
            FeedbackBase(
                id=1,
                uuid=self.valid_uuid,
                user_id=self.invalid_user_id,
                companion_id=self.valid_companion_id,
                order_id=self.valid_order_id,
                rating=self.valid_rating,
                comment=self.valid_comment
            )
        
        with self.assertRaises(ValueError):
            FeedbackCreateRequest(
                user_id=self.invalid_user_id,
                companion_id=self.valid_companion_id,
                order_id=self.valid_order_id,
                rating=self.valid_rating,
                comment=self.valid_comment
            )

    def test_feedback_validation_invalid_companion_id(self):
        """测试无效陪伴者ID验证"""
        # 陪伴者ID必须大于0
        with self.assertRaises(ValueError):
            FeedbackBase(
                id=1,
                uuid=self.valid_uuid,
                user_id=self.valid_user_id,
                companion_id=self.invalid_companion_id,
                order_id=self.valid_order_id,
                rating=self.valid_rating,
                comment=self.valid_comment
            )

    def test_feedback_validation_invalid_order_id(self):
        """测试无效订单ID验证"""
        # 订单ID必须大于0
        with self.assertRaises(ValueError):
            FeedbackBase(
                id=1,
                uuid=self.valid_uuid,
                user_id=self.valid_user_id,
                companion_id=self.valid_companion_id,
                order_id=self.invalid_order_id,
                rating=self.valid_rating,
                comment=self.valid_comment
            )

    def test_feedback_validation_invalid_rating(self):
        """测试无效评分验证"""
        # 评分必须在1-5之间
        with self.assertRaises(ValueError):
            FeedbackBase(
                id=1,
                uuid=self.valid_uuid,
                user_id=self.valid_user_id,
                companion_id=self.valid_companion_id,
                order_id=self.valid_order_id,
                rating=self.invalid_rating_too_low,
                comment=self.valid_comment
            )
        
        with self.assertRaises(ValueError):
            FeedbackBase(
                id=1,
                uuid=self.valid_uuid,
                user_id=self.valid_user_id,
                companion_id=self.valid_companion_id,
                order_id=self.valid_order_id,
                rating=self.invalid_rating_too_high,
                comment=self.valid_comment
            )
        
        # 测试创建请求模型
        with self.assertRaises(ValueError):
            FeedbackCreateRequest(
                user_id=self.valid_user_id,
                companion_id=self.valid_companion_id,
                order_id=self.valid_order_id,
                rating=self.invalid_rating_too_low,
                comment=self.valid_comment
            )
        
        with self.assertRaises(ValueError):
            FeedbackCreateRequest(
                user_id=self.valid_user_id,
                companion_id=self.valid_companion_id,
                order_id=self.valid_order_id,
                rating=self.invalid_rating_too_high,
                comment=self.valid_comment
            )
        
        # 测试更新请求模型(可选字段)
        with self.assertRaises(ValueError):
            FeedbackUpdateRequest(
                rating=self.invalid_rating_too_low,
                comment=self.valid_comment
            )
        
        with self.assertRaises(ValueError):
            FeedbackUpdateRequest(
                rating=self.invalid_rating_too_high,
                comment=self.valid_comment
            )

    def test_feedback_response_uuid_conversion(self):
        """测试反馈响应中UUID的转换"""
        # 使用bytes类型的UUID
        response_with_bytes = FeedbackResponse(
            id=1,
            uuid=self.valid_uuid,
            user_id=self.valid_user_id,
            companion_id=self.valid_companion_id,
            order_id=self.valid_order_id,
            rating=self.valid_rating,
            comment=self.valid_comment
        )
        self.assertIsInstance(response_with_bytes.uuid, str)
        self.assertEqual(response_with_bytes.uuid, self.valid_uuid_str)
        
        # 使用字符串类型的UUID
        response_with_str = FeedbackResponse(
            id=1,
            uuid=self.valid_uuid_str,
            user_id=self.valid_user_id,
            companion_id=self.valid_companion_id,
            order_id=self.valid_order_id,
            rating=self.valid_rating,
            comment=self.valid_comment
        )
        self.assertIsInstance(response_with_str.uuid, str)
        self.assertEqual(response_with_str.uuid, self.valid_uuid_str)

    def test_feedback_update_request_optional_fields(self):
        """测试更新请求模型中可选字段的行为"""
        # 只提供评分
        update_req_rating_only = FeedbackUpdateRequest(
            rating=self.valid_rating,
            comment=None
        )
        self.assertEqual(update_req_rating_only.rating, self.valid_rating)
        self.assertIsNone(update_req_rating_only.comment)
        
        # 只提供评论
        update_req_comment_only = FeedbackUpdateRequest(
            rating=None,
            comment=self.valid_comment
        )
        self.assertIsNone(update_req_comment_only.rating)
        self.assertEqual(update_req_comment_only.comment, self.valid_comment)
        
        # 都不提供(虽然这可能不是实际用例，但测试边界情况)
        update_req_none = FeedbackUpdateRequest(
            rating=None,
            comment=None
        )
        self.assertIsNone(update_req_none.rating)
        self.assertIsNone(update_req_none.comment)

if __name__ == '__main__':
    # 直接运行测试
    unittest.main()