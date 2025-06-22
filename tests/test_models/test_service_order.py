import unittest
from app import create_app
from app.db import init_db, drop_db, get_db_session
from app.models.service_type import ServiceType
from sqlalchemy import delete, inspect

class TestServiceType(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """设置测试应用和数据库"""
        cls.app = create_app('development')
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
        """为每个测试创建新会话并清理数据"""
        self.session = get_db_session()
        self.session.execute(delete(ServiceType))
        self.session.commit()

    def tearDown(self):
        """回滚会话"""
        self.session.rollback()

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
        
        actual_repr = repr(service_type)
        
        # 检查基本结构
        self.assertTrue(actual_repr.startswith('<ServiceType '))
        self.assertTrue(actual_repr.endswith('description=Test service description>'))
        
        # 检查name部分
        self.assertIn('Test Service', actual_repr)
        
        # 检查uuid部分是否存在
        self.assertIn('uuid=', actual_repr)
        
        # 检查description部分
        self.assertIn('description=Test service description', actual_repr)

if __name__ == '__main__':
    unittest.main()