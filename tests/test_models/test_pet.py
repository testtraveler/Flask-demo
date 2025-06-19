# tests/test_models/test_pet.py
import unittest
from app.model import engine
from app.models import Base
from app.models.pet import Pet
from app.models.user import User
from sqlalchemy.orm import sessionmaker
from sqlalchemy import delete
from sqlalchemy.exc import IntegrityError
import uuid

class TestPet(unittest.TestCase):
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
        """为每个测试创建新会话和前置用户"""
        self.session = self.Session()
        
        # 创建前置用户
        self.test_user = User(
            phone_number="13800138000",
            password_hash="securehash",
            full_name="宠物主人",
            user_role_id=1  # 假设存在角色ID
        )
        self.session.add(self.test_user)
        self.session.commit()

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        # 清理顺序：先Pet后User
        self.session.execute(delete(Pet))
        self.session.execute(delete(User))
        self.session.commit()
        self.session.close()

    def test_model_attributes(self):
        """测试Pet是否具有正确的属性"""
        required_attrs = [
            'id', 'owner_id', 'name', 'pet_type',
            'special_notes', 'owner'
        ]
        for attr in required_attrs:
            self.assertTrue(hasattr(Pet, attr), f"缺少属性 {attr}")

    def test_pet_creation(self):
        """测试宠物创建和持久化"""
        test_pet = Pet(
            owner_id=self.test_user.id,
            name="小白",
            pet_type="狗",
            special_notes="需要定期打针"
        )
        self.session.add(test_pet)
        self.session.commit()
        
        # 验证数据持久化
        retrieved = self.session.get(Pet, test_pet.id)
        self.assertEqual(retrieved.name, "小白")
        self.assertEqual(retrieved.pet_type, "狗")
        self.assertEqual(retrieved.special_notes, "需要定期打针")
        self.assertEqual(retrieved.owner.id, self.test_user.id)

    def test_required_fields(self):
        """测试必填字段约束"""
        required_fields = ['owner_id', 'name', 'pet_type']
        test_base = {
            'owner_id': self.test_user.id,
            'name': "小黑",
            'pet_type': "猫",
            'special_notes': None
        }
        
        for field in required_fields:
            invalid_data = test_base.copy()
            invalid_data[field] = None
            with self.subTest(field=field):
                invalid_pet = Pet(**invalid_data)
                self.session.add(invalid_pet)
                with self.assertRaises(IntegrityError):
                    self.session.commit()
                self.session.rollback()

    def test_relationship_with_owner(self):
        """测试与User模型的关系"""
        test_pet = Pet(
            owner_id=self.test_user.id,
            name="小花",
            pet_type="兔子",
            special_notes="需要定期修剪毛发"
        )
        self.session.add(test_pet)
        self.session.commit()
        
        # 验证关系
        self.assertEqual(test_pet.owner.id, self.test_user.id)
        self.assertIn(test_pet, self.test_user.pets)

if __name__ == '__main__':
    unittest.main()
