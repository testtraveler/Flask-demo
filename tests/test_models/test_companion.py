import unittest
from app.model import engine
from app.models import Base
from app.models.companion import Companion
from app.models.user import User
from app.models.user_role import UserRole
from app.models.certification import Certification
from sqlalchemy.orm import sessionmaker
from sqlalchemy import delete, inspect

class TestCompanion(unittest.TestCase):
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
        # 额外清理：删除所有Companion记录（确保测试间数据隔离）
        self.session.execute(delete(Companion))
        self.session.commit()
        self.session.close()

    def test_model_attributes(self):
        """测试Companion是否具有正确的属性"""
        self.assertTrue(hasattr(Companion, 'id'))
        self.assertTrue(hasattr(Companion, 'uuid'))
        self.assertTrue(hasattr(Companion, 'certification_id'))
        self.assertTrue(hasattr(Companion, 'service_count'))
        self.assertTrue(hasattr(Companion, 'avg_rating'))

    def test_field_types_and_constraints(self):
        """测试字段类型和约束"""
        columns = inspect(Companion).columns
        
        # 验证id字段
        self.assertEqual(columns.id.type.__class__.__name__, 'BIGINT')
        self.assertTrue(columns.id.primary_key)
        self.assertTrue(columns.id.autoincrement)
        
        # 验证uuid字段
        self.assertEqual(columns.uuid.type.__class__.__name__, 'BINARY')
        self.assertEqual(columns.uuid.type.length, 16)
        self.assertTrue(columns.uuid.unique)
        
        # 验证certification_id字段
        self.assertEqual(columns.certification_id.type.__class__.__name__, 'BIGINT')
        self.assertFalse(columns.certification_id.nullable)
        
        # 验证service_count字段
        self.assertEqual(columns.service_count.type.__class__.__name__, 'INTEGER')
        self.assertFalse(columns.service_count.nullable)
        
        # 验证avg_rating字段
        self.assertEqual(columns.avg_rating.type.__class__.__name__, 'DECIMAL')
        self.assertFalse(columns.avg_rating.nullable)

    def test_create_companion(self):
        """测试创建新的Companion"""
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
        
        # 创建一个认证
        certification = Certification(
            name='Test Certification',
            description='Test certification description'
        )
        self.session.add(certification)
        self.session.commit()
        
        # 创建一个陪伴者
        companion = Companion(
            user_id=user.id,
            certification_id=certification.id
        )
        self.session.add(companion)
        self.session.commit()
        
        retrieved = self.session.get(Companion, companion.id)
        self.assertEqual(retrieved.certification_id, certification.id)
        self.assertEqual(retrieved.service_count, 0)
        self.assertEqual(retrieved.avg_rating, 0.00)
        self.assertIsNotNone(retrieved.uuid)  # 验证UUID自动生成

    def test_unique_certification_id_constraint(self):
        """测试认证ID唯一性约束"""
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
        
        # 创建一个认证
        certification = Certification(
            name='Test Certification',
            description='Test certification description'
        )
        self.session.add(certification)
        self.session.commit()
        
        # 创建第一个陪伴者
        companion1 = Companion(
            user_id=user.id,
            certification_id=certification.id
        )
        self.session.add(companion1)
        self.session.commit()
        
        # 创建第二个陪伴者，使用相同的certification_id
        companion2 = Companion(
            user_id=user.id,
            certification_id=certification.id
        )
        self.session.add(companion2)
        with self.assertRaises(Exception):
            self.session.commit()
        self.session.rollback()

    def test_required_fields(self):
        """测试必填字段约束"""
        with self.assertRaises(Exception):
            companion = Companion(
                user_id=None,
                certification_id=None
            )
            self.session.add(companion)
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
        
        # 创建一个认证
        certification = Certification(
            name='Test Certification',
            description='Test certification description'
        )
        self.session.add(certification)
        self.session.commit()
        
        # 创建一个陪伴者
        companion = Companion(
            user_id=user.id,
            certification_id=certification.id
        )
        self.session.add(companion)
        self.session.commit()
        expected_repr = (f'<Companion id={companion.id} uuid={companion.uuid_str}'
                        f'certification_id={companion.certification_id} service_count={companion.service_count}'
                        f'avg_rating={companion.avg_rating}>')
        self.assertEqual(repr(companion), expected_repr)

if __name__ == '__main__':
    unittest.main()