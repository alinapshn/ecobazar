from fastapi import APIRouter

from app.database import SessionDep
from app.models import CategoryDB
from app.schemas import CategoryRead

router = APIRouter(prefix="/categories", tags=["categories"])

@router.get("", response_model=list[CategoryRead])
def get_categories(db: SessionDep):
    categories = db.query(CategoryDB).order_by(CategoryDB.name).all()
    return categories
