from fastapi import APIRouter

from app.database import SessionDep
from app.models import AddressDB
from app.schemas import AddressCreate, AddressRead
from app.security import CurrentUserDep

router = APIRouter(prefix="/addresses", tags=["addresses"])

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