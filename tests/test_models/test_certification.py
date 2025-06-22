import unittest
from app import create_app
from app.db import init_db, drop_db, get_db_session
from app.models.certification import Certification
from sqlalchemy import delete, inspect

class TestCertification(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """设置测试应用和数据库"""
        cls.app = create_app('testing')
        cls.app_context = cls.app.app_context()
        cls.app_context.push()
        init_db(cls.app)
        cls.session = get_db_session()

    @classmethod
    def tearDownClass(cls):
        """清理测试数据库"""
        cls.session.close()
        drop_db(cls.app)
        cls.app_context.pop()

    def setUp(self):
        """为每个测试创建新会话并清理数据"""
        self.session = get_db_session()
        self.session.execute(delete(Certification))
        self.session.commit()

    def tearDown(self):
        """回滚并关闭会话"""
        self.session.rollback()
        self.session.close()

    def test_model_attributes(self):
        """测试Certification是否具有正确的属性"""
        self.assertTrue(hasattr(Certification, 'id'))
        self.assertTrue(hasattr(Certification, 'uuid'))
        self.assertTrue(hasattr(Certification, 'name'))
        self.assertTrue(hasattr(Certification, 'description'))
        self.assertTrue(hasattr(Certification, 'companions'))

    def test_field_types_and_constraints(self):
        """测试字段类型和约束"""
        columns = inspect(Certification).columns
        
        # 验证id字段
        self.assertEqual(str(columns.id.type), 'BIGINT')
        self.assertTrue(columns.id.primary_key)
        self.assertTrue(columns.id.autoincrement)
        
        # 验证uuid字段
        self.assertEqual(str(columns.uuid.type), 'BINARY(16)')
        self.assertTrue(columns.uuid.unique)
        
        # 验证name字段
        self.assertEqual(str(columns.name.type), 'VARCHAR(100)')
        self.assertFalse(columns.name.nullable)
        
        # 验证description字段
        self.assertEqual(str(columns.description.type), 'VARCHAR(255)')
        self.assertTrue(columns.description.nullable)

    def test_create_certification(self):
        """测试创建新的Certification"""
        certification = Certification(
            name='测试证书', 
            description='这是一个测试证书'
        )
        self.session.add(certification)
        self.session.commit()
        
        retrieved = self.session.get(Certification, certification.id)
        self.assertEqual(retrieved.name, '测试证书')
        self.assertEqual(retrieved.description, '这是一个测试证书')
        self.assertIsNotNone(retrieved.uuid)
        self.assertEqual(len(retrieved.uuid), 16)

    def test_unique_uuid_constraint(self):
        """测试UUID的唯一性约束"""
        # 创建第一个证书
        certification1 = Certification(name='证书1', description='证书1描述')
        self.session.add(certification1)
        self.session.commit()
        
        # 获取第一个证书的UUID
        uuid = certification1.uuid
        
        # 创建第二个证书，通过直接赋值uuid字段
        certification2 = Certification(name='证书2', description='证书2描述')
        certification2.uuid = uuid  # 直接赋值而不是通过构造函数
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
        certification = Certification(
            name='测试证书', 
            description='这是一个测试证书'
        )
        self.session.add(certification)
        self.session.commit()
        
        # 使用uuid_str属性而不是直接使用uuid.hex
        expected_repr = (
            f'<Certification id={certification.id} '
            f'uuid={certification.uuid_str} '
            f'name=测试证书 description=这是一个测试证书>'
        )
        self.assertEqual(repr(certification), expected_repr)

if __name__ == '__main__':
    unittest.main()