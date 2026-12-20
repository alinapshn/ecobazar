from sqlalchemy import Column, Integer, String, ForeignKey, UniqueConstraint

from sqlalchemy.orm import relationship

from app.database import Base

class CategoryDB(Base):
    __tablename__ = "categories"
    id = Column(Integer, primary_key=True)
    name = Column(String, unique=True, nullable=False)

    products = relationship("ProductDB", back_populates="category")

class ProductDB(Base):
    __tablename__ = "products"
    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False, unique=True)
    description = Column(String, nullable=True)
    image = Column(String, nullable=False)
    category_id = Column(Integer, ForeignKey("categories.id", ondelete="RESTRICT"), nullable=False, index=True)
    price_cents = Column(Integer, nullable=False)
    discount_price_cents = Column(Integer, nullable=True)
    stock = Column(Integer, nullable=False, default=0)

    category = relationship("CategoryDB", back_populates="products")

class UserDB(Base):
    __tablename__ = "users"
    id = Column(Integer, primary_key=True)
    email = Column(String, nullable=False, unique=True)
    hashed_password = Column(String, nullable=False)
    role = Column(String, nullable=False, server_default="customer")
    first_name = Column(String, nullable=True)
    last_name = Column(String, nullable=True)
    phone_number = Column(String, unique=True)
    image = Column(String, nullable=True)

class CartItemDB(Base):
    __tablename__ = "cart_items"
    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey("users.id", ondelete="CASCADE"), nullable=False)
    product_id = Column(Integer, ForeignKey("products.id", ondelete="CASCADE"), nullable=False)
    quantity = Column(Integer, nullable=False)

    __table_args__ = (UniqueConstraint("user_id", "product_id"),)
    product = relationship("ProductDB")