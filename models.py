from pydantic import BaseModel, Field
from typing import Optional, List

class CategoryOut(BaseModel):
    category_id: int
    name: str

class ProductOut(BaseModel):
    product_id: int
    category_id: int
    name: str
    description: Optional[str] = None
    price: float
    image_url: Optional[str] = None

class ProductCreate(BaseModel):
    category_id: int
    name: str = Field(min_length=1, max_length=200)
    description: Optional[str] = Field(default=None, max_length=2000)
    price: float = Field(gt=0)