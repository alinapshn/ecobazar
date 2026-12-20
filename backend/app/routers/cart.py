from fastapi import APIRouter, HTTPException
from sqlalchemy.orm import Session

from app.database import SessionDep
from app.models import CartItemDB
from app.routers.products import get_product_by_id
from app.schemas import CartItemCreate, CartItemRead, CartRead, CartItemUpdate
from app.security import CurrentUserDep

router = APIRouter(prefix="/cart", tags=["cart"])

def get_cart_item(db: Session, user_id: int, product_id: int):
    cart_item = db.query(CartItemDB).filter(
        CartItemDB.user_id == user_id,
        CartItemDB.product_id == product_id
    ).first()

    if cart_item is None:
        raise HTTPException(status_code=404, detail="product is not in the cart")

    return cart_item

@router.get("", response_model=CartRead)
def get_cart(db: SessionDep, user: CurrentUserDep):
    cart = db.query(CartItemDB).filter(CartItemDB.user_id == user.id).all()
    total_cents = 0
    for item in cart:
        if item.product.discount_price_cents is not None:
            total_cents += item.product.discount_price_cents * item.quantity
        else:
            total_cents += item.product.price_cents * item.quantity
    return {"items": cart, "total_cents": total_cents}

@router.post("/items", status_code=201, response_model=CartItemRead)
def add_cart_item(db: SessionDep, user: CurrentUserDep, payload: CartItemCreate):
    product = get_product_by_id(db, payload.product_id)

    cart_item = db.query(CartItemDB).filter(
        CartItemDB.user_id == user.id,
        CartItemDB.product_id == payload.product_id
    ).first()

    if cart_item:
        new_quantity = payload.quantity + cart_item.quantity
        if new_quantity > product.stock:
            raise HTTPException(status_code=409, detail="not enough stock")
        cart_item.quantity = new_quantity
        db.commit()
        db.refresh(cart_item)
        return cart_item

    if payload.quantity > product.stock:
        raise HTTPException(status_code=409, detail="not enough stock")

    new_cart_item = CartItemDB(
        user_id=user.id,
        product_id=payload.product_id,
        quantity=payload.quantity
    )
    db.add(new_cart_item)
    db.commit()
    db.refresh(new_cart_item)
    return new_cart_item

@router.patch("/items/{product_id}", response_model=CartItemRead)
def update_cart_item(product_id: int, db: SessionDep, user: CurrentUserDep, payload: CartItemUpdate):
    cart_item = get_cart_item(db, user.id, product_id)
    if payload.quantity > cart_item.product.stock:
        raise HTTPException(status_code=409, detail="not enough stock")
    cart_item.quantity = payload.quantity
    db.commit()
    db.refresh(cart_item)
    return cart_item

@router.delete("/items/{product_id}", status_code=204)
def delete_cart_item(db: SessionDep, user: CurrentUserDep, product_id: int):
    cart_item = get_cart_item(db, user.id, product_id)
    db.delete(cart_item)
    db.commit()