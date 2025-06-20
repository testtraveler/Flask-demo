import unittest
from datetime import datetime
from uuid_extensions import uuid7, uuid7str
from app.model import engine
from app.models import Base
from app.models.service_order import ServiceOrder
from app.models.user import User
from app.models.user_role import UserRole
from app.models.service_type import ServiceType
from app.models.order_status import OrderStatus
from app.models.companion import Companion
from sqlalchemy.orm import sessionmaker
from sqlalchemy import delete, inspect

class TestServiceOrder(unittest.TestCase):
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
        # 额外清理：删除所有ServiceOrder记录（确保测试间数据隔离）
        self.session.execute(delete(ServiceOrder))
        self.session.commit()
        self.session.close()

    def test_model_attributes(self):
        """测试ServiceOrder是否具有正确的属性"""
        self.assertTrue(hasattr(ServiceOrder, 'id'))
        self.assertTrue(hasattr(ServiceOrder, 'uuid'))
        self.assertTrue(hasattr(ServiceOrder, 'customer_id'))
        self.assertTrue(hasattr(ServiceOrder, 'companion_id'))
        self.assertTrue(hasattr(ServiceOrder, 'service_type_id'))
        self.assertTrue(hasattr(ServiceOrder, 'order_status_id'))
        self.assertTrue(hasattr(ServiceOrder, 'scheduled_time'))
        self.assertTrue(hasattr(ServiceOrder, 'duration_minutes'))
        self.assertTrue(hasattr(ServiceOrder, 'address'))
        self.assertTrue(hasattr(ServiceOrder, 'created_at'))
        self.assertTrue(hasattr(ServiceOrder, 'completed_at'))

    def test_field_types_and_constraints(self):
        """测试字段类型和约束"""
        columns = inspect(ServiceOrder).columns
        
        # 验证id字段
        self.assertEqual(columns.id.type.__class__.__name__, 'BIGINT')
        self.assertTrue(columns.id.primary_key)
        self.assertTrue(columns.id.autoincrement)
        
        # 验证uuid字段
        self.assertEqual(columns.uuid.type.__class__.__name__, 'BINARY')
        self.assertEqual(columns.uuid.type.length, 16)
        self.assertTrue(columns.uuid.unique)
        
        # 验证customer_id字段
        self.assertEqual(columns.customer_id.type.__class__.__name__, 'BIGINT')
        self.assertFalse(columns.customer_id.nullable)
        
        # 验证companion_id字段
        self.assertEqual(columns.companion_id.type.__class__.__name__, 'BIGINT')
        self.assertFalse(columns.companion_id.nullable)
        
        # 验证service_type_id字段
        self.assertEqual(columns.service_type_id.type.__class__.__name__, 'BIGINT')
        self.assertFalse(columns.service_type_id.nullable)
        
        # 验证order_status_id字段
        self.assertEqual(columns.order_status_id.type.__class__.__name__, 'BIGINT')
        self.assertFalse(columns.order_status_id.nullable)
        
        # 验证scheduled_time字段
        self.assertEqual(columns.scheduled_time.type.__class__.__name__, 'TIMESTAMP')
        self.assertFalse(columns.scheduled_time.nullable)
        
        # 验证duration_minutes字段
        self.assertEqual(columns.duration_minutes.type.__class__.__name__, 'INTEGER')
        self.assertFalse(columns.duration_minutes.nullable)
        
        # 验证address字段
        self.assertEqual(columns.address.type.__class__.__name__, 'VARCHAR')
        self.assertEqual(columns.address.type.length, 255)
        self.assertFalse(columns.address.nullable)
        
        # 验证created_at字段
        self.assertEqual(columns.created_at.type.__class__.__name__, 'TIMESTAMP')
        self.assertFalse(columns.created_at.nullable)
        
        # 验证completed_at字段
        self.assertEqual(columns.completed_at.type.__class__.__name__, 'TIMESTAMP')
        self.assertTrue(columns.completed_at.nullable)

    def test_create_service_order(self):
        """测试创建新的ServiceOrder"""
        # 创建一个用户角色
        role = UserRole(role_name='customer')
        self.session.add(role)
        self.session.commit()
        
        # 创建一个用户
        customer = User(
            user_role_id=role.id,
            phone_number='1234567890',
            password_hash='test_hash',
            full_name='Test Customer'
        )
        self.session.add(customer)
        self.session.commit()
        
        # 创建一个陪伴者
        companion = Companion(
            user_role_id=role.id,
            phone_number='0987654321',
            password_hash='test_hash',
            full_name='Test Companion'
        )
        self.session.add(companion)
        self.session.commit()
        
        # 创建一个服务类型
        service_type = ServiceType(name='Test Service', description='Test service description')
        self.session.add(service_type)
        self.session.commit()
        
        # 创建一个订单状态
        order_status = OrderStatus(status='pending')
        self.session.add(order_status)
        self.session.commit()
        
        # 创建一个服务订单
        service_order = ServiceOrder(
            customer_id=customer.id,
            companion_id=companion.id,
            service_type_id=service_type.id,
            order_status_id=order_status.id,
            scheduled_time=datetime.utcnow(),
            duration_minutes=60,
            address='Test Address'
        )
        self.session.add(service_order)
        self.session.commit()
        
        retrieved = self.session.get(ServiceOrder, service_order.id)
        self.assertEqual(retrieved.address, 'Test Address')
        self.assertEqual(len(retrieved.uuid), 16)  # 验证UUID自动生成

    def test_base_methods(self):
        """测试Base类提供的方法"""
        # 创建一个用户角色
        role = UserRole(role_name='customer')
        self.session.add(role)
        self.session.commit()
        
        # 创建一个用户
        customer = User(
            user_role_id=role.id,
            phone_number='1234567890',
            password_hash='test_hash',
            full_name='Test Customer'
        )
        self.session.add(customer)
        self.session.commit()
        
        # 创建一个陪伴者
        companion = Companion(
            user_role_id=role.id,
            phone_number='0987654321',
            password_hash='test_hash',
            full_name='Test Companion'
        )
        self.session.add(companion)
        self.session.commit()
        
        # 创建一个服务类型
        service_type = ServiceType(name='Test Service', description='Test service description')
        self.session.add(service_type)
        self.session.commit()
        
        # 创建一个订单状态
        order_status = OrderStatus(status='pending')
        self.session.add(order_status)
        self.session.commit()
        
        # 创建一个服务订单
        service_order = ServiceOrder(
            customer_id=customer.id,
            companion_id=companion.id,
            service_type_id=service_type.id,
            order_status_id=order_status.id,
            scheduled_time=datetime.utcnow(),
            duration_minutes=60,
            address='Test Address'
        )
        self.session.add(service_order)
        self.session.commit()
        
        # 测试get_by_uuid
        retrieved = ServiceOrder.get_by_uuid(self.session, service_order.uuid)
        self.assertEqual(retrieved.id, service_order.id)
        
        # 测试get_uuid_str_by_id
        uuid_str = ServiceOrder.get_uuid_str_by_id(self.session, service_order.id)
        self.assertIsInstance(uuid_str, str)
        self.assertEqual(len(uuid_str), 36)  # UUID字符串长度
        
        # 测试get_id_by_uuid_str
        retrieved_id = ServiceOrder.get_id_by_uuid_str(self.session, service_order.uuid_str)
        self.assertEqual(retrieved_id, service_order.id)
        
        # 测试get_uuid_by_id (返回bytes)
        uuid_bytes = ServiceOrder.get_uuid_by_id(self.session, service_order.id)
        self.assertIsInstance(uuid_bytes, bytes)
        self.assertEqual(len(uuid_bytes), 16)
        
        # 测试get_id_by_uuid
        retrieved_id = ServiceOrder.get_id_by_uuid(self.session, service_order.uuid)
        self.assertEqual(retrieved_id, service_order.id)
        
        # 测试to_dict方法
        service_order_dict = service_order.to_dict()
        self.assertEqual(service_order_dict['address'], 'Test Address')
        self.assertEqual(service_order_dict['uuid'], service_order.uuid_str)

    def test_service_order_relationship(self):
        """测试与User模型的关系"""
        # 创建一个用户角色
        role = UserRole(role_name='customer')
        self.session.add(role)
        self.session.commit()
        
        # 创建一个用户
        customer = User(
            user_role_id=role.id,
            phone_number='1234567890',
            password_hash='test_hash',
            full_name='Test Customer'
        )
        self.session.add(customer)
        self.session.commit()
        
        # 创建一个陪伴者
        companion = Companion(
            user_role_id=role.id,
            phone_number='0987654321',
            password_hash='test_hash',
            full_name='Test Companion'
        )
        self.session.add(companion)
        self.session.commit()
        
        # 创建一个服务类型
        service_type = ServiceType(name='Test Service', description='Test service description')
        self.session.add(service_type)
        self.session.commit()
        
        # 创建一个订单状态
        order_status = OrderStatus(status='pending')
        self.session.add(order_status)
        self.session.commit()
        
        # 创建一个服务订单
        service_order = ServiceOrder(
            customer_id=customer.id,
            companion_id=companion.id,
            service_type_id=service_type.id,
            order_status_id=order_status.id,
            scheduled_time=datetime.utcnow(),
            duration_minutes=60,
            address='Test Address'
        )
        self.session.add(service_order)
        self.session.commit()
        
        # 测试反向引用是否存在
        self.assertTrue(hasattr(customer, 'service_orders'))
        self.assertEqual(len(customer.service_orders), 1)
        self.assertEqual(customer.service_orders[0].id, service_order.id)
        
        # 测试关系属性类型
        self.assertEqual(User.service_orders.property.argument, 'ServiceOrder')
        self.assertEqual(User.service_orders.property.direction.name, 'ONETOMANY')

    def test_unique_uuid_constraint(self):
        """测试UUID唯一性约束"""
        # 创建一个用户角色
        role = UserRole(role_name='customer')
        self.session.add(role)
        self.session.commit()
        
        # 创建一个用户
        customer = User(
            user_role_id=role.id,
            phone_number='1234567890',
            password_hash='test_hash',
            full_name='Test Customer'
        )
        self.session.add(customer)
        self.session.commit()
        
        # 创建一个陪伴者
        companion = Companion(
            user_role_id=role.id,
            phone_number='0987654321',
            password_hash='test_hash',
            full_name='Test Companion'
        )
        self.session.add(companion)
        self.session.commit()
        
        # 创建一个服务类型
        service_type = ServiceType(name='Test Service', description='Test service description')
        self.session.add(service_type)
        self.session.commit()
        
        # 创建一个订单状态
        order_status = OrderStatus(status='pending')
        self.session.add(order_status)
        self.session.commit()
        
        # 创建第一个服务订单
        service_order1 = ServiceOrder(
            customer_id=customer.id,
            companion_id=companion.id,
            service_type_id=service_type.id,
            order_status_id=order_status.id,
            scheduled_time=datetime.utcnow(),
            duration_minutes=60,
            address='Test Address 1'
        )
        self.session.add(service_order1)
        self.session.commit()
        
        # 创建第二个服务订单，使用相同的UUID
        service_order2 = ServiceOrder(
            customer_id=customer.id,
            companion_id=companion.id,
            service_type_id=service_type.id,
            order_status_id=order_status.id,
            scheduled_time=datetime.utcnow(),
            duration_minutes=60,
            address='Test Address 2',
            uuid=service_order1.uuid  # 相同UUID
        )
        self.session.add(service_order2)
        with self.assertRaises(Exception):
            self.session.commit()
        self.session.rollback()

    def test_required_fields(self):
        """测试必填字段约束"""
        with self.assertRaises(Exception):
            service_order = ServiceOrder(
                customer_id=None,
                companion_id=None,
                service_type_id=None,
                order_status_id=None,
                scheduled_time=None,
                duration_minutes=None,
                address=None
            )
            self.session.add(service_order)
            self.session.commit()
        self.session.rollback()

    def test_boundary_conditions(self):
        """测试边界条件"""
        # 创建一个用户角色
        role = UserRole(role_name='customer')
        self.session.add(role)
        self.session.commit()
        
        # 创建一个用户
        customer = User(
            user_role_id=role.id,
            phone_number='1234567890',
            password_hash='test_hash',
            full_name='Test Customer'
        )
        self.session.add(customer)
        self.session.commit()
        
        # 创建一个陪伴者
        companion = Companion(
            user_role_id=role.id,
            phone_number='0987654321',
            password_hash='test_hash',
            full_name='Test Companion'
        )
        self.session.add(companion)
        self.session.commit()
        
        # 创建一个服务类型
        service_type = ServiceType(name='Test Service', description='Test service description')
        self.session.add(service_type)
        self.session.commit()
        
        # 创建一个订单状态
        order_status = OrderStatus(status='pending')
        self.session.add(order_status)
        self.session.commit()
        
        # 测试地址最大长度
        max_length_address = 'a' * 255
        service_order = ServiceOrder(
            customer_id=customer.id,
            companion_id=companion.id,
            service_type_id=service_type.id,
            order_status_id=order_status.id,
            scheduled_time=datetime.utcnow(),
            duration_minutes=60,
            address=max_length_address
        )
        self.session.add(service_order)
        self.session.commit()
        
        # 测试超过地址最大长度
        with self.assertRaises(Exception):
            service_order = ServiceOrder(
                customer_id=customer.id,
                companion_id=companion.id,
                service_type_id=service_type.id,
                order_status_id=order_status.id,
                scheduled_time=datetime.utcnow(),
                duration_minutes=60,
                address='a' * 256
            )
            self.session.add(service_order)
            self.session.commit()
        self.session.rollback()

    def test_repr_method(self):
        """测试__repr__方法"""
        # 创建一个用户角色
        role = UserRole(role_name='customer')
        self.session.add(role)
        self.session.commit()
        
        # 创建一个用户
        customer = User(
            user_role_id=role.id,
            phone_number='1234567890',
            password_hash='test_hash',
            full_name='Test Customer'
        )
        self.session.add(customer)
        self.session.commit()
        
        # 创建一个陪伴者
        companion = Companion(
            user_role_id=role.id,
            phone_number='0987654321',
            password_hash='test_hash',
            full_name='Test Companion'
        )
        self.session.add(companion)
        self.session.commit()
        
        # 创建一个服务类型
        service_type = ServiceType(name='Test Service', description='Test service description')
        self.session.add(service_type)
        self.session.commit()
        
        # 创建一个订单状态
        order_status = OrderStatus(status='pending')
        self.session.add(order_status)
        self.session.commit()
        
        # 创建一个服务订单
        service_order = ServiceOrder(
            customer_id=customer.id,
            companion_id=companion.id,
            service_type_id=service_type.id,
            order_status_id=order_status.id,
            scheduled_time=datetime.utcnow(),
            duration_minutes=60,
            address='Test Address'
        )
        self.session.add(service_order)
        self.session.commit()
        expected_repr = (f'<ServiceOrder id={service_order.id} uuid={service_order.uuid_str}'
                        f' customer_id={service_order.customer_id} companion_id={service_order.companion_id}'
                        f' service_type_id={service_order.service_type_id} order_status_id={service_order.order_status_id}'
                        f' scheduled_time={service_order.scheduled_time} duration_minutes={service_order.duration_minutes}'
                        f' address="{service_order.address}" created_at={service_order.created_at}>')
        self.assertEqual(repr(service_order), expected_repr)

if __name__ == '__main__':
    unittest.main()