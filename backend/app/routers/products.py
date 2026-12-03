from fastapi import APIRouter, HTTPException

from app.database import SessionDep
from app.models import ProductDB, CategoryDB
from app.schemas import ProductRead, ProductCreate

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

@router.post("", status_code=201, response_model=ProductRead)
def create_product(db: SessionDep, payload: ProductCreate):
    clean_name = payload.name.strip()

    if payload.description is not None:
        clean_description = payload.description.strip()
        if clean_description == "":
            clean_description = None
    else:
        clean_description = None

    clean_image = payload.image.strip()
    if clean_name == "":
        raise HTTPException(status_code=400, detail="name cannot be blank")

    if clean_image == "":
        raise HTTPException(status_code=400, detail="image cannot be blank")

    existing_name = db.query(ProductDB).filter(ProductDB.name == clean_name).first()
    if existing_name:
        raise HTTPException(status_code=409, detail="product with this name already exists")

    category = db.query(CategoryDB).filter(CategoryDB.id == payload.category_id).first()
    if not category:
        raise HTTPException(status_code=400, detail="this category does not exist")

    new_product = ProductDB(
        name=clean_name,
        description=clean_description,
        image=clean_image,
        category_id=payload.category_id,
        price_cents=payload.price_cents,
        discount_price_cents=payload.discount_price_cents,
        stock=payload.stock
    )
    db.add(new_product)
    db.commit()
    db.refresh(new_product)
    return new_product