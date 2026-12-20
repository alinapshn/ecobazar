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

def test_add_cart_item_without_token_returns_401(client, product_id):
    item_data = {"product_id": product_id, "quantity": 2}
    response = client.post("/cart/items", json=item_data)
    assert response.status_code == 401

def test_update_cart_item_replaces_quantity(client, product_id, customer_headers):
    item_data = {"product_id": product_id, "quantity": 5}
    client.post("/cart/items", json=item_data, headers=customer_headers)
    item_data["quantity"] = 2
    response = client.patch(f"/cart/items/{product_id}", json=item_data, headers=customer_headers)
    assert response.status_code == 200
    assert response.json()["quantity"] == 2

def test_update_above_stock_returns_409(client, product_id, customer_headers):
    item_data = {"product_id": product_id, "quantity": 5}
    client.post("/cart/items", json=item_data, headers=customer_headers)
    item_data["quantity"] = 11
    response = client.patch(f"/cart/items/{product_id}", json=item_data, headers=customer_headers)
    assert response.status_code == 409
    assert response.json()["detail"] == "not enough stock"

def test_update_to_zero_returns_422(client, product_id, customer_headers):
    item_data = {"product_id": product_id, "quantity": 5}
    client.post("/cart/items", json=item_data, headers=customer_headers)
    item_data["quantity"] = 0
    response = client.patch(f"/cart/items/{product_id}", json=item_data, headers=customer_headers)
    assert response.status_code == 422

def test_update_product_not_in_cart_returns_404(client, product_id, customer_headers):
    item_data = {"product_id": product_id, "quantity": 2}
    response = client.patch(f"/cart/items/{product_id}", json=item_data, headers=customer_headers)
    assert response.status_code == 404
    assert response.json()["detail"] == "product is not in the cart"

def test_update_cart_item_without_token_returns_401(client, product_id, customer_headers):
    item_data = {"product_id": product_id, "quantity": 5}
    client.post("/cart/items", json=item_data, headers=customer_headers)
    item_data["quantity"] = 2
    response = client.patch(f"/cart/items/{product_id}", json=item_data)
    assert response.status_code == 401

def test_delete_cart_item(client, product_id, customer_headers):
    item_data = {"product_id": product_id, "quantity": 2}
    client.post("/cart/items", json=item_data, headers=customer_headers)
    response_delete = client.delete(f"/cart/items/{product_id}", headers=customer_headers)
    response_get = client.get("/cart", headers=customer_headers)
    assert response_delete.status_code == 204
    assert response_get.status_code == 200
    assert len(response_get.json()["items"]) == 0

def test_delete_product_not_in_cart_returns_404(client, product_id, customer_headers):
    response = client.delete(f"/cart/items/{product_id}", headers=customer_headers)
    assert response.status_code == 404
    assert response.json()["detail"] == "product is not in the cart"

def test_delete_cart_item_without_token_returns_401(client, product_id,customer_headers):
    item_data = {"product_id": product_id, "quantity": 2}
    client.post("/cart/items", json=item_data, headers=customer_headers)
    response = client.delete(f"/cart/items/{product_id}")
    assert response.status_code == 401

def test_cart_total_uses_discount_price(client, product_id, admin_headers):
    client.patch(f"/products/{product_id}", json={"discount_price_cents": 199}, headers=admin_headers)
    item_data = {"product_id": product_id, "quantity": 2}
    client.post("/cart/items", json=item_data, headers=admin_headers)
    response = client.get("/cart", headers=admin_headers)
    assert response.json()["items"][0]["product"]["id"] == product_id
    assert response.json()["total_cents"] == 398

def test_user_cannot_change_another_users_cart(client, product_id, admin_headers, customer_headers):
    item_data = {"product_id": product_id, "quantity": 5}
    client.post("/cart/items", json=item_data, headers=customer_headers)
    admin_cart = client.get("/cart", headers=admin_headers)
    item_data["quantity"] = 2
    patch_response = client.patch(f"/cart/items/{product_id}", json=item_data, headers=admin_headers)
    delete_response = client.delete(f"/cart/items/{product_id}", headers=admin_headers)
    customer_cart = client.get("/cart", headers=customer_headers)
    assert len(admin_cart.json()["items"]) == 0
    assert patch_response.status_code == 404
    assert patch_response.json()["detail"] == "product is not in the cart"
    assert delete_response.status_code == 404
    assert delete_response.json()["detail"] == "product is not in the cart"
    assert customer_cart.json()["items"][0]["quantity"] == 5