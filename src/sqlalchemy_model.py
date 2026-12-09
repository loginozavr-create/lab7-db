"""Задание 10: Использование SQLAlchemy ORM для одной таблицы."""

from typing import List, Optional
from sqlalchemy import Column, Float, Integer, String
from sqlalchemy.orm import DeclarativeBase, Session


class Base(DeclarativeBase):
    pass


class Product(Base):
    __tablename__ = "products"

    id = Column(Integer, primary_key=True, autoincrement=True)
    name = Column(String(100), nullable=False)
    price = Column(Float, nullable=False)
    quantity = Column(Integer, default=0)
    category = Column(String(50), default="General")


class ProductRepository:
    def __init__(self, session: Session):
        self.session = session

    def add_product(
        self, name: str, price: float, quantity: int, category: str = "General"
    ) -> Product:
        product = Product(
            name=name, price=price, quantity=quantity, category=category
        )
        self.session.add(product)
        self.session.commit()
        self.session.refresh(product)
        return product

    def get_all(self) -> List[Product]:
        return self.session.query(Product).all()

    def get_by_name(self, name: str) -> Optional[Product]:
        return self.session.query(Product).filter(Product.name == name).first()