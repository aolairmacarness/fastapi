

from sqlalchemy import Column, Integer, String,Float, Boolean, DateTime, ForeignKey
from sqlalchemy.orm import relationship
from database import Base, engine
from datetime import datetime

class Orders(Base):
    __tablename__ = "orders"

    id = Column(Integer, primary_key=True, index=True)
    user_id     = Column(Integer, nullable=False, index=True)  
    username    = Column(String(50), nullable=False)           
    status      = Column(String(20), default="placed")      
    total_price = Column(Float, default=0.0)
    created_at  = Column(DateTime, default=datetime.now)

    items = relationship("OrderItems", back_populates="order")


class OrderItems(Base):
    __tablename__ = "order_items"

    id = Column(Integer, primary_key=True, index=True)
    order_id     = Column(Integer, ForeignKey("orders.id"), nullable=False)
    product_id   = Column(Integer, nullable=False)               
    product_name = Column(String(200), nullable=False)           
    price        = Column(Float, nullable=False)                
    quantity     = Column(Integer, nullable=False, default=1)

    order = relationship("Orders", back_populates="items")


def init_db():
    Base.metadata.create_all(bind=engine)
    