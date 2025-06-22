# tests/test_models/test_order_status.py
import unittest
from app import create_app
from app.db import engine, Base
from app.models.order_status import OrderStatus
from sqlalchemy.orm import sessionmaker
from sqlalchemy import delete, inspect

class TestOrderStatus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """设置测试应用和数据库"""
        cls.app = create_app('development')
        cls.app_context = cls.app.app_context()
        cls.app_context.push()
        
        cls.Session = sessionmaker(bind=engine)
        Base.metadata.drop_all(engine)
        Base.metadata.create_all(engine)

    @classmethod
    def tearDownClass(cls):
        """清理测试数据库"""
        Base.metadata.drop_all(engine)
        cls.app_context.pop()

    def setUp(self):
        """为每个测试创建新会话"""
        self.session = self.Session()

    def tearDown(self):
        """回滚并关闭会话，清理测试数据"""
        self.session.rollback()
        # 额外清理：删除所有OrderStatus记录（确保测试间数据隔离）
        self.session.execute(delete(OrderStatus))
        self.session.commit()
        self.session.close()

    # 其他测试方法...

if __name__ == '__main__':
    unittest.main()