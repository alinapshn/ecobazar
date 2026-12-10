from fastapi import APIRouter, HTTPException

from app.database import SessionDep
from app.models import UserDB
from app.schemas import UserCreate, UserRead
from app.security import hash_password

router = APIRouter(prefix="/auth", tags=["auth"])

@router.post("/register", status_code=201, response_model=UserRead)
def create_user(db: SessionDep, payload: UserCreate):
    clean_email = payload.email.strip().lower()
    existing_email = db.query(UserDB).filter(UserDB.email == clean_email).first()
    if existing_email:
        raise HTTPException(status_code=409, detail="user with this email already exists")
    new_user = UserDB(email = clean_email, hashed_password=hash_password(payload.password))
    db.add(new_user)
    db.commit()
    db.refresh(new_user)
    return new_user
