import sys

from app.database import SessionLocal
from app.models import UserDB


def make_admin(email: str):
    email = email.lower().strip()
    if not email:
        print("please, enter the user's email email you want to make an admin")
        return

    db = SessionLocal()
    user = db.query(UserDB).filter(UserDB.email == email).first()

    if user is None:
        print("please, register first via /auth/register")
        db.close()
        return

    user.role = "admin"
    db.commit()
    db.close()
    print(f"{email} is now admin")

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("please, enter the user's email email you want to make an admin")
        print("usage: python -m app.create_admin <email>")
        sys.exit(1)
    make_admin(sys.argv[1])