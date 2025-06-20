import unittest
from app.model import engine
from app.models import Base
from app.models.order_status import OrderStatus
from sqlalchemy.orm import sessionmaker
from sqlalchemy import delete, inspect

class TestOrderStatus(unittest.TestCase):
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
        # 额外清理：删除所有OrderStatus记录（确保测试间数据隔离）
        self.session.execute(delete(OrderStatus))
        self.session.commit()
        self.session.close()

    def test_model_attributes(self):
        """测试OrderStatus是否具有正确的属性"""
        self.assertTrue(hasattr(OrderStatus, 'id'))
        self.assertTrue(hasattr(OrderStatus, 'uuid'))
        self.assertTrue(hasattr(OrderStatus, 'status'))

    def test_field_types_and_constraints(self):
        """测试字段类型和约束"""
        columns = inspect(OrderStatus).columns
        
        # 验证id字段
        self.assertEqual(columns.id.type.__class__.__name__, 'BIGINT')
        self.assertTrue(columns.id.primary_key)
        self.assertTrue(columns.id.autoincrement)
        
        # 验证uuid字段
        self.assertEqual(columns.uuid.type.__class__.__name__, 'BINARY')
        self.assertEqual(columns.uuid.type.length, 16)
        self.assertTrue(columns.uuid.unique)
        
        # 验证status字段
        self.assertEqual(columns.status.type.__class__.__name__, 'ENUM')
        self.assertFalse(columns.status.nullable)

    def test_create_order_status(self):
        """测试创建新的OrderStatus"""
        order_status = OrderStatus(status='pending')
        self.session.add(order_status)
        self.session.commit()
        
        retrieved = self.session.get(OrderStatus, order_status.id)
        self.assertEqual(retrieved.status, 'pending')
        self.assertIsNotNone(retrieved.uuid)  # 验证UUID自动生成

    def test_unique_status_constraint(self):
        """测试订单状态唯一性约束"""
        order_status1 = OrderStatus(status='pending')
        self.session.add(order_status1)
        self.session.commit()
        
        order_status2 = OrderStatus(status='pending')
        self.session.add(order_status2)
        with self.assertRaises(Exception):
            self.session.commit()
        self.session.rollback()

    def test_required_fields(self):
        """测试必填字段约束"""
        with self.assertRaises(Exception):
            order_status = OrderStatus(status=None)
            self.session.add(order_status)
            self.session.commit()
        self.session.rollback()

    def test_valid_status(self):
        """测试订单状态的有效性"""
        valid_statuses = ['pending', 'matched', 'in_progress', 'completed', 'cancelled', 'failed']
        for status in valid_statuses:
            order_status = OrderStatus(status=status)
            self.session.add(order_status)
            self.session.commit()
            self.session.delete(order_status)
            self.session.commit()

    def test_invalid_status(self):
        """测试无效的订单状态"""
        invalid_status = 'invalid_status'
        with self.assertRaises(Exception):
            order_status = OrderStatus(status=invalid_status)
            self.session.add(order_status)
            self.session.commit()
        self.session.rollback()

    def test_repr_method(self):
        """测试__repr__方法"""
        order_status = OrderStatus(status='pending')
        self.session.add(order_status)
        self.session.commit()
        expected_repr = (f'<OrderStatus {order_status.id} uuid={order_status.uuid_str}'
                        f' status=pending>')
        self.assertEqual(repr(order_status), expected_repr)

if __name__ == '__main__':
    unittest.main()