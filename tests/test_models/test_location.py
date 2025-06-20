import unittest
from app.model import engine
from app.models import Base
from app.models.location import Location
from app.models.user import User
from app.models.user_role import UserRole
from app.models.service_order import ServiceOrder
from sqlalchemy.orm import sessionmaker
from sqlalchemy import delete, inspect
from datetime import datetime

class TestLocation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """设置测试数据库和会话"""
        cls.Session = sessionmaker(bind=engine)
        Base.metadata.drop_all(engine)
        Base.metadata.create_all(engine)

    @classmethod
    def tearDownClass(cls):
        """清理测试数据库"""
        Base.metadata.drop_all(engine)

    def setUp(self):
        """为每个测试创建新会话"""
        self.session = self.Session()

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        # 额外清理：删除所有Location记录（确保测试间数据隔离）
        self.session.execute(delete(Location))
        self.session.commit()
        self.session.close()

    def test_model_attributes(self):
        """测试Location是否具有正确的属性"""
        self.assertTrue(hasattr(Location, 'id'))
        self.assertTrue(hasattr(Location, 'uuid'))
        self.assertTrue(hasattr(Location, 'user_id'))
        self.assertTrue(hasattr(Location, 'order_id'))
        self.assertTrue(hasattr(Location, 'latitude'))
        self.assertTrue(hasattr(Location, 'longitude'))
        self.assertTrue(hasattr(Location, 'recorded_at'))

    def test_field_types_and_constraints(self):
        """测试字段类型和约束"""
        columns = inspect(Location).columns
        
        # 验证id字段
        self.assertEqual(columns.id.type.__class__.__name__, 'BIGINT')
        self.assertTrue(columns.id.primary_key)
        self.assertTrue(columns.id.autoincrement)
        
        # 验证uuid字段
        self.assertEqual(columns.uuid.type.__class__.__name__, 'BINARY')
        self.assertEqual(columns.uuid.type.length, 16)
        self.assertTrue(columns.uuid.unique)
        
        # 验证user_id字段
        self.assertEqual(columns.user_id.type.__class__.__name__, 'BIGINT')
        self.assertFalse(columns.user_id.nullable)
        
        # 验证order_id字段
        self.assertEqual(columns.order_id.type.__class__.__name__, 'BIGINT')
        self.assertTrue(columns.order_id.nullable)
        
        # 验证latitude字段
        self.assertEqual(columns.latitude.type.__class__.__name__, 'DECIMAL')
        self.assertFalse(columns.latitude.nullable)
        
        # 验证longitude字段
        self.assertEqual(columns.longitude.type.__class__.__name__, 'DECIMAL')
        self.assertFalse(columns.longitude.nullable)
        
        # 验证recorded_at字段
        self.assertEqual(columns.recorded_at.type.__class__.__name__, 'TIMESTAMP')
        self.assertFalse(columns.recorded_at.nullable)

    def test_create_location(self):
        """测试创建新的Location"""
        # 创建一个用户角色
        role = UserRole(role_name='customer')
        self.session.add(role)
        self.session.commit()
        
        # 创建一个用户
        user = User(
            user_role_id=role.id,
            phone_number='1234567890',
            password_hash='test_hash',
            full_name='Test User'
        )
        self.session.add(user)
        self.session.commit()
        
        # 创建一个服务订单
        service_order = ServiceOrder(
            customer_id=user.id,
            service_type_id=1,  # 假设存在一个服务类型ID为1
            order_status_id=1,  # 假设存在一个订单状态ID为1
            scheduled_time=datetime.utcnow(),
            duration_minutes=60,
            address='Test Address'
        )
        self.session.add(service_order)
        self.session.commit()
        
        # 创建一个位置
        location = Location(
            user_id=user.id,
            order_id=service_order.id,
            latitude=34.0522,
            longitude=-118.2437
        )
        self.session.add(location)
        self.session.commit()
        
        retrieved = self.session.get(Location, location.id)
        self.assertEqual(retrieved.latitude, 34.0522)
        self.assertEqual(retrieved.longitude, -118.2437)
        self.assertIsNotNone(retrieved.uuid)  # 验证UUID自动生成

    def test_unique_user_id_constraint(self):
        """测试用户ID唯一性约束"""
        # 创建一个用户角色
        role = UserRole(role_name='customer')
        self.session.add(role)
        self.session.commit()
        
        # 创建一个用户
        user = User(
            user_role_id=role.id,
            phone_number='1234567890',
            password_hash='test_hash',
            full_name='Test User'
        )
        self.session.add(user)
        self.session.commit()
        
        # 创建一个服务订单
        service_order = ServiceOrder(
            customer_id=user.id,
            service_type_id=1,  # 假设存在一个服务类型ID为1
            order_status_id=1,  # 假设存在一个订单状态ID为1
            scheduled_time=datetime.utcnow(),
            duration_minutes=60,
            address='Test Address'
        )
        self.session.add(service_order)
        self.session.commit()
        
        # 创建第一个位置
        location1 = Location(
            user_id=user.id,
            order_id=service_order.id,
            latitude=34.0522,
            longitude=-118.2437
        )
        self.session.add(location1)
        self.session.commit()
        
        # 创建第二个位置，使用相同的user_id
        location2 = Location(
            user_id=user.id,
            order_id=None,
            latitude=34.0523,
            longitude=-118.2438
        )
        self.session.add(location2)
        with self.assertRaises(Exception):
            self.session.commit()
        self.session.rollback()

    def test_unique_order_id_constraint(self):
        """测试服务订单ID唯一性约束"""
        # 创建一个用户角色
        role = UserRole(role_name='customer')
        self.session.add(role)
        self.session.commit()
        
        # 创建一个用户
        user = User(
            user_role_id=role.id,
            phone_number='1234567890',
            password_hash='test_hash',
            full_name='Test User'
        )
        self.session.add(user)
        self.session.commit()
        
        # 创建一个服务订单
        service_order = ServiceOrder(
            customer_id=user.id,
            service_type_id=1,  # 假设存在一个服务类型ID为1
            order_status_id=1,  # 假设存在一个订单状态ID为1
            scheduled_time=datetime.utcnow(),
            duration_minutes=60,
            address='Test Address'
        )
        self.session.add(service_order)
        self.session.commit()
        
        # 创建第一个位置
        location1 = Location(
            user_id=user.id,
            order_id=service_order.id,
            latitude=34.0522,
            longitude=-118.2437
        )
        self.session.add(location1)
        self.session.commit()
        
        # 创建第二个位置，使用相同的order_id
        location2 = Location(
            user_id=None,
            order_id=service_order.id,
            latitude=34.0523,
            longitude=-118.2438
        )
        self.session.add(location2)
        with self.assertRaises(Exception):
            self.session.commit()
        self.session.rollback()

    def test_required_fields(self):
        """测试必填字段约束"""
        with self.assertRaises(Exception):
            location = Location(
                user_id=None,
                order_id=None,
                latitude=None,
                longitude=None
            )
            self.session.add(location)
            self.session.commit()
        self.session.rollback()

    def test_boundary_conditions(self):
        """测试边界条件"""
        # 创建一个用户角色
        role = UserRole(role_name='customer')
        self.session.add(role)
        self.session.commit()
        
        # 创建一个用户
        user = User(
            user_role_id=role.id,
            phone_number='1234567890',
            password_hash='test_hash',
            full_name='Test User'
        )
        self.session.add(user)
        self.session.commit()
        
        # 创建一个服务订单
        service_order = ServiceOrder(
            customer_id=user.id,
            service_type_id=1,  # 假设存在一个服务类型ID为1
            order_status_id=1,  # 假设存在一个订单状态ID为1
            scheduled_time=datetime.utcnow(),
            duration_minutes=60,
            address='Test Address'
        )
        self.session.add(service_order)
        self.session.commit()
        
        # 测试纬度和经度的最大值
        max_latitude = 90.0
        max_longitude = 180.0
        location = Location(
            user_id=user.id,
            order_id=service_order.id,
            latitude=max_latitude,
            longitude=max_longitude
        )
        self.session.add(location)
        self.session.commit()
        
        # 测试超过纬度和经度的最大值
        with self.assertRaises(Exception):
            location = Location(
                user_id=user.id,
                order_id=service_order.id,
                latitude=max_latitude + 1,
                longitude=max_longitude + 1
            )
            self.session.add(location)
            self.session.commit()
        self.session.rollback()

    def test_repr_method(self):
        """测试__repr__方法"""
        # 创建一个用户角色
        role = UserRole(role_name='customer')
        self.session.add(role)
        self.session.commit()
        
        # 创建一个用户
        user = User(
            user_role_id=role.id,
            phone_number='1234567890',
            password_hash='test_hash',
            full_name='Test User'
        )
        self.session.add(user)
        self.session.commit()
        
        # 创建一个服务订单
        service_order = ServiceOrder(
            customer_id=user.id,
            service_type_id=1,  # 假设存在一个服务类型ID为1
            order_status_id=1,  # 假设存在一个订单状态ID为1
            scheduled_time=datetime.utcnow(),
            duration_minutes=60,
            address='Test Address'
        )
        self.session.add(service_order)
        self.session.commit()
        
        # 创建一个位置
        location = Location(
            user_id=user.id,
            order_id=service_order.id,
            latitude=34.0522,
            longitude=-118.2437
        )
        self.session.add(location)
        self.session.commit()
        expected_repr = (f'<Location {location.id} uuid={location.uuid_str}'
                        f' user_id={location.user_id} order_id={location.order_id}'
                        f' latitude=34.0522 longitude=-118.2437'
                        f' recorded_at={location.recorded_at}>')
        self.assertEqual(repr(location), expected_repr)

if __name__ == '__main__':
    unittest.main()