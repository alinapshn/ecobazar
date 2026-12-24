from fastapi import APIRouter, HTTPException

from app.database import SessionDep
from app.models import UserDB
from app.schemas import UserCreate, UserRead, UserLogin, Token, UserUpdate
from app.security import hash_password, verify_password, create_access_token, CurrentUserDep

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

@router.post("/login", response_model=Token)
def login_user(db: SessionDep, payload: UserLogin):
    clean_email = payload.email.strip().lower()
    user = db.query(UserDB).filter(UserDB.email == clean_email).first()
    password = payload.password
    if not user or not verify_password(password, user.hashed_password):
        raise HTTPException(status_code=401, detail="invalid email or password")
    token = create_access_token(user.id)
    return {"access_token": token}

@router.get("/me", response_model=UserRead)
def get_current_user_info(user: CurrentUserDep):
    return user

@router.patch("/me", response_model=UserRead)
def update_user(db: SessionDep, payload: UserUpdate, user: CurrentUserDep):
    data = payload.model_dump(exclude_unset=True)
    clean_fields = ["first_name", "last_name", "image"]

    for field in clean_fields:
        if field in data and data[field] is not None:
            clean_field = data[field].strip()
            if clean_field == "":
                clean_field = None
            data[field] = clean_field

    if "phone_number" in data and data["phone_number"] is not None:
        not_unique_number = db.query(UserDB).filter(
            UserDB.phone_number == data["phone_number"],
            UserDB.id != user.id
        ).first()
        if not_unique_number:
            raise HTTPException(status_code=409, detail="phone number is already used")

    for key, value in data.items():
        setattr(user, key, value)

    db.commit()
    db.refresh(user)
    return user