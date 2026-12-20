def test_get_cart_empty(client, customer_headers):
    response = client.get("/cart", headers=customer_headers)
    assert response.status_code == 200
    assert response.json()["items"] == []
    assert response.json()["total_cents"] == 0

def test_get_cart_without_token_returns_401(client):
    response = client.get("/cart")
    assert response.status_code == 401

def test_add_cart_item(client, product_id, customer_headers):
    item_data = {"product_id": product_id, "quantity": 2}
    response = client.post("/cart/items", json=item_data, headers=customer_headers)
    assert response.status_code == 201
    assert response.json()["quantity"] == item_data["quantity"]
    assert response.json()["product"]["id"] == item_data["product_id"]

def test_get_cart_with_items(client, product_id, customer_headers):
    item_data = {"product_id": product_id, "quantity": 2}
    client.post("/cart/items", json=item_data, headers=customer_headers)
    response = client.get("/cart", headers=customer_headers)
    assert response.json()["items"][0]["product"]["id"] == product_id
    assert response.json()["total_cents"] == 598

def test_add_same_product_twice_sums_quantity(client, product_id, customer_headers):
    item_data = {"product_id": product_id, "quantity": 2}
    client.post("/cart/items", json=item_data, headers=customer_headers)
    item_data["quantity"] = 3
    client.post("/cart/items", json=item_data, headers=customer_headers)
    response = client.get("/cart", headers=customer_headers)
    assert len(response.json()["items"]) == 1
    assert response.json()["items"][0]["quantity"] == 5

def test_add_more_than_stock_returns_409(client, product_id, customer_headers):
    item_data = {"product_id": product_id, "quantity": 11}
    response = client.post("/cart/items", json=item_data, headers=customer_headers)
    assert response.status_code == 409
    assert response.json()["detail"] == "not enough stock"

def test_add_above_stock_in_total_returns_409(client, product_id, customer_headers):
    item_data = {"product_id": product_id, "quantity": 8}
    client.post("/cart/items", json=item_data, headers=customer_headers)
    item_data["quantity"] = 5
    response = client.post("/cart/items", json=item_data, headers=customer_headers)
    assert response.status_code == 409
    assert response.json()["detail"] == "not enough stock"

def test_add_unknown_product_returns_404(client, customer_headers):
    item_data = {"product_id": 999, "quantity": 2}
    response = client.post("/cart/items", json=item_data, headers=customer_headers)
    assert response.status_code == 404
    assert response.json()["detail"] == "product not found"