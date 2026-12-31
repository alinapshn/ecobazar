from fastapi import APIRouter, HTTPException
from sqlalchemy.orm import Session

from app.database import SessionDep
from app.models import AddressDB
from app.schemas import AddressCreate, AddressRead, AddressUpdate
from app.security import CurrentUserDep

router = APIRouter(prefix="/addresses", tags=["addresses"])

def get_user_address(db: Session, user_id: int, address_id: int):
    address = db.query(AddressDB).filter(
        AddressDB.user_id == user_id,
        AddressDB.id == address_id
    ).first()

    if address is None:
        raise HTTPException(status_code=404, detail="address not found")

    return address

@router.get("", response_model=list[AddressRead])
def get_addresses(db: SessionDep, user: CurrentUserDep):
    addresses = db.query(AddressDB).filter(AddressDB.user_id == user.id).order_by(AddressDB.id).all()
    return addresses

@router.post("",status_code=201, response_model=AddressRead)
def create_address(db: SessionDep, user: CurrentUserDep, payload: AddressCreate):
    new_address = AddressDB(**payload.model_dump(), user_id=user.id)
    db.add(new_address)
    db.commit()
    db.refresh(new_address)
    return new_address

@router.patch("/{address_id}", response_model=AddressRead)
def update_address(db: SessionDep, user: CurrentUserDep, payload: AddressUpdate, address_id: int):
    address = get_user_address(db, user.id, address_id)
    data = payload.model_dump(exclude_unset=True)
    for key, value in data.items():
        setattr(address, key, value)

    db.commit()
    db.refresh(address)
    return address

@router.delete("/{address_id}", status_code=204)
def delete_address(db: SessionDep, user: CurrentUserDep, address_id: int):
    address = get_user_address(db, user.id, address_id)
    db.delete(address)
    db.commit()