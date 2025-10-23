from pydantic import BaseModel, Field
from typing import List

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
