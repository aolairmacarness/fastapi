

from sqlalchemy import Column, Integer, String, Boolean, DateTime
from database import Base, engine
from datetime import datetime

class Products(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(100))
    description = Column(String(1000))
    price = Column(Integer, default=1)
    stock = Column(Integer, default=0)
    createdAt = Column(DateTime, default=datetime.now())    
    is_active = Column(Boolean, default=True)


def init_db():
    Base.metadata.create_all(bind=engine)
    