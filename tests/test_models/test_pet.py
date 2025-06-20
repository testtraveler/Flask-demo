import unittest
from app.model import engine
from app.models import Base
from app.models.pet import Pet
from app.models.user import User
from app.models.user_role import UserRole
from sqlalchemy.orm import sessionmaker
from sqlalchemy import delete, inspect

class TestPet(unittest.TestCase):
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
        # 额外清理：删除所有Pet记录（确保测试间数据隔离）
        self.session.execute(delete(Pet))
        self.session.commit()
        self.session.close()

    def test_model_attributes(self):
        """测试Pet是否具有正确的属性"""
        self.assertTrue(hasattr(Pet, 'id'))
        self.assertTrue(hasattr(Pet, 'uuid'))
        self.assertTrue(hasattr(Pet, 'owner_id'))
        self.assertTrue(hasattr(Pet, 'name'))
        self.assertTrue(hasattr(Pet, 'pet_type'))
        self.assertTrue(hasattr(Pet, 'special_notes'))

    def test_field_types_and_constraints(self):
        """测试字段类型和约束"""
        columns = inspect(Pet).columns
        
        # 验证id字段
        self.assertEqual(columns.id.type.__class__.__name__, 'BIGINT')
        self.assertTrue(columns.id.primary_key)
        self.assertTrue(columns.id.autoincrement)
        
        # 验证uuid字段
        self.assertEqual(columns.uuid.type.__class__.__name__, 'BINARY')
        self.assertEqual(columns.uuid.type.length, 16)
        self.assertTrue(columns.uuid.unique)
        
        # 验证owner_id字段
        self.assertEqual(columns.owner_id.type.__class__.__name__, 'BIGINT')
        self.assertFalse(columns.owner_id.nullable)
        
        # 验证name字段
        self.assertEqual(columns.name.type.__class__.__name__, 'VARCHAR')
        self.assertEqual(columns.name.type.length, 50)
        self.assertFalse(columns.name.nullable)
        
        # 验证pet_type字段
        self.assertEqual(columns.pet_type.type.__class__.__name__, 'VARCHAR')
        self.assertEqual(columns.pet_type.type.length, 20)
        self.assertFalse(columns.pet_type.nullable)
        
        # 验证special_notes字段
        self.assertEqual(columns.special_notes.type.__class__.__name__, 'TEXT')
        self.assertTrue(columns.special_notes.nullable)

    def test_create_pet(self):
        """测试创建新的Pet"""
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
        
        # 创建一个宠物
        pet = Pet(
            owner_id=user.id,
            name='Test Pet',
            pet_type='Dog',
            special_notes='Test special notes'
        )
        self.session.add(pet)
        self.session.commit()
        
        retrieved = self.session.get(Pet, pet.id)
        self.assertEqual(retrieved.name, 'Test Pet')
        self.assertEqual(retrieved.pet_type, 'Dog')
        self.assertEqual(retrieved.special_notes, 'Test special notes')
        self.assertIsNotNone(retrieved.uuid)  # 验证UUID自动生成

    def test_unique_owner_id_constraint(self):
        """测试宠物所有者ID唯一性约束"""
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
        
        # 创建第一个宠物
        pet1 = Pet(
            owner_id=user.id,
            name='Test Pet 1',
            pet_type='Dog',
            special_notes='Test special notes 1'
        )
        self.session.add(pet1)
        self.session.commit()
        
        # 创建第二个宠物，使用相同的owner_id
        pet2 = Pet(
            owner_id=user.id,
            name='Test Pet 2',
            pet_type='Cat',
            special_notes='Test special notes 2'
        )
        self.session.add(pet2)
        with self.assertRaises(Exception):
            self.session.commit()
        self.session.rollback()

    def test_required_fields(self):
        """测试必填字段约束"""
        with self.assertRaises(Exception):
            pet = Pet(
                owner_id=None,
                name=None,
                pet_type=None,
                special_notes=None
            )
            self.session.add(pet)
            self.session.commit()
        self.session.rollback()

    def test_boundary_conditions(self):
        """测试边界条件"""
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
        
        # 测试名称最大长度
        max_length_name = 'a' * 50
        pet = Pet(
            owner_id=user.id,
            name=max_length_name,
            pet_type='Dog',
            special_notes='Test special notes'
        )
        self.session.add(pet)
        self.session.commit()
        
        # 测试超过名称最大长度
        with self.assertRaises(Exception):
            pet = Pet(
                owner_id=user.id,
                name='a' * 51,
                pet_type='Dog',
                special_notes='Test special notes'
            )
            self.session.add(pet)
            self.session.commit()
        self.session.rollback()
        
        # 测试宠物类型最大长度
        max_length_pet_type = 'a' * 20
        pet = Pet(
            owner_id=user.id,
            name='Test Pet',
            pet_type=max_length_pet_type,
            special_notes='Test special notes'
        )
        self.session.add(pet)
        self.session.commit()
        
        # 测试超过宠物类型最大长度
        with self.assertRaises(Exception):
            pet = Pet(
                owner_id=user.id,
                name='Test Pet',
                pet_type='a' * 21,
                special_notes='Test special notes'
            )
            self.session.add(pet)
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
        
        # 创建一个宠物
        pet = Pet(
            owner_id=user.id,
            name='Test Pet',
            pet_type='Dog',
            special_notes='Test special notes'
        )
        self.session.add(pet)
        self.session.commit()
        expected_repr = (f'<Pet {pet.id} uuid={pet.uuid_str}'
                        f' owner_id={pet.owner_id} name=Test Pet'
                        f' pet_type=Dog special_notes=Test special notes>')
        self.assertEqual(repr(pet), expected_repr)

if __name__ == '__main__':
    unittest.main()