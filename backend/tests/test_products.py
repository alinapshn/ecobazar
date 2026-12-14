def product_data(category_id):
    return {
        "name": "Test Apple",
        "category_id": category_id,
        "price_cents": 299,
        "image": "images/products/green-apples.jpg",
    }

def test_get_products_empty(client):
    response = client.get("/products")
    assert response.status_code == 200
    assert response.json() == []

def test_create_product(client, category_id, admin_headers):
    response = client.post("/products", json=product_data(category_id), headers=admin_headers)
    assert response.status_code == 201
    assert response.json()["name"] == "Test Apple"

def test_create_product_unknown_category_returns_400(client, admin_headers):
    response = client.post("/products", json=product_data(999), headers=admin_headers)
    assert response.status_code == 400
    assert response.json()["detail"] == "this category does not exist"

def test_create_product_invalid_price_returns_422(client, category_id, admin_headers):
    data = product_data(category_id)
    data["price_cents"] = -299
    response = client.post("/products", json=data, headers=admin_headers)
    assert response.status_code == 422

def test_create_product_without_token_returns_401(client, category_id):
    response = client.post("/products", json=product_data(category_id))
    assert response.status_code == 401

def test_create_product_by_customer_returns_403(client, category_id, customer_headers):
    response = client.post("/products", json=product_data(category_id), headers=customer_headers)
    assert response.status_code == 403
    assert response.json()["detail"] == "admin privileges required"

def test_get_product_by_id(client, category_id, admin_headers):
    create_response = client.post("/products", json=product_data(category_id), headers=admin_headers)
    product_id = create_response.json()["id"]
    response = client.get(f"/products/{product_id}")
    assert response.status_code == 200
    assert response.json()["id"] == product_id

def test_get_product_not_found_returns_404(client):
    response = client.get("/products/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "product not found"

def test_update_product(client, category_id, admin_headers):
    create_response = client.post("/products", json=product_data(category_id), headers=admin_headers)
    product_id = create_response.json()["id"]
    response = client.patch(f"/products/{product_id}", json={"price_cents": 399}, headers=admin_headers)
    assert response.status_code == 200
    assert response.json()["price_cents"] == 399
    assert response.json()["name"] == product_data(category_id)["name"]

def test_update_product_unknown_id_returns_404(client, admin_headers):
    response = client.patch("/products/999", json={"price_cents": 399}, headers=admin_headers)
    assert response.status_code == 404
    assert response.json()["detail"] == "product not found"

def test_update_product_none_name_returns_400(client, category_id, admin_headers):
    create_response = client.post("/products", json=product_data(category_id), headers=admin_headers)
    product_id = create_response.json()["id"]
    response = client.patch(f"/products/{product_id}", json={"name": None}, headers=admin_headers)
    assert response.status_code == 400
    assert response.json()["detail"] == "name cannot be null"

def test_update_product_discount_price_more_than_price_returns_400(client, category_id, admin_headers):
    create_response = client.post("/products", json=product_data(category_id), headers=admin_headers)
    product_id = create_response.json()["id"]
    response = client.patch(f"/products/{product_id}", json={"discount_price_cents": 399}, headers=admin_headers)
    assert response.status_code == 400
    assert response.json()["detail"] == "discount_price_cents must be less than price_cents"

def test_update_product_without_token_returns_401(client, category_id, admin_headers):
    create_response = client.post("/products", json=product_data(category_id), headers=admin_headers)
    product_id = create_response.json()["id"]
    response = client.patch(f"/products/{product_id}", json={"price_cents": 399})
    response_get = client.get(f"/products/{product_id}")
    assert response.status_code == 401
    assert response_get.status_code == 200
    assert response_get.json()["price_cents"] == product_data(category_id)["price_cents"]

def test_update_product_by_customer_returns_403(client, category_id, admin_headers, customer_headers):
    create_response = client.post("/products", json=product_data(category_id), headers=admin_headers)
    product_id = create_response.json()["id"]
    response = client.patch(f"/products/{product_id}", json={"price_cents": 399}, headers=customer_headers)
    response_get = client.get(f"/products/{product_id}")
    assert response.status_code == 403
    assert response.json()["detail"] == "admin privileges required"
    assert response_get.status_code == 200
    assert response_get.json()["price_cents"] == product_data(category_id)["price_cents"]

def test_delete_product(client, category_id, admin_headers):
    create_response = client.post("/products", json=product_data(category_id), headers=admin_headers)
    product_id = create_response.json()["id"]
    response_delete = client.delete(f"/products/{product_id}", headers=admin_headers)
    response_get = client.get(f"/products/{product_id}")
    assert response_delete.status_code == 204
    assert response_get.status_code == 404
    assert response_get.json()["detail"] == "product not found"

def test_delete_product_not_found_returns_404(client, admin_headers):
    response = client.delete("/products/999", headers=admin_headers)
    assert response.status_code == 404
    assert response.json()["detail"] == "product not found"

def test_delete_product_without_token_returns_401(client, category_id, admin_headers):
    create_response = client.post("/products", json=product_data(category_id), headers=admin_headers)
    product_id = create_response.json()["id"]
    response_delete = client.delete(f"/products/{product_id}")
    response_get = client.get(f"/products/{product_id}")
    assert response_delete.status_code == 401
    assert response_get.status_code == 200
    assert response_get.json()["name"] == product_data(category_id)["name"]

def test_delete_product_by_customer_returns_403(client, category_id, admin_headers, customer_headers):
    create_response = client.post("/products", json=product_data(category_id), headers=admin_headers)
    product_id = create_response.json()["id"]
    response_delete = client.delete(f"/products/{product_id}", headers=customer_headers)
    response_get = client.get(f"/products/{product_id}")
    assert response_delete.status_code == 403
    assert response_delete.json()["detail"] == "admin privileges required"
    assert response_get.status_code == 200
    assert response_get.json()["name"] ==  product_data(category_id)["name"]
