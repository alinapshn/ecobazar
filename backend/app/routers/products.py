from fastapi import APIRouter

from app.database import SessionDep
from app.models import ProductDB
from app.schemas import ProductRead

router = APIRouter(prefix="/products", tags=["products"])

@router.get("", response_model=list[ProductRead])
def get_products(db: SessionDep):
    products = db.query(ProductDB).all()
    return products
