# tests/test_models/test_location.py
import unittest
from app import create_app
from app.db import engine, Base
from app.models.location import Location
from app.models.user import User
from app.models.user_role import UserRole
from app.models.service_order import ServiceOrder
from sqlalchemy.orm import sessionmaker
from sqlalchemy import delete
from datetime import datetime

class TestLocation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """设置测试应用和数据库"""
        # 1. 创建测试应用实例并保存为类变量
        cls.app = create_app('testing')
        cls.app_context = cls.app.app_context()
        cls.app_context.push()
        
        # 2. 确保engine已初始化
        from app.db import engine as db_engine  # 显式导入engine
        if db_engine is None:
            raise ValueError("Engine is None. Check app.db module initialization.")
        
        print(f"Database engine: {db_engine}")  # 调试输出
        
        # 3. 清理并重建表结构
        Base.metadata.drop_all(bind=db_engine)
        Base.metadata.create_all(bind=db_engine)
        
        # 4. 将engine保存为类变量供其他方法使用
        cls.engine = db_engine

    @classmethod
    def tearDownClass(cls):
        """清理测试数据库"""
        Base.metadata.drop_all(bind=cls.engine)
        cls.app_context.pop()

    def setUp(self):
        """为每个测试创建新会话"""
        # 使用类变量中的engine创建会话
        Session = sessionmaker(bind=self.engine)
        self.session = Session()
        # 清理测试数据
        self.session.execute(delete(Location))
        self.session.execute(delete(UserRole))
        self.session.execute(delete(User))
        self.session.execute(delete(ServiceOrder))
        self.session.commit()

    def tearDown(self):
        """回滚并关闭会话"""
        self.session.rollback()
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

    def test_create_location(self):
        """测试创建新的Location"""
        # 创建测试数据
        role = UserRole(role_name='customer')
        self.session.add(role)
        self.session.commit()
        
        user = User(
            user_role_id=role.id,
            phone_number="1234567890",  # 确保电话号码格式正确
            password_hash='test_hash',
            full_name='Test User',
            email='test@example.com',
            password_salt='some_salt'
        )
        self.session.add(user)
        self.session.commit()
        
        service_order = ServiceOrder(
            customer_id=user.id,
            service_type_id=1,
            order_status_id=1,
            scheduled_time=datetime.utcnow(),
            duration_minutes=60,
            address='Test Address'
        )
        self.session.add(service_order)
        self.session.commit()
        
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

    def test_repr_method(self):
        """测试__repr__方法"""
        # 创建测试数据
        role = UserRole(role_name='customer')
        self.session.add(role)
        self.session.commit()
        
        user = User(
            user_role_id=role.id,
            phone_number="1234567890",  # 确保电话号码格式正确
            password_hash='test_hash',
            full_name='Test User',
            email='test@example.com',
            password_salt='some_salt'
        )
        self.session.add(user)
        self.session.commit()
        
        service_order = ServiceOrder(
            customer_id=user.id,
            service_type_id=1,
            order_status_id=1,
            scheduled_time=datetime.utcnow(),
            duration_minutes=60,
            address='Test Address'
        )
        self.session.add(service_order)
        self.session.commit()
        
        location = Location(
            user_id=user.id,
            order_id=service_order.id,
            latitude=34.0522,
            longitude=-118.2437
        )
        self.session.add(location)
        self.session.commit()
        
        actual_repr = repr(location)
        self.assertTrue(actual_repr.startswith('<Location '))
        self.assertTrue(actual_repr.endswith('recorded_at=' + str(location.recorded_at) + '>'))
        self.assertIn(f'id={location.id}', actual_repr)
        self.assertIn(f'user_id={user.id}', actual_repr)
        self.assertIn(f'order_id={service_order.id}', actual_repr)
        self.assertIn(f'latitude={location.latitude}', actual_repr)
        self.assertIn(f'longitude={location.longitude}', actual_repr)

    def test_invalid_phone_number(self):
        """测试无效的电话号码格式"""
        role = UserRole(role_name='customer')
        self.session.add(role)
        self.session.commit()
        
        with self.assertRaises(ValueError):
            user = User(
                user_role_id=role.id,
                phone_number="invalid_phone_number",  # 无效的电话号码
                password_hash='test_hash',
                full_name='Test User',
                email='test@example.com',
                password_salt='some_salt'
            )
            self.session.add(user)
            self.session.commit()

if __name__ == '__main__':
    unittest.main()