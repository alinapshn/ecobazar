from fastapi import APIRouter, HTTPException
from sqlalchemy.orm import Session

from app.database import SessionDep
from app.models import OrderDB, OrderItemDB, CartItemDB
from app.schemas import OrderRead, OrderCreate
from app.security import CurrentUserDep
from app.routers.addresses import get_user_address

router = APIRouter(prefix="/orders", tags=["orders"])

def get_user_order(db: Session, user_id: int, order_id: int):
    order = db.query(OrderDB).filter(
        OrderDB.user_id == user_id,
        OrderDB.id == order_id
    ).first()

    if order is None:
        raise HTTPException(status_code=404, detail="order not found")

    return order

@router.post("", status_code=201, response_model=OrderRead)
def create_order(db: SessionDep, user: CurrentUserDep, payload: OrderCreate):
    cart = db.query(CartItemDB).filter(CartItemDB.user_id == user.id).all()
    address = get_user_address(db, user.id, payload.address_id)
    if not cart:
        raise HTTPException(status_code=400, detail="cart is empty")

    for item in cart:
        if item.quantity > item.product.stock:
            raise HTTPException(status_code=409, detail="not enough stock")

    total_cents = 0
    order_items = []

    for item in cart:
        if item.product.discount_price_cents is not None:
            price_cents = item.product.discount_price_cents
        else:
            price_cents = item.product.price_cents

        order_items.append(OrderItemDB(
            product_id=item.product_id,
            product_name=item.product.name,
            price_cents=price_cents,
            quantity=item.quantity,
        ))

        total_cents += price_cents * item.quantity
        item.product.stock -= item.quantity
        db.delete(item)

    new_order = OrderDB(
        user_id=user.id,
        total_cents=total_cents,
        items=order_items,
        first_name=address.first_name,
        last_name=address.last_name,
        street=address.street,
        zip_code=address.zip_code,
        city=address.city,
        phone_number=address.phone_number,
    )

    db.add(new_order)
    db.commit()
    db.refresh(new_order)

    return new_order

@router.get("", response_model=list[OrderRead])
def get_orders(db: SessionDep, user: CurrentUserDep):
    orders = db.query(OrderDB).filter(OrderDB.user_id == user.id).order_by(OrderDB.id.desc()).all()
    return orders

@router.get("/{order_id}", response_model=OrderRead)
def get_order(db: SessionDep, user: CurrentUserDep, order_id: int):
    order = get_user_order(db, user.id, order_id)
    return order

@router.post("/{order_id}/pay", response_model=OrderRead)
def pay_order(db: SessionDep, user: CurrentUserDep, order_id: int):
    order = get_user_order(db, user.id, order_id)
    if order.status == "paid":
        raise HTTPException(status_code=409, detail="order is already paid")
    order.status = "paid"
    db.commit()
    db.refresh(order)
    return order