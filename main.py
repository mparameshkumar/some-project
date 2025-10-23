import os
import logging
from dotenv import load_dotenv
from typing import List

from fastapi import FastAPI, Depends, HTTPException, status
from fastapi.security import HTTPBasic, HTTPBasicCredentials
from pydantic import BaseModel, Field
from passlib.context import CryptContext
from sqlalchemy import create_engine, select, distinct, String, Integer, Float, UniqueConstraint, func
from sqlalchemy.orm import sessionmaker, DeclarativeBase, Mapped, mapped_column, Session

# ----------------------
# Config
# ----------------------
load_dotenv()
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql+psycopg://postgres:postgres@localhost:5432/new_db")
APP_DEBUG = os.getenv("APP_DEBUG", "false").lower() == "true"
logging.basicConfig(level=logging.DEBUG if APP_DEBUG else logging.INFO)

# ----------------------
# DB setup
# ----------------------
engine = create_engine(DATABASE_URL, pool_pre_ping=True)
SessionLocal = sessionmaker(bind=engine, autocommit=False, autoflush=False)

class Base(DeclarativeBase):
    pass

# ----------------------
# Models
# ----------------------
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

# ----------------------
# Schemas
# ----------------------
class RegisterRequest(BaseModel):
    user_name: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=4, max_length=255)

class LoginResponse(BaseModel):
    authenticated: bool
    user_name: str

class ProductOut(BaseModel):
    product_name: str
    description: str
    rating: float
    budget: float
    distance_from_user: float

class ProductsResponse(BaseModel):
    place: str
    products: List[ProductOut]

# ----------------------
# Security (HTTP Basic)
# ----------------------
security = HTTPBasic()
pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

def hash_password(password: str) -> str:
    return pwd_context.hash(password)

def verify_password(plain_password: str, hashed_password: str) -> bool:
    return pwd_context.verify(plain_password, hashed_password)

def get_current_user(
    credentials: HTTPBasicCredentials = Depends(security),
    db: Session = Depends(get_db),
) -> User:
    user = db.query(User).filter(User.user_name == credentials.username).first()
    if not user or not verify_password(credentials.password, user.password):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid credentials", headers={"WWW-Authenticate": "Basic"})
    return user

# ----------------------
# App & routes
# ----------------------
app = FastAPI(title="Products API", version="1.0.0")

# Create tables on startup (simple approach)
Base.metadata.create_all(bind=engine)
try:
    logging.info("DB=%s", engine.url.render_as_string(hide_password=True))
except Exception:
    pass

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/register", status_code=201)
def register(payload: RegisterRequest, db: Session = Depends(get_db)):
    existing = db.query(User).filter(User.user_name == payload.user_name).first()
    if existing:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="user_name already exists")
    user = User(user_name=payload.user_name, password=hash_password(payload.password))
    db.add(user)
    db.commit()
    db.refresh(user)
    return {"id": user.id, "user_name": user.user_name}

@app.post("/login", response_model=LoginResponse)
def login(user = Depends(get_current_user)):
    return LoginResponse(authenticated=True, user_name=user.user_name)

@app.get("/products/{place}", response_model=ProductsResponse, dependencies=[Depends(get_current_user)])
def get_products_by_place(place: str, db: Session = Depends(get_db)):
    place = place.strip()
    # Subquery of product names that match the place
    product_names_subq = (
        select(func.trim(ProductLocation.product_name).label("product_name"))
        .where(func.trim(ProductLocation.place).ilike(f"%{place}%"))
        .distinct()
        .subquery()
    )
    # Fetch all products that are in that subquery list
    products = db.execute(
        select(Product)
        .where(func.trim(Product.product_name).in_(select(product_names_subq.c.product_name)))
        .order_by(Product.product_name)
    ).scalars().all()
    logging.debug("matched_products=%d", len(products))

    result = [
        ProductOut(
            product_name=p.product_name,
            description=p.description,
            rating=p.rating,
            budget=p.budget,
            distance_from_user=p.distance_from_user,
        )
        for p in products
    ]
    return ProductsResponse(place=place, products=result)

@app.get("/products/reva", response_model=ProductsResponse, dependencies=[Depends(get_current_user)])
def get_products_in_reva(db: Session = Depends(get_db)):
    place = "Reva"
    # Subquery of product names that match the place 'Reva'
    product_names_subq = (
        select(func.trim(ProductLocation.product_name).label("product_name"))
        .where(func.trim(ProductLocation.place).ilike(f"%{place}%"))
        .distinct()
        .subquery()
    )
    products = db.execute(
        select(Product)
        .where(func.trim(Product.product_name).in_(select(product_names_subq.c.product_name)))
        .order_by(Product.product_name)
    ).scalars().all()

    result = [
        ProductOut(
            product_name=p.product_name,
            description=p.description,
            rating=p.rating,
            budget=p.budget,
            distance_from_user=p.distance_from_user,
        )
        for p in products
    ]
    return ProductsResponse(place=place, products=result)
