import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

from app.database import Base, get_db
from app.main import app
from app.models import CategoryDB, UserDB, ProductDB
from app.security import hash_password

TEST_DATABASE_URL = "sqlite:///./test.db"
engine = create_engine(TEST_DATABASE_URL, connect_args={"check_same_thread": False})

@event.listens_for(engine, "connect")
def enable_foreign_keys(dbapi_connection, connection_record):
    dbapi_connection.execute("PRAGMA foreign_keys=ON")
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()

app.dependency_overrides[get_db] = override_get_db

@pytest.fixture
def client():
    Base.metadata.create_all(bind=engine)
    with TestClient(app) as test_client:
        yield test_client
    Base.metadata.drop_all(bind=engine)

@pytest.fixture
def category_id(client):
    db = TestingSessionLocal()
    category = CategoryDB(name="test")
    db.add(category)
    db.commit()
    db.refresh(category)
    db.close()
    return category.id

@pytest.fixture
def admin_headers(client):
    db = TestingSessionLocal()

    email = "test-admin@test.com"
    password = "admin123456"

    admin = UserDB(
        email=email,
        hashed_password=hash_password(password),
        role="admin",
    )
    db.add(admin)
    db.commit()
    db.close()

    response = client.post("/auth/login", json={
        "email": email,
        "password": password
    })
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def customer_headers(client):
    email = "test-customer@test.com"
    password = "customer123456"

    register_response = client.post("/auth/register", json={
        "email": email,
        "password": password
    })
    assert register_response.status_code == 201
    response = client.post("/auth/login", json={
        "email": email,
        "password": password
    })
    token = response.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}

@pytest.fixture
def product_id(client, category_id):
    db = TestingSessionLocal()
    product = ProductDB(
        name="Test Apple",
        image="images/products/green-apples.jpg",
        category_id=category_id,
        price_cents=299,
        stock=10,
    )
    db.add(product)
    db.commit()
    db.refresh(product)
    db.close()
    return product.id

@pytest.fixture
def order_id(client, product_id, customer_headers, address_id):
    client.post("/cart/items", json={"product_id": product_id, "quantity": 2}, headers=customer_headers)
    create_order = client.post("/orders", json={"address_id": address_id}, headers=customer_headers)
    return create_order.json()["id"]

@pytest.fixture
def address_id(client, customer_headers):
    address = {
        "first_name": "Anna",
        "last_name": "Muster",
        "street": "Teststrasse 1",
        "zip_code": "3000",
        "city": "Bern",
        "phone_number": "+41000000000"
    }
    response = client.post("/addresses", json=address, headers=customer_headers)
    return response.json()["id"]