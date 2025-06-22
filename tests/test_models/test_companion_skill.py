import unittest
from app import create_app
from app.db import engine, init_db, drop_db, get_db_session
from app.models import Base
from app.models.companion_skill import CompanionSkill
from app.models.companion import Companion
from app.models.service_type import ServiceType
from app.models.user import User
from app.models.user_role import UserRole
from app.models.certification import Certification
from sqlalchemy import delete, inspect, select

class TestCompanionSkill(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """设置测试应用和数据库"""
        cls.app = create_app('development')
        cls.app_context = cls.app.app_context()
        cls.app_context.push()
        cls.db_session = get_db_session()
        init_db(cls.app)

        # 预先创建必要的角色，避免重复插入
        cls.session = get_db_session()
        if not cls.session.scalar(select(UserRole).where(UserRole.role_name == 'customer')):
            role = UserRole(role_name='customer')
            cls.session.add(role)
            cls.session.commit()

    @classmethod
    def tearDownClass(cls):
        """清理测试数据库"""
        cls.session.close()
        drop_db(cls.app)
        cls.app_context.pop()

    def setUp(self):
        """为每个测试创建新会话并清理数据"""
        self.session = get_db_session()
        self.session.execute(delete(CompanionSkill))
        self.session.execute(delete(ServiceType))
        self.session.execute(delete(Companion))
        self.session.execute(delete(Certification))
        self.session.execute(delete(User))
        self.session.commit()

    def tearDown(self):
        """回滚并关闭会话"""
        self.session.rollback()
        self.session.close()

    def _create_test_user(self, index=0):
        """创建测试用户，使用唯一索引确保手机号不重复"""
        # 获取预先创建的角色
        role = self.session.scalar(select(UserRole).where(UserRole.role_name == 'customer'))
        
        # 创建唯一手机号
        phone_number = f'138001380{index:02d}'
        
        # 创建用户
        user = User(
            user_role_id=role.id,
            phone_number=phone_number,
            password_hash='test_hash',
            password_salt='test_salt',
            email=f'test{index}@example.com',
            full_name=f'Test User {index}'
        )
        self.session.add(user)
        self.session.commit()
        return user

    def _create_test_certification(self, index=0):
        """创建测试认证"""
        certification = Certification(
            name=f'Test Certification {index}',
            description=f'Test certification description {index}'
        )
        self.session.add(certification)
        self.session.commit()
        return certification

    def _create_test_service_type(self, index=0):
        """创建测试服务类型"""
        service_type = ServiceType(
            name=f'Test Service Type {index}',
            description=f'Test service type description {index}'
        )
        self.session.add(service_type)
        self.session.commit()
        return service_type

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
        self.assertEqual(str(columns.uuid.type), 'BINARY(16)')
        self.assertTrue(columns.uuid.unique)
        
        # 验证companion_id字段
        self.assertEqual(str(columns.companion_id.type), 'BIGINT')
        self.assertTrue(columns.companion_id.primary_key)
        
        # 验证service_type_id字段
        self.assertEqual(str(columns.service_type_id.type), 'BIGINT')
        self.assertTrue(columns.service_type_id.primary_key)
        
        # 验证proficiency_level字段
        self.assertEqual(str(columns.proficiency_level.type), 'ENUM')
        self.assertFalse(columns.proficiency_level.nullable)

    def test_create_companion_skill(self):
        """测试创建新的CompanionSkill"""
        user = self._create_test_user(1)
        certification = self._create_test_certification(1)
        service_type = self._create_test_service_type(1)
        
        # 创建一个陪伴者
        companion = Companion(
            user_id=user.id,
            certification_id=certification.id
        )
        self.session.add(companion)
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
        self.assertIsNotNone(retrieved.uuid)

    def test_unique_companion_service_type_constraint(self):
        """测试陪伴者和服务类型组合的唯一性约束"""
        user = self._create_test_user(2)
        certification = self._create_test_certification(2)
        service_type = self._create_test_service_type(2)
        
        # 创建一个陪伴者
        companion = Companion(
            user_id=user.id,
            certification_id=certification.id
        )
        self.session.add(companion)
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
        
        for index, level in enumerate(valid_levels, start=3):
            # 创建唯一测试数据
            user = self._create_test_user(index)
            certification = self._create_test_certification(index)
            service_type = self._create_test_service_type(index)
            
            # 创建一个陪伴者
            companion = Companion(
                user_id=user.id,
                certification_id=certification.id
            )
            self.session.add(companion)
            self.session.commit()
            
            # 创建一个陪伴者技能
            companion_skill = CompanionSkill(
                companion_id=companion.id,
                service_type_id=service_type.id,
                proficiency_level=level
            )
            self.session.add(companion_skill)
            self.session.commit()
            
            # 清理当前循环创建的数据
            self.session.delete(companion_skill)
            self.session.delete(companion)
            self.session.delete(service_type)
            self.session.delete(certification)
            self.session.delete(user)
            self.session.commit()

    def test_invalid_proficiency_level(self):
        """测试无效的熟练度级别"""
        invalid_level = 'InvalidLevel'
        with self.assertRaises(Exception):
            user = self._create_test_user(10)
            certification = self._create_test_certification(10)
            service_type = self._create_test_service_type(10)
            
            # 创建一个陪伴者
            companion = Companion(
                user_id=user.id,
                certification_id=certification.id
            )
            self.session.add(companion)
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
        user = self._create_test_user(11)
        certification = self._create_test_certification(11)
        service_type = self._create_test_service_type(11)
        
        # 创建一个陪伴者
        companion = Companion(
            user_id=user.id,
            certification_id=certification.id
        )
        self.session.add(companion)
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