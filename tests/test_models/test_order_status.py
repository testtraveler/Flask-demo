import unittest
from uuid_extensions import uuid7, uuid7str
from app import create_app
from app.db import init_db, drop_db, get_db_session
from app.models.user_role import UserRole
from app.models.order_status import OrderStatus
from sqlalchemy import delete, inspect

class TestOrderStatus(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        """设置测试应用和数据库"""
        cls.app = create_app('development')
        cls.app_context = cls.app.app_context()
        cls.app_context.push()
        cls.db_session = get_db_session()
        init_db(cls.app)

    @classmethod
    def tearDownClass(cls):
        """清理测试数据库"""
        cls.db_session.close()
        drop_db(cls.app)
        cls.app_context.pop()

    def setUp(self):
        """为每个测试创建新会话并清理数据"""
        self.session = get_db_session()
        self.session.execute(delete(OrderStatus))
        self.session.commit()

    def tearDown(self):
        """回滚会话"""
        self.session.rollback()

    def test_creation(self):
        """测试订单状态创建"""
        status = OrderStatus(status="pending")
        self.session.add(status)
        self.session.commit()
        saved_status = self.session.query(OrderStatus).first()
        self.assertEqual(saved_status.status, "pending")

if __name__ == '__main__':
    unittest.main() 