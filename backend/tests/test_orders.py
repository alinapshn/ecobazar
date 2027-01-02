def test_create_order(client, product_id, customer_headers, address_id):
    response_cart = client.post("/cart/items", json={"product_id": product_id, "quantity": 2}, headers=customer_headers)
    response_order = client.post("/orders", json={"address_id": address_id}, headers=customer_headers)
    assert response_cart.status_code == 201
    assert response_order.status_code == 201
    assert response_order.json()["total_cents"] == 598
    assert len(response_order.json()["items"]) == 1
    assert response_order.json()["items"][0]["product_name"] == "Test Apple"
    assert response_order.json()["items"][0]["price_cents"] == 299
    assert response_order.json()["items"][0]["quantity"] == 2
    assert response_order.json()["city"] == "Bern"

def test_create_order_without_token_returns_401(client):
    response = client.post("/orders")
    assert response.status_code == 401

def test_create_order_with_empty_cart_returns_400(client, customer_headers, address_id):
    response = client.post("/orders", json={"address_id": address_id}, headers=customer_headers)
    assert response.status_code == 400
    assert response.json()["detail"] == "cart is empty"

def test_create_order_reduces_stock(client, customer_headers, product_id, address_id):
    client.post("/cart/items", json={"product_id": product_id, "quantity": 2}, headers=customer_headers)
    client.post("/orders", json={"address_id": address_id}, headers=customer_headers)
    response = client.get(f"/products/{product_id}")
    assert response.json()["stock"] == 8

def test_create_order_empties_cart(client, customer_headers, product_id, address_id):
    client.post("/cart/items", json={"product_id": product_id, "quantity": 2}, headers=customer_headers)
    client.post("/orders", json={"address_id": address_id},headers=customer_headers)
    response = client.get("/cart", headers=customer_headers)
    assert response.json()["items"] == []

def test_create_order_not_enough_stock_changes_nothing(client, customer_headers, product_id, admin_headers, address_id):
    client.post("/cart/items", json={"product_id": product_id, "quantity": 5}, headers=customer_headers)
    client.patch(f"/products/{product_id}", json={"stock": 3}, headers=admin_headers)
    response_create_order = client.post("/orders", json={"address_id": address_id},headers=customer_headers)
    response_get_stock = client.get(f"/products/{product_id}")
    response_get_cart = client.get("/cart", headers=customer_headers)
    response_get_orders = client.get("/orders", headers=customer_headers)
    assert response_create_order.status_code == 409
    assert response_create_order.json()["detail"] == "not enough stock"
    assert response_get_stock.json()["stock"] == 3
    assert response_get_cart.json()["items"][0]["quantity"] == 5
    assert response_get_orders.json() == []

def test_create_order_uses_discount_price(client, product_id, customer_headers, admin_headers, address_id):
    client.patch(f"/products/{product_id}", json={"discount_price_cents": 199}, headers=admin_headers)
    client.post("/cart/items", json={"product_id": product_id, "quantity": 2}, headers=customer_headers)
    response = client.post("/orders", json={"address_id": address_id}, headers=customer_headers)
    assert response.status_code == 201
    assert response.json()["total_cents"] == 398
    assert response.json()["items"][0]["price_cents"] == 199

def test_order_keeps_price_after_product_change(client, product_id, customer_headers, admin_headers, order_id):
    client.patch(f"/products/{product_id}", json={"price_cents": 999}, headers=admin_headers)
    response = client.get(f"/orders/{order_id}", headers=customer_headers)
    assert response.status_code == 200
    assert response.json()["items"][0]["price_cents"] == 299

def test_get_orders(client, product_id, customer_headers, address_id):
    client.post("/cart/items", json={"product_id": product_id, "quantity": 2}, headers=customer_headers)
    client.post("/orders", json={"address_id": address_id}, headers=customer_headers)
    client.post("/cart/items", json={"product_id": product_id, "quantity": 2}, headers=customer_headers)
    second_order = client.post("/orders", json={"address_id": address_id}, headers=customer_headers)
    second_order_id = second_order.json()["id"]
    response = client.get("/orders", headers=customer_headers)
    assert len(response.json()) == 2
    assert response.json()[0]["id"] == second_order_id

def test_get_order(client, customer_headers, order_id):
    response = client.get(f"/orders/{order_id}", headers=customer_headers)
    assert response.status_code == 200
    assert response.json()["id"] == order_id

def test_get_another_users_order_returns_404(client, customer_headers, admin_headers, order_id):
    response = client.get(f"/orders/{order_id}", headers=admin_headers)
    assert response.status_code == 404
    assert response.json()["detail"] == "order not found"

def test_get_orders_without_token_returns_401(client):
    response = client.get("/orders")
    assert response.status_code == 401

def test_deleted_product_stays_in_order(client, product_id, customer_headers, admin_headers, order_id):
    client.delete(f"/products/{product_id}", headers=admin_headers)
    response = client.get(f"/orders/{order_id}", headers=customer_headers)
    assert response.status_code == 200
    assert response.json()["items"][0]["product_id"] is None
    assert response.json()["items"][0]["product_name"] == "Test Apple"

def test_pay_order(client, customer_headers, order_id):
    response_pay = client.post(f"/orders/{order_id}/pay", headers=customer_headers)
    response_get = client.get(f"/orders/{order_id}", headers=customer_headers)
    assert response_pay.status_code == 200
    assert response_pay.json()["status"] == "paid"
    assert response_get.json()["status"] == "paid"

def test_pay_order_twice_returns_409(client, customer_headers, order_id):
    client.post(f"/orders/{order_id}/pay", headers=customer_headers)
    response = client.post(f"/orders/{order_id}/pay", headers=customer_headers)
    assert response.status_code == 409
    assert response.json()["detail"] == "order is already paid"

def test_pay_another_users_order_returns_404(client, customer_headers, admin_headers, order_id):
    response_pay = client.post(f"/orders/{order_id}/pay", headers=admin_headers)
    response_get = client.get(f"/orders/{order_id}", headers=customer_headers)
    assert response_pay.status_code == 404
    assert response_pay.json()["detail"] == "order not found"
    assert response_get.json()["status"] == "new"

def test_pay_order_without_token_returns_401(client, order_id):
    response = client.post(f"/orders/{order_id}/pay")
    assert response.status_code == 401

def test_create_order_without_address_returns_422(client, customer_headers):
    response = client.post("/orders", json={}, headers=customer_headers)
    assert response.status_code == 422

def test_create_order_with_another_users_address_returns_404(client, product_id, address_id, customer_headers, admin_headers):
    client.post("/cart/items", json={"product_id": product_id, "quantity": 2}, headers=admin_headers)
    response_order = client.post("/orders", json={"address_id": address_id}, headers=admin_headers)
    response_cart = client.get("/cart", headers=admin_headers)
    assert response_order.status_code == 404
    assert len(response_cart.json()["items"]) == 1

def test_order_keeps_address_after_address_change(client, order_id, address_id, customer_headers):
    client.patch(f"/addresses/{address_id}", json={"city": "Muenchen"}, headers=customer_headers)
    response = client.get(f"/orders/{order_id}", headers=customer_headers)
    assert response.json()["city"] == "Bern"
