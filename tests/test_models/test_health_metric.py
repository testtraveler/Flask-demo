import unittest
from datetime import datetime, timedelta
from app import create_app
from app.db import get_db_session, init_db, drop_db
from app.models.location import Location
from app.models.user import User
from app.models.user_role import UserRole
from app.models.service_order import ServiceOrder
from app.models.companion import Companion
from app.models.certification import Certification
from app.models.service_type import ServiceType
from app.models.order_status import OrderStatus
from sqlalchemy import delete, inspect
from sqlalchemy.exc import IntegrityError

class TestLocation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """设置测试应用和数据库"""
        cls.app = create_app('testing')
        cls.app_context = cls.app.app_context()
        cls.app_context.push()
        cls.session = get_db_session()
        init_db(cls.app)

    @classmethod
    def tearDownClass(cls):
        """清理测试数据库"""
        cls.session.close()
        drop_db(cls.app)
        cls.app_context.pop()

    def setUp(self):
        """为每个测试创建新会话并清理数据"""
        self.session = get_db_session()
        self._clear_test_data()
        self._create_test_data()

    def tearDown(self):
        """回滚会话并关闭"""
        self.session.rollback()
        self.session.close()

    def _clear_test_data(self):
        """清理测试数据"""
        tables = [
            Location, ServiceOrder, Companion, 
            Certification, ServiceType, OrderStatus,
            User, UserRole
        ]
        for table in tables:
            self.session.execute(delete(table))
        self.session.commit()

    def _create_test_data(self):
        """创建测试数据（模块化基础数据创建）"""
        # 1. 创建用户角色
        self.customer_role = UserRole(role_name='customer')
        self.companion_role = UserRole(role_name='companion')
        self.session.add_all([self.customer_role, self.companion_role])
        self.session.commit()
        
        # 2. 创建用户
        self.customer = User(
            user_role_id=self.customer_role.id,
            phone_number="13800138000",
            password_hash='customer_hash',
            password_salt='customer_salt',
            full_name='测试客户',
            email='customer@test.com'
        )
        self.companion_user = User(
            user_role_id=self.companion_role.id,
            phone_number="13900139000",
            password_hash='companion_hash',
            password_salt='companion_salt',
            full_name='测试陪伴者',
            email='companion@test.com'
        )
        self.session.add_all([self.customer, self.companion_user])
        self.session.commit()
        
        # 3. 创建认证
        self.certification = Certification(
            name='高级认证',
            description='高级陪伴认证'
        )
        self.session.add(self.certification)
        self.session.commit()
        
        # 4. 创建陪伴者
        self.companion = Companion(
            user_id=self.companion_user.id,
            certification_id=self.certification.id,
        )
        self.session.add(self.companion)
        self.session.commit()
        
        # 5. 创建服务类型
        self.service_type = ServiceType(
            name='日常陪伴',
            description='日常陪伴服务',
        )
        self.session.add(self.service_type)
        self.session.commit()
        
        # 6. 创建订单状态
        self.pending_status = OrderStatus(
            status='pending',
        )
        self.completed_status = OrderStatus(
            status='completed',
        )
        self.session.add_all([self.pending_status, self.completed_status])
        self.session.commit()
        
        # 7. 创建服务订单（使用无时区时间）
        scheduled_time = datetime.now() + timedelta(days=1)
        self.service_order = ServiceOrder(
            customer_id=self.customer.id,
            companion_id=self.companion.id,
            service_type_id=self.service_type.id,
            order_status_id=self.pending_status.id,
            scheduled_time=scheduled_time,
            duration_minutes=120,
            address='北京市朝阳区'
        )
        self.session.add(self.service_order)
        self.session.commit()

    def test_model_structure(self):
        """测试模型结构是否符合预期"""
        columns = inspect(Location).columns
        
        # 测试字段类型
        self.assertEqual(str(columns.id.type), 'BIGINT')
        self.assertEqual(str(columns.uuid.type), 'BINARY(16)')
        self.assertEqual(str(columns.user_id.type), 'BIGINT')
        self.assertEqual(str(columns.order_id.type), 'BIGINT')
        self.assertEqual(str(columns.latitude.type), 'DECIMAL(9, 6)')
        self.assertEqual(str(columns.longitude.type), 'DECIMAL(9, 6)')
        self.assertEqual(str(columns.recorded_at.type), 'TIMESTAMP')
        
        # 测试约束
        self.assertTrue(columns.user_id.nullable is False)
        self.assertTrue(columns.order_id.nullable is True)
        self.assertTrue(columns.uuid.unique)
        self.assertTrue(columns.user_id.unique)

    def test_location_creation(self):
        """测试位置记录创建（细化验证逻辑）"""
        location = Location(
            user_id=self.companion_user.id,
            order_id=self.service_order.id,
            latitude=39.9042,
            longitude=116.4074
        )
        self.session.add(location)
        self.session.commit()
        
        # 验证自动生成的字段
        self.assertIsNotNone(location.id)
        self.assertIsNotNone(location.uuid)
        self.assertIsNotNone(location.recorded_at)
        
        # 验证基础字段
        self.assertEqual(float(location.latitude), 39.9042)
        self.assertEqual(float(location.longitude), 116.4074)
        self.assertEqual(location.user_id, self.companion_user.id)
        self.assertEqual(location.order_id, self.service_order.id)

    def test_relationships(self):
        """测试关联关系（强化双向关系验证）"""
        location = Location(
            user_id=self.companion_user.id,
            order_id=self.service_order.id,
            latitude=39.9042,
            longitude=116.4074
        )
        self.session.add(location)
        self.session.commit()
        
        # 测试与User的双向关系
        self.assertEqual(location.user.id, self.companion_user.id)
        self.assertIn(location, self.companion_user.locations)
        
        # 测试与ServiceOrder的双向关系
        self.assertEqual(location.service_order.id, self.service_order.id)
        self.assertEqual(self.service_order.location, location)

    def test_required_fields(self):
        """测试必填字段验证（捕获具体异常）"""
        # 测试user_id不能为空
        with self.assertRaises(IntegrityError):
            loc = Location(
                user_id=None,
                order_id=self.service_order.id,
                latitude=39.9042,
                longitude=116.4074
            )
            self.session.add(loc)
            self.session.commit()
        self.session.rollback()
        
        # 测试latitude不能为空
        with self.assertRaises(IntegrityError):
            loc = Location(
                user_id=self.companion_user.id,
                order_id=self.service_order.id,
                latitude=None,
                longitude=116.4074
            )
            self.session.add(loc)
            self.session.commit()
        self.session.rollback()
        
        # 测试longitude不能为空
        with self.assertRaises(IntegrityError):
            loc = Location(
                user_id=self.companion_user.id,
                order_id=self.service_order.id,
                latitude=39.9042,
                longitude=None
            )
            self.session.add(loc)
            self.session.commit()
        self.session.rollback()

    def test_repr_method(self):
        """测试__repr__方法（增强断言）"""
        location = Location(
            user_id=self.companion_user.id,
            order_id=self.service_order.id,
            latitude=39.9042,
            longitude=116.4074
        )
        self.session.add(location)
        self.session.commit()
        
        repr_str = repr(location)
        expected_parts = [
            f'<Location {location.id}',
            f'uuid={location.uuid_str}',
            f'user_id={self.companion_user.id}',
            f'order_id={self.service_order.id}',
            f'latitude={location.latitude}',
            f'longitude={location.longitude}',
            f'recorded_at={location.recorded_at}'
        ]
        for part in expected_parts:
            self.assertIn(part, repr_str)

    def test_uuid_generation(self):
        """测试UUID自动生成（明确验证格式）"""
        location = Location(
            user_id=self.companion_user.id,
            order_id=self.service_order.id,
            latitude=39.9042,
            longitude=116.4074
        )
        self.session.add(location)
        self.session.commit()
        
        self.assertEqual(len(location.uuid), 16)        # UUID as bytes
        self.assertEqual(len(location.uuid_str), 36)      # UUID as string
        self.assertTrue(isinstance(location.uuid, bytes))
        self.assertTrue(isinstance(location.uuid_str, str))

    def test_timestamp_auto_generation(self):
        """测试时间戳自动生成（使用时间容差）"""
        # 使用无时区时间，并添加时间容差
        before_create = datetime.now() - timedelta(seconds=10)  # 提前10秒
        location = Location(
            user_id=self.companion_user.id,
            order_id=self.service_order.id,
            latitude=39.9042,
            longitude=116.4074
        )
        self.session.add(location)
        self.session.commit()
        after_create = datetime.now() + timedelta(seconds=10)  # 延后10秒
        
        # 验证时间戳在before_create和after_create之间
        self.assertIsNotNone(location.recorded_at)
        self.assertTrue(before_create <= location.recorded_at <= after_create)

    def test_order_id_optional(self):
        """测试order_id可选性（根据模型构造函数要求传递None）"""
        # 由于Location模型的__init__方法要求order_id，这里显式传递None
        location = Location(
            user_id=self.companion_user.id,
            order_id=None,
            latitude=39.9042,
            longitude=116.4074
        )
        self.session.add(location)
        self.session.commit()
        
        retrieved = self.session.get(Location, location.id)
        self.assertIsNone(retrieved.order_id)
        self.assertEqual(retrieved.user_id, self.companion_user.id)

    def test_user_id_unique_constraint(self):
        """测试user_id唯一性约束"""
        # 创建第一个位置记录
        location1 = Location(
            user_id=self.companion_user.id,
            order_id=self.service_order.id,
            latitude=39.9042,
            longitude=116.4074
        )
        self.session.add(location1)
        self.session.commit()
        
        # 尝试为同一用户创建第二个位置记录（应失败）
        with self.assertRaises(IntegrityError):
            location2 = Location(
                user_id=self.companion_user.id,
                order_id=None,
                latitude=39.9050,
                longitude=116.4080
            )
            self.session.add(location2)
            self.session.commit()
        self.session.rollback()

if __name__ == '__main__':
    unittest.main()