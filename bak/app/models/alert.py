"""老年陪伴服务系统 - 告警模型"""
from app.db import db
from sqlalchemy import Column, String, Integer, TIMESTAMP, ForeignKey
from sqlalchemy.orm import relationship
from . import BaseModel

class Alert(BaseModel):
    """告警模型，对应alerts表"""
    __tablename__ = 'alerts'

    id = Column(db.BigInteger, primary_key=True, autoincrement=True, comment='告警ID')
    user_id = Column(String(36), ForeignKey('users.id'), nullable=False, comment='用户ID')
    order_id = Column(String(36), ForeignKey('service_orders.id'), comment='订单ID')
    alert_type = Column(String(20), nullable=False, comment='告警类型(health/geo/service)')
    message = Column(String(255), nullable=False, comment='告警内容')
    severity = Column(Integer, default=1, comment='严重等级(1-3)')
    triggered_at = Column(TIMESTAMP, default=BaseModel.get_utcnow(), comment='触发时间')
    resolved_at = Column(TIMESTAMP, comment='解决时间')

    # 关系定义
    user = relationship('User', back_populates='alerts')
    order = relationship('ServiceOrder', back_populates='alerts')

    def __repr__(self):
        return f'<Alert {self.id} ({self.alert_type})>'

    @classmethod
    def get_by_id(cls, alert_id):
        """通过ID获取告警"""
        return cls.query.get(alert_id)

    @classmethod
    def get_by_user(cls, user_id):
        """获取用户的所有告警"""
        return cls.query.filter_by(user_id=user_id).all()

    @classmethod
    def get_by_order(cls, order_id):
        """获取订单相关的所有告警"""
        return cls.query.filter_by(order_id=order_id).all()

    def resolve(self):
        """解决告警"""
        self.resolved_at = BaseModel.get_utcnow()
        db.session.commit()


