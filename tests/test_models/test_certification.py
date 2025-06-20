import unittest
from app.models import Base, engine
from app.models.certification import Certification
from sqlalchemy.orm import sessionmaker
from sqlalchemy import inspect, delete
from uuid_extensions import uuid7

class TestCertification(unittest.TestCase):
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
        # 额外清理：删除所有Certification记录（确保测试间数据隔离）
        self.session.execute(delete(Certification))
        self.session.commit()
        self.session.close()

    def test_model_attributes(self):
        """测试Certification是否具有正确的属性"""
        self.assertTrue(hasattr(Certification, 'id'))
        self.assertTrue(hasattr(Certification, 'uuid'))
        self.assertTrue(hasattr(Certification, 'name'))
        self.assertTrue(hasattr(Certification, 'description'))

    def test_field_types_and_constraints(self):
        """测试字段类型和约束"""
        columns = inspect(Certification).columns
        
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
        self.assertEqual(columns.name.type.length, 100)
        self.assertFalse(columns.name.nullable)
        
        # 验证description字段
        self.assertEqual(columns.description.type.__class__.__name__, 'VARCHAR')
        self.assertEqual(columns.description.type.length, 255)
        self.assertTrue(columns.description.nullable)

    def test_create_certification(self):
        """测试创建新的Certification"""
        certification = Certification(name='测试证书', description='这是一个测试证书')
        self.session.add(certification)
        self.session.commit()
        
        retrieved = self.session.get(Certification, certification.id)
        self.assertEqual(retrieved.name, '测试证书')
        self.assertEqual(retrieved.description, '这是一个测试证书')
        self.assertIsNotNone(retrieved.uuid)  # 验证UUID自动生成

    def test_unique_uuid_constraint(self):
        """测试UUID的唯一性约束"""
        certification1 = Certification(name='证书1', description='证书1描述')
        self.session.add(certification1)
        self.session.commit()
        
        certification2 = Certification(name='证书2', description='证书2描述', uuid=certification1.uuid)
        self.session.add(certification2)
        with self.assertRaises(Exception):
            self.session.commit()
        self.session.rollback()

    def test_required_fields(self):
        """测试必填字段约束"""
        with self.assertRaises(Exception):
            certification = Certification(description='这是一个测试证书')
            self.session.add(certification)
            self.session.commit()
        self.session.rollback()

    def test_repr_method(self):
        """测试__repr__方法"""
        certification = Certification(name='测试证书', description='这是一个测试证书')
        self.session.add(certification)
        self.session.commit()
        
        expected_repr = (f'<Certification id={certification.id} uuid={certification.uuid.hex}'
                        f' name=测试证书 description=这是一个测试证书>')
        self.assertEqual(repr(certification), expected_repr)

    def test_default_uuid_generation(self):
        """测试默认UUID的生成"""
        certification = Certification(name='测试证书')
        self.session.add(certification)
        self.session.commit()
        
        retrieved = self.session.get(Certification, certification.id)
        self.assertIsNotNone(retrieved.uuid)
        self.assertEqual(len(retrieved.uuid), 16)

if __name__ == '__main__':
    unittest.main()