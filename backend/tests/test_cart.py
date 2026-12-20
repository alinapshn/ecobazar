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
