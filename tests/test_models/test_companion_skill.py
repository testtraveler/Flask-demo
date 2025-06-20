import unittest
from app.model import engine
from app.models import Base
from app.models.companion_skill import CompanionSkill
from app.models.companion import Companion
from app.models.service_type import ServiceType
from app.models.user import User
from app.models.user_role import UserRole
from app.models.certification import Certification
from sqlalchemy.orm import sessionmaker
from sqlalchemy import delete, inspect

class TestCompanionSkill(unittest.TestCase):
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
        # 额外清理：删除所有CompanionSkill记录（确保测试间数据隔离）
        self.session.execute(delete(CompanionSkill))
        self.session.commit()
        self.session.close()

    def test_model_attributes(self):
        """测试CompanionSkill是否具有正确的属性"""
        self.assertTrue(hasattr(CompanionSkill, 'uuid'))
        self.assertTrue(hasattr(CompanionSkill, 'companion_id'))
        self.assertTrue(hasattr(CompanionSkill, 'service_type_id'))
        self.assertTrue(hasattr(CompanionSkill, 'proficiency_level'))

    def test_field_types_and_constraints(self):
        """测试字段类型和约束"""
        columns = inspect(CompanionSkill).columns
        
        # 验证uuid字段
        self.assertEqual(columns.uuid.type.__class__.__name__, 'BINARY')
        self.assertEqual(columns.uuid.type.length, 16)
        self.assertTrue(columns.uuid.unique)
        
        # 验证companion_id字段
        self.assertEqual(columns.companion_id.type.__class__.__name__, 'BIGINT')
        self.assertTrue(columns.companion_id.primary_key)
        
        # 验证service_type_id字段
        self.assertEqual(columns.service_type_id.type.__class__.__name__, 'BIGINT')
        self.assertTrue(columns.service_type_id.primary_key)
        
        # 验证proficiency_level字段
        self.assertEqual(columns.proficiency_level.type.__class__.__name__, 'ENUM')
        self.assertFalse(columns.proficiency_level.nullable)

    def test_create_companion_skill(self):
        """测试创建新的CompanionSkill"""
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
        
        # 创建一个服务类型
        service_type = ServiceType(
            name='Test Service Type',
            description='Test service type description'
        )
        self.session.add(service_type)
        self.session.commit()
        
        # 创建一个陪伴者技能
        companion_skill = CompanionSkill(
            companion_id=companion.id,
            service_type_id=service_type.id,
            proficiency_level='Skilled'
        )
        self.session.add(companion_skill)
        self.session.commit()
        
        retrieved = self.session.get(CompanionSkill, (companion_skill.companion_id, companion_skill.service_type_id))
        self.assertEqual(retrieved.proficiency_level, 'Skilled')
        self.assertIsNotNone(retrieved.uuid)  # 验证UUID自动生成

    def test_unique_companion_service_type_constraint(self):
        """测试陪伴者和服务类型组合的唯一性约束"""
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
        
        # 创建一个服务类型
        service_type = ServiceType(
            name='Test Service Type',
            description='Test service type description'
        )
        self.session.add(service_type)
        self.session.commit()
        
        # 创建第一个陪伴者技能
        companion_skill1 = CompanionSkill(
            companion_id=companion.id,
            service_type_id=service_type.id,
            proficiency_level='Skilled'
        )
        self.session.add(companion_skill1)
        self.session.commit()
        
        # 创建第二个陪伴者技能，使用相同的companion_id和服务类型
        companion_skill2 = CompanionSkill(
            companion_id=companion.id,
            service_type_id=service_type.id,
            proficiency_level='Expert'
        )
        self.session.add(companion_skill2)
        with self.assertRaises(Exception):
            self.session.commit()
        self.session.rollback()

    def test_required_fields(self):
        """测试必填字段约束"""
        with self.assertRaises(Exception):
            companion_skill = CompanionSkill(
                companion_id=None,
                service_type_id=None,
                proficiency_level=None
            )
            self.session.add(companion_skill)
            self.session.commit()
        self.session.rollback()

    def test_valid_proficiency_level(self):
        """测试有效的熟练度级别"""
        valid_levels = ['Inexperienced', 'Competent', 'Skilled', 'Advanced', 'Expert']
        for level in valid_levels:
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
            
            # 创建一个服务类型
            service_type = ServiceType(
                name='Test Service Type',
                description='Test service type description'
            )
            self.session.add(service_type)
            self.session.commit()
            
            # 创建一个陪伴者技能
            companion_skill = CompanionSkill(
                companion_id=companion.id,
                service_type_id=service_type.id,
                proficiency_level=level
            )
            self.session.add(companion_skill)
            self.session.commit()
            self.session.delete(companion_skill)
            self.session.commit()

    def test_invalid_proficiency_level(self):
        """测试无效的熟练度级别"""
        invalid_level = 'InvalidLevel'
        with self.assertRaises(Exception):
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
            
            # 创建一个服务类型
            service_type = ServiceType(
                name='Test Service Type',
                description='Test service type description'
            )
            self.session.add(service_type)
            self.session.commit()
            
            # 创建一个陪伴者技能，使用无效的熟练度级别
            companion_skill = CompanionSkill(
                companion_id=companion.id,
                service_type_id=service_type.id,
                proficiency_level=invalid_level
            )
            self.session.add(companion_skill)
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
        
        # 创建一个服务类型
        service_type = ServiceType(
            name='Test Service Type',
            description='Test service type description'
        )
        self.session.add(service_type)
        self.session.commit()
        
        # 创建一个陪伴者技能
        companion_skill = CompanionSkill(
            companion_id=companion.id,
            service_type_id=service_type.id,
            proficiency_level='Skilled'
        )
        self.session.add(companion_skill)
        self.session.commit()
        expected_repr = (f'<CompanionSkill uuid={companion_skill.uuid_str}'
                        f' companion_id={companion_skill.companion_id} service_type_id={companion_skill.service_type_id}'
                        f' proficiency_level=Skilled>')
        self.assertEqual(repr(companion_skill), expected_repr)

if __name__ == '__main__':
    unittest.main()