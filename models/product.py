from sqlalchemy import Column, Integer, String, Numeric, Text
from database import Base


class Product(Base):
    __tablename__ = "Products"

    id = Column(String(20), primary_key=True, index=True)
    name = Column(String(255), index=True)
    price = Column(Numeric(10, 2))
    sales_count = Column(Integer, default=0)
    view_count = Column(Integer, default=0)
    rating = Column(Numeric(2, 1), default=0.0)
    category = Column(String(100), index=True)
    brand = Column(String(100), nullable=True)
    description = Column(Text, nullable=True)