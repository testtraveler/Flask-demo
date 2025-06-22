from sqlalchemy.orm import Mapped, mapped_column, relationship, validates
from sqlalchemy.exc import DataError
from sqlalchemy.dialects.mysql import BIGINT, ENUM, BINARY
from uuid_extensions import uuid7
from ..utils.validation import validate_service_order_status

from . import Base


class OrderStatus(Base):
    "订单状态Model"
    __tablename__ = 'order_statuses'


    id: Mapped[int] = mapped_column(BIGINT(unsigned=True), primary_key=True, autoincrement=True, comment='订单状态ID')
    uuid: Mapped[bytes] = mapped_column(BINARY(16), unique=True, default=lambda: uuid7().bytes, comment='订单状态UUID')
    status: Mapped[str] = mapped_column(ENUM('pending', 'matched', 'in_progress', 'unpaid', 'completed', 'cancelled', 'failed'), nullable=False, comment='订单状态(pending/matched/in_progress/unpaid/completed/cancelled/failed)')

    
    service_orders = relationship('ServiceOrder', back_populates='status')
    def __init__(self, status: str):
        self.status = status
        
    @validates('status')
    def validate_status(self, key, value):
        if not validate_service_order_status(value):
            raise DataError(f"Invalid order status: {value}\nValid order status: pending, matched, in_progress, unpaid, completed, cancelled, failed")
        return value


    def __repr__(self):
        return (f'<OrderStatus {self.id} uuid={self.uuid_str}'
                f' status={self.status}>')

