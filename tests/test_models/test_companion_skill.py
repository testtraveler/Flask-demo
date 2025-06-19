# tests/test_models/test_companion_skill.py
import unittest
from app.model import engine
from app.models import Base
from app.models.companion_skill import CompanionSkill
from app.models.user import User
from app.models.companion import Companion
from app.models.service_type import ServiceType
from sqlalchemy.orm import sessionmaker
from sqlalchemy import delete
from sqlalchemy.exc import IntegrityError

class TestCompanionSkill(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """设置测试数据库和会话"""
        cls.Session = sessionmaker(bind=engine)
        Base.metadata.create_all(engine)

    @classmethod
    def tearDownClass(cls):
        """清理测试数据库"""
        Base.metadata.drop_all(engine)

    def setUp(self):
        """为每个测试创建新会话和前置数据"""
        self.session = self.Session()
        
        # 创建前置用户
        self.test_user = User(
            phone_number="13800138000",
            password_hash="securehash",
            full_name="测试用户",
            user_role_id=1
        )
        
        # 创建陪伴者
        self.test_companion = Companion(
            user_id=self.test_user.id,
            certification_id="CERT123456"
        )
        
        # 创建服务类型
        self.test_service_type = ServiceType(
            name="心理咨询",
            description="心理健康咨询服务"
        )
        
        self.session.add_all([self.test_user, self.test_companion, self.test_service_type])
        self.session.commit()

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        # 清理顺序：CompanionSkill -> Companion/ServiceType -> User
        self.session.execute(delete(CompanionSkill))
        self.session.execute(delete(Companion))
        self.session.execute(delete(ServiceType))
        self.session.execute(delete(User))
        self.session.commit()
        self.session.close()

    def test_model_attributes(self):
        """测试CompanionSkill是否具有正确的属性"""
        required_attrs = [
            'companion_id', 'service_type_id', 'proficiency_level',
            'companion', 'service_type'
        ]
        for attr in required_attrs:
            self.assertTrue(hasattr(CompanionSkill, attr), f"缺少属性 {attr}")

    def test_skill_creation(self):
        """测试技能创建和持久化"""
        test_skill = CompanionSkill(
            companion_id=self.test_companion.id,
            service_type_id=self.test_service_type.id,
            proficiency_level=3
        )
        self.session.add(test_skill)
        self.session.commit()
        
        # 验证数据持久化
        retrieved = self.session.get(CompanionSkill, 
                                   (test_skill.companion_id, test_skill.service_type_id))
        self.assertEqual(retrieved.proficiency_level, 3)
        self.assertEqual(retrieved.companion_id, self.test_companion.id)
        self.assertEqual(retrieved.service_type_id, self.test_service_type.id)

    def test_composite_primary_key(self):
        """测试复合主键约束"""
        # 创建第一个技能
        skill1 = CompanionSkill(
            companion_id=self.test_companion.id,
            service_type_id=self.test_service_type.id,
            proficiency_level=2
        )
        self.session.add(skill1)
        self.session.commit()
        
        # 尝试创建相同主键的技能
        skill2 = CompanionSkill(
            companion_id=self.test_companion.id,
            service_type_id=self.test_service_type.id,
            proficiency_level=4
        )
        self.session.add(skill2)
        with self.assertRaises(IntegrityError):
            self.session.commit()

    def test_default_values(self):
        """测试默认值设置"""
        test_skill = CompanionSkill(
            companion_id=self.test_companion.id,
            service_type_id=self.test_service_type.id
            # 不设置proficiency_level
        )
        self.session.add(test_skill)
        self.session.commit()
        
        # 验证默认值
        self.assertEqual(test_skill.proficiency_level, 1)

    def test_relationships(self):
        """测试模型关系"""
        test_skill = CompanionSkill(
            companion_id=self.test_companion.id,
            service_type_id=self.test_service_type.id,
            proficiency_level=3
        )
        self.session.add(test_skill)
        self.session.commit()
        
        # 验证关系
        self.assertEqual(test_skill.companion.id, self.test_companion.id)
        self.assertEqual(test_skill.service_type.id, self.test_service_type.id)
        self.assertIn(test_skill, self.test_companion.skills)
        self.assertIn(test_skill, self.test_service_type.companion_skills)

if __name__ == '__main__':
    unittest.main()
