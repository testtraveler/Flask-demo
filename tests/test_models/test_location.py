import unittest
from datetime import datetime, timedelta, timezone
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

class TestLocation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """设置测试应用和数据库"""
        cls.app = create_app('testing')
        cls.app_context = cls.app.app_context()
        cls.app_context.push()
        cls.db_session = get_db_session()
        init_db(cls.app)

    @classmethod
    def tearDownClass(cls):
        """清理测试数据库"""
        cls.db_session.close()
        drop_db(cls.app)
        cls.app_context.pop()

    def setUp(self):
        """为每个测试创建新会话并初始化数据"""
        self.session = get_db_session()
        self._clear_test_data()
        self._create_test_data()

    def tearDown(self):
        """回滚并关闭会话"""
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
        """创建测试数据"""
        # 1. 创建用户角色
        customer_role = UserRole(role_name='customer')
        companion_role = UserRole(role_name='companion')
        self.session.add_all([customer_role, companion_role])
        self.session.commit()
        
        # 存储角色ID而非实例
        self.customer_role_id = customer_role.id
        self.companion_role_id = companion_role.id
        
        # 2. 创建用户
        customer = User(
            user_role_id=self.customer_role_id,
            phone_number="13800138000",
            password_hash='customer_hash',
            password_salt='customer_salt',
            full_name='测试客户',
            email='customer@test.com'
        )
        companion_user = User(
            user_role_id=self.companion_role_id,
            phone_number="13900139000",
            password_hash='companion_hash',
            password_salt='companion_salt',
            full_name='测试陪伴者',
            email='companion@test.com'
        )
        self.session.add_all([customer, companion_user])
        self.session.commit()
        
        # 存储用户ID
        self.customer_id = customer.id
        self.companion_user_id = companion_user.id
        
        # 3. 创建认证
        certification = Certification(
            name='高级认证',
            description='高级陪伴认证'
        )
        self.session.add(certification)
        self.session.commit()
        self.certification_id = certification.id
        
        # 4. 创建陪伴者
        companion = Companion(
            user_id=self.companion_user_id,
            certification_id=self.certification_id,
        )
        self.session.add(companion)
        self.session.commit()
        self.companion_id = companion.id
        
        # 5. 创建服务类型
        service_type = ServiceType(
            name='日常陪伴',
            description='日常陪伴服务',
        )
        self.session.add(service_type)
        self.session.commit()
        self.service_type_id = service_type.id
        
        # 6. 创建订单状态
        pending_status = OrderStatus(
            status='pending',
        )
        completed_status = OrderStatus(
            status='completed',
        )
        self.session.add_all([pending_status, completed_status])
        self.session.commit()
        self.pending_status_id = pending_status.id
        self.completed_status_id = completed_status.id
        
        # 7. 创建服务订单
        service_order = ServiceOrder(
            customer_id=self.customer_id,
            companion_id=self.companion_id,
            service_type_id=self.service_type_id,
            order_status_id=self.pending_status_id,
            scheduled_time=datetime.now(timezone.utc) + timedelta(days=1),
            duration_minutes=120,
            address='北京市朝阳区'
        )
        self.session.add(service_order)
        self.session.commit()
        self.service_order_id = service_order.id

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

    def test_location_creation(self):
        """测试位置记录创建"""
        # 从数据库获取最新实例
        companion_user = self.session.get(User, self.companion_user_id)
        service_order = self.session.get(ServiceOrder, self.service_order_id)
        
        location = Location(
            user_id=companion_user.id,
            order_id=service_order.id,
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
        self.assertEqual(location.user_id, companion_user.id)
        self.assertEqual(location.order_id, service_order.id)

    def test_relationships(self):
        """测试关联关系"""
        # 从数据库获取最新实例
        companion_user = self.session.get(User, self.companion_user_id)
        service_order = self.session.get(ServiceOrder, self.service_order_id)
        
        location = Location(
            user_id=companion_user.id,
            order_id=service_order.id,
            latitude=39.9042,
            longitude=116.4074
        )
        self.session.add(location)
        self.session.commit()
        
        # 测试与User的关系
        self.assertEqual(location.user.id, companion_user.id)
        self.assertIn(location, companion_user.locations)
        
        # 测试与ServiceOrder的关系
        self.assertEqual(location.service_order.id, service_order.id)
        self.assertEqual(service_order.location.id, location.id)

    def test_required_fields(self):
        """测试必填字段验证"""
        # 从数据库获取最新实例
        service_order = self.session.get(ServiceOrder, self.service_order_id)
        
        with self.assertRaises(Exception):
            loc = Location(
                user_id=None,  # user_id 不能为 null
                order_id=service_order.id,
                latitude=39.9042,
                longitude=116.4074
            )
            self.session.add(loc)
            self.session.commit()
        self.session.rollback()

    def test_repr_method(self):
        """测试__repr__方法"""
        # 从数据库获取最新实例
        companion_user = self.session.get(User, self.companion_user_id)
        service_order = self.session.get(ServiceOrder, self.service_order_id)
        
        location = Location(
            user_id=companion_user.id,
            order_id=service_order.id,
            latitude=39.9042,
            longitude=116.4074
        )
        self.session.add(location)
        self.session.commit()
        
        repr_str = repr(location)
        self.assertIn(f"<Location {location.id}", repr_str)
        self.assertIn(f"uuid={location.uuid_str}", repr_str)
        self.assertIn(f"user_id={companion_user.id}", repr_str)
        self.assertIn(f"latitude=39.9042", repr_str)
        self.assertIn(f"longitude=116.4074", repr_str)

    def test_uuid_generation(self):
        """测试UUID自动生成"""
        # 从数据库获取最新实例
        companion_user = self.session.get(User, self.companion_user_id)
        service_order = self.session.get(ServiceOrder, self.service_order_id)
        
        location = Location(
            user_id=companion_user.id,
            order_id=service_order.id,
            latitude=39.9042,
            longitude=116.4074
        )
        self.session.add(location)
        self.session.commit()
        
        self.assertEqual(len(location.uuid), 16)  # UUID as bytes
        self.assertEqual(len(location.uuid_str), 36)  # UUID as string

    def test_timestamp_auto_generation(self):
        """测试时间戳自动生成"""
        # 从数据库获取最新实例
        companion_user = self.session.get(User, self.companion_user_id)
        service_order = self.session.get(ServiceOrder, self.service_order_id)
        
        before_create = datetime.now(timezone.utc)-timedelta(days=1)
        location = Location(
            user_id=companion_user.id,
            order_id=service_order.id,
            latitude=39.9042,
            longitude=116.4074
        )
        self.session.add(location)
        self.session.commit()
        after_create = datetime.now(timezone.utc)+timedelta(days=1)
        
        before_create = before_create.replace(tzinfo=timezone.utc)
        after_create = after_create.replace(tzinfo=timezone.utc)
        location.recorded_at = location.recorded_at.replace(tzinfo=timezone.utc)
        
        self.assertIsNotNone(location.recorded_at)
        self.assertTrue(before_create <= location.recorded_at <= after_create)

if __name__ == '__main__':
    unittest.main()