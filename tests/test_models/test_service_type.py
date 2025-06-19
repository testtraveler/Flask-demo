# tests/test_models/test_service_type.py
import unittest
from app.model import engine
from app.models import Base
from app.models.service_type import ServiceType
from sqlalchemy.orm import sessionmaker
from sqlalchemy import delete
from sqlalchemy.exc import IntegrityError

class TestServiceType(unittest.TestCase):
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
        """为每个测试创建新会话"""
        self.session = self.Session()

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        # 删除所有ServiceType记录
        self.session.execute(delete(ServiceType))
        self.session.commit()
        self.session.close()

    def test_model_attributes(self):
        """测试ServiceType是否具有正确的属性"""
        self.assertTrue(hasattr(ServiceType, 'id'))
        self.assertTrue(hasattr(ServiceType, 'name'))
        self.assertTrue(hasattr(ServiceType, 'description'))
        self.assertTrue(hasattr(ServiceType, 'orders'))
        self.assertTrue(hasattr(ServiceType, 'companion_skills'))

    def test_create_service_type(self):
        """测试创建新的服务类型"""
        service_type = ServiceType(
            name="心理咨询",
            description="心理健康咨询服务"
        )
        self.session.add(service_type)
        self.session.commit()
        
        # 验证数据持久化
        retrieved = self.session.get(ServiceType, service_type.id)
        self.assertEqual(retrieved.name, "心理咨询")
        self.assertEqual(retrieved.description, "心理健康咨询服务")

    def test_unique_name_constraint(self):
        """测试服务类型名称的唯一性约束"""
        # 创建第一个服务类型
        service_type1 = ServiceType(name="IT支持", description="IT技术支持服务")
        self.session.add(service_type1)
        self.session.commit()
        
        # 尝试创建同名服务类型
        service_type2 = ServiceType(name="IT支持", description="IT技术支持服务")
        self.session.add(service_type2)
        with self.assertRaises(IntegrityError):
            self.session.commit()
            
    def test_required_fields(self):
        """测试必填字段约束"""
        # 测试name字段不能为空
        with self.assertRaises(IntegrityError):
            service_type = ServiceType(name=None, description="语言翻译服务")
            self.session.add(service_type)
            self.session.commit()
        self.session.rollback()
            
        # 测试description字段不能为空
        with self.assertRaises(IntegrityError):
            service_type = ServiceType(name="语言翻译", description=None)
            self.session.add(service_type)
            self.session.commit()

    def test_relationships(self):
        """测试模型关系"""
        service_type = ServiceType(name="语言翻译", description="语言交流服务")
        self.session.add(service_type)
        self.session.commit()
        
        # 验证反向引用关系
        self.assertTrue(hasattr(service_type, 'orders'))
        self.assertTrue(hasattr(service_type, 'companion_skills'))
        self.assertEqual(len(service_type.orders), 0)
        self.assertEqual(len(service_type.companion_skills), 0)

if __name__ == '__main__':
    unittest.main()
