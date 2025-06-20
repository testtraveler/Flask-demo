import unittest
from app.model import engine
from app.models import Base
from app.models.service_type import ServiceType
from sqlalchemy.orm import sessionmaker
from sqlalchemy import delete, inspect

class TestServiceType(unittest.TestCase):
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
        # 额外清理：删除所有ServiceType记录（确保测试间数据隔离）
        self.session.execute(delete(ServiceType))
        self.session.commit()
        self.session.close()

    def test_model_attributes(self):
        """测试ServiceType是否具有正确的属性"""
        self.assertTrue(hasattr(ServiceType, 'id'))
        self.assertTrue(hasattr(ServiceType, 'uuid'))
        self.assertTrue(hasattr(ServiceType, 'name'))
        self.assertTrue(hasattr(ServiceType, 'description'))

    def test_field_types_and_constraints(self):
        """测试字段类型和约束"""
        columns = inspect(ServiceType).columns
        
        # 验证id字段
        self.assertEqual(columns.id.type.__class__.__name__, 'BIGINT')
        self.assertTrue(columns.id.primary_key)
        self.assertTrue(columns.id.autoincrement)
        
        # 验证uuid字段
        self.assertEqual(columns.uuid.type.__class__.__name__, 'BINARY')
        self.assertEqual(columns.uuid.type.length, 16)
        self.assertTrue(columns.uuid.unique)
        
        # 验证name字段
        self.assertEqual(columns.name.type.__class__.__name__, 'VARCHAR')
        self.assertEqual(columns.name.type.length, 255)
        self.assertFalse(columns.name.nullable)
        
        # 验证description字段
        self.assertEqual(columns.description.type.__class__.__name__, 'TEXT')
        self.assertTrue(columns.description.nullable)

    def test_create_service_type(self):
        """测试创建新的ServiceType"""
        service_type = ServiceType(name='Test Service', description='Test service description')
        self.session.add(service_type)
        self.session.commit()
        
        retrieved = self.session.get(ServiceType, service_type.id)
        self.assertEqual(retrieved.name, 'Test Service')
        self.assertEqual(retrieved.description, 'Test service description')
        self.assertIsNotNone(retrieved.uuid)  # 验证UUID自动生成

    def test_unique_name_constraint(self):
        """测试服务类型名称唯一性约束"""
        service_type1 = ServiceType(name='Test Service', description='Test service description')
        self.session.add(service_type1)
        self.session.commit()
        
        service_type2 = ServiceType(name='Test Service', description='Another test service description')
        self.session.add(service_type2)
        with self.assertRaises(Exception):
            self.session.commit()
        self.session.rollback()

    def test_required_fields(self):
        """测试必填字段约束"""
        with self.assertRaises(Exception):
            service_type = ServiceType(name=None, description=None)
            self.session.add(service_type)
            self.session.commit()
        self.session.rollback()

    def test_boundary_conditions(self):
        """测试边界条件"""
        # 测试名称最大长度
        max_length_name = 'a' * 255
        service_type = ServiceType(name=max_length_name, description='Test service description')
        self.session.add(service_type)
        self.session.commit()
        
        # 测试超过名称最大长度
        with self.assertRaises(Exception):
            service_type = ServiceType(name='a' * 256, description='Test service description')
            self.session.add(service_type)
            self.session.commit()
        self.session.rollback()

    def test_repr_method(self):
        """测试__repr__方法"""
        service_type = ServiceType(name='Test Service', description='Test service description')
        self.session.add(service_type)
        self.session.commit()
        expected_repr = (f'<ServiceType Test Service uuid={service_type.uuid_str}'
                        f' description=Test service description>')
        self.assertEqual(repr(service_type), expected_repr)

if __name__ == '__main__':
    unittest.main()