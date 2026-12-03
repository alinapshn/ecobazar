from fastapi import APIRouter, HTTPException

from app.database import SessionDep
from app.models import ProductDB
from app.schemas import ProductRead

router = APIRouter(prefix="/products", tags=["products"])

@router.get("", response_model=list[ProductRead])
def get_products(db: SessionDep):
    products = db.query(ProductDB).all()
    return products

@router.get("/{product_id}", response_model=ProductRead)
def get_product(product_id: int, db: SessionDep):
    product = db.query(ProductDB).filter(ProductDB.id == product_id).first()
    if product is None:
        raise HTTPException(status_code=404, detail="product not found")
    return product