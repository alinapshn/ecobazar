import json
from pathlib import Path

from app.database import SessionLocal
from app.models import CategoryDB, ProductDB

DATA_FILE = Path(__file__).parent.parent.parent/"frontend"/"backend"/"products.json"

def seed(db):
    if db.query(CategoryDB).first():
        print("the database is already seeded")
        return

    with open(DATA_FILE) as f:
        products = json.load(f)

    categories = set()

    for product in products:
        categories.add(product["category"])

    for category in categories:
        category_obj = CategoryDB(name=category)
        db.add(category_obj)

    db.commit()

    for product in products:
        found_category = db.query(CategoryDB).filter(CategoryDB.name == product["category"]).first()

        if product["inStock"]:
            stock = 20
        else:
            stock = 0

        discount = product.get("discountPriceCents")
        if discount == 0:
            discount = None

        product_obj = ProductDB(
            name=product["name"],
            image=product["image"],
            price_cents=product["priceCents"],
            discount_price_cents=discount,
            stock=stock,
            category_id=found_category.id,
        )

        db.add(product_obj)

    db.commit()
    print("products saved")

db = SessionLocal()
try:
    seed(db)
finally:
    db.close()