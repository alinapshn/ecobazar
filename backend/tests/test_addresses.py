address_data = {
    "first_name": "Anna",
    "last_name": "Muster",
    "street": "Teststrasse 1",
    "zip_code": "3000",
    "city": "Bern",
    "phone_number": "+41000000000"
}

def test_create_address(client, customer_headers):
    response_post = client.post("/addresses", json=address_data, headers=customer_headers)
    response_get = client.get("/addresses", headers=customer_headers)
    assert response_post.status_code == 201
    assert len(response_get.json()) == 1
    assert response_get.json()[0]["city"] == "Bern"

def test_create_address_wrong_zip_code_returns_422(client, customer_headers):
    response = client.post("/addresses", json={**address_data, "zip_code": "0123"}, headers=customer_headers)
    assert response.status_code == 422

def test_create_address_blank_street_returns_422(client, customer_headers):
    response = client.post("/addresses", json={**address_data, "street": "   "}, headers=customer_headers)
    assert response.status_code == 422

def test_get_addresses_shows_only_own(client, customer_headers, admin_headers):
    response_post = client.post("/addresses", json=address_data, headers=customer_headers)
    response_get = client.get("/addresses", headers=admin_headers)
    assert response_post.status_code == 201
    assert response_get.json() == []

def test_update_address(client, address_id, customer_headers):
    client.patch(f"/addresses/{address_id}", json={"city": "Muenchen"}, headers=customer_headers)
    response = client.get("/addresses", headers=customer_headers)
    assert response.json()[0]["city"] == "Muenchen"
    assert response.json()[0]["street"] == "Teststrasse 1"

def test_update_address_null_returns_422(client, address_id, customer_headers):
    response = client.patch(f"/addresses/{address_id}", json={"street": None}, headers=customer_headers)
    assert response.status_code == 422

def test_update_another_users_address_returns_404(client, address_id, customer_headers, admin_headers):
    response_patch = client.patch(f"/addresses/{address_id}", json={"city": "Muenchen"}, headers=admin_headers)
    response_get = client.get("/addresses", headers=customer_headers)
    assert response_patch.status_code == 404
    assert response_get.json()[0]["city"] == "Bern"

def test_delete_address(client, address_id, customer_headers):
    response_delete = client.delete(f"/addresses/{address_id}", headers=customer_headers)
    response_get = client.get("/addresses", headers=customer_headers)
    assert response_delete.status_code == 204
    assert response_get.json() == []

def test_delete_another_users_address_returns_404(client, address_id, customer_headers, admin_headers):
    response_delete = client.delete(f"/addresses/{address_id}", headers=admin_headers)
    response_get = client.get("/addresses", headers=customer_headers)
    assert response_delete.status_code == 404
    assert len(response_get.json()) == 1

def test_addresses_without_token_returns_401(client):
    response_get = client.get("/addresses")
    response_post = client.post("/addresses", json=address_data)
    response_patch = client.patch("/addresses/1", json={"city": "Muenchen"})
    response_delete = client.delete("/addresses/1")
    assert response_get.status_code == 401
    assert response_post.status_code == 401
    assert response_patch.status_code == 401
    assert response_delete.status_code == 401
