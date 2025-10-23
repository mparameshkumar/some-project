from sqlalchemy import Column, Integer, String, Float, UniqueConstraint
from sqlalchemy.orm import Mapped, mapped_column
from .database import Base

class User(Base):
    __tablename__ = "users"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    user_name: Mapped[str] = mapped_column(String(255), unique=True, index=True, nullable=False)
    password: Mapped[str] = mapped_column(String(255), nullable=False)

class Product(Base):
    __tablename__ = "product_table"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    product_name: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    description: Mapped[str] = mapped_column(String(1000), nullable=False)
    rating: Mapped[float] = mapped_column(Float, nullable=False)
    budget: Mapped[float] = mapped_column(Float, nullable=False)
    distance_from_user: Mapped[float] = mapped_column(Float, nullable=False)

class ProductLocation(Base):
    __tablename__ = "product_location_table"
    __table_args__ = (
        UniqueConstraint("product_name", "place", name="uq_product_place"),
    )

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    product_name: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
    place: Mapped[str] = mapped_column(String(255), index=True, nullable=False)
