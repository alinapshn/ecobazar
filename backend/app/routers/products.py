from fastapi import APIRouter, HTTPException
from sqlalchemy.orm import Session

from app.database import SessionDep
from app.models import ProductDB, CategoryDB
from app.schemas import ProductRead, ProductCreate, ProductUpdate
from app.security import AdminUserDep

router = APIRouter(prefix="/products", tags=["products"])

def get_product_by_id(db: Session, product_id: int):
    product = db.query(ProductDB).filter(ProductDB.id == product_id).first()
    if product is None:
        raise HTTPException(status_code=404, detail="product not found")
    return product

@router.get("", response_model=list[ProductRead])
def get_products(db: SessionDep):
    products = db.query(ProductDB).all()
    return products

@router.get("/{product_id}", response_model=ProductRead)
def get_product(product_id: int, db: SessionDep):
    product = get_product_by_id(db, product_id)
    return product

@router.post("", status_code=201, response_model=ProductRead)
def create_product(db: SessionDep, payload: ProductCreate, admin: AdminUserDep):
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

@router.patch("/{product_id}", response_model=ProductRead)
def update_product(db: SessionDep, payload: ProductUpdate, product_id: int, admin: AdminUserDep):
    product = get_product_by_id(db, product_id)

    data = payload.model_dump(exclude_unset=True)

    required_field = ["name", "image", "category_id", "price_cents", "stock"]

    for field in required_field:
        if field in data and data[field] is None:
            raise HTTPException(status_code=400, detail=f"{field} cannot be null")

    clean_fields = ["name", "image"]

    for field in clean_fields:
        if field in data:
            clean_field = data[field].strip()
            if clean_field == "":
                raise HTTPException(status_code=400, detail=f"{field} cannot be blank")
            data[field] = clean_field

    if "description" in data and data["description"] is not None:
        clean_description = data["description"].strip()
        if clean_description == "":
            clean_description = None
        data["description"] = clean_description

    if "name" in data:
        not_unique_name = (db.query(ProductDB)
                       .filter(ProductDB.name == data["name"], ProductDB.id != product.id)
                       .first())
        if not_unique_name:
            raise HTTPException(status_code=409, detail="product with this name already exists")

    if "category_id" in data:
        category = db.query(CategoryDB).filter(CategoryDB.id == data["category_id"]).first()
        if not category:
            raise HTTPException(status_code=400, detail="this category does not exist")

    final_price = data.get("price_cents", product.price_cents)
    final_discount = data.get("discount_price_cents", product.discount_price_cents)

    if final_discount is not None and final_discount >= final_price:
        raise HTTPException(status_code=400, detail="discount_price_cents must be less than price_cents")

    for key, value in data.items():
        setattr(product, key, value)

    db.commit()
    db.refresh(product)
    return product

@router.delete("/{product_id}", status_code=204)
def delete_product(db: SessionDep, product_id: int, admin: AdminUserDep):
    product = get_product_by_id(db, product_id)
    db.delete(product)
    db.commit()
