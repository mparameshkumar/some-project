from fastapi import APIRouter, Depends
from sqlalchemy import select, distinct, func
from sqlalchemy.orm import Session
from ..database import get_db
from ..models import Product, ProductLocation
from ..schemas import ProductsResponse, ProductOut
from ..security import get_current_user

router = APIRouter(prefix="/products", tags=["products"], dependencies=[Depends(get_current_user)])

@router.get("/{place}", response_model=ProductsResponse)
def get_products_by_place(place: str, db: Session = Depends(get_db)):
    # Fetch matching products via explicit JOIN
    place = place.strip()
    products = db.execute(
        select(Product)
        .join(ProductLocation, func.trim(Product.product_name) == func.trim(ProductLocation.product_name))
        .where(func.trim(ProductLocation.place).ilike(f"%{place}%"))
        .order_by(Product.product_name)
        .distinct()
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
