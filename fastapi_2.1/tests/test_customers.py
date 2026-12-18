def test_create_customer_returns_201(
    client, auth_headers, customer_payload
) -> None:
    response = client.post(
        "/api/v1/customers",
        json=customer_payload,
        headers=auth_headers,
    )

    assert response.status_code == 201
    assert response.json() == {
        "id": 1,
        "name": "Demo Customer",
        "email": "demo@example.com",
        "age": 22,
        "city": "Hosur",
    }


def test_retrieve_customers_returns_200(
    client, auth_headers, customer_payload
) -> None:
    client.post(
        "/api/v1/customers",
        json=customer_payload,
        headers=auth_headers,
    )

    response = client.get("/api/v1/customers", headers=auth_headers)

    assert response.status_code == 200
    assert response.json()[0]["email"] == "demo@example.com"


def test_retrieve_individual_customer_returns_200(
    client, auth_headers, customer_payload
) -> None:
    created = client.post(
        "/api/v1/customers",
        json=customer_payload,
        headers=auth_headers,
    )

    response = client.get(
        f"/api/v1/customers/{created.json()['id']}",
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Demo Customer"


def test_update_customer_returns_200(
    client, auth_headers, customer_payload
) -> None:
    created = client.post(
        "/api/v1/customers",
        json=customer_payload,
        headers=auth_headers,
    )
    update = {
        "name": "Updated Customer",
        "email": "demo@example.com",
        "age": 23,
        "city": "Chennai",
    }

    response = client.put(
        f"/api/v1/customers/{created.json()['id']}",
        json=update,
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert response.json()["name"] == "Updated Customer"
    assert response.json()["city"] == "Chennai"


def test_delete_customer_returns_204_and_deleted_customer_returns_404(
    client, auth_headers, customer_payload
) -> None:
    created = client.post(
        "/api/v1/customers",
        json=customer_payload,
        headers=auth_headers,
    )
    customer_id = created.json()["id"]

    deleted = client.delete(
        f"/api/v1/customers/{customer_id}",
        headers=auth_headers,
    )
    retrieved = client.get(
        f"/api/v1/customers/{customer_id}",
        headers=auth_headers,
    )

    assert deleted.status_code == 204
    assert deleted.content == b""
    assert retrieved.status_code == 404


def test_invalid_request_data_returns_422(
    client, auth_headers
) -> None:
    response = client.post(
        "/api/v1/customers",
        json={
            "name": "X",
            "email": "not-an-email",
            "age": 121,
            "city": "",
        },
        headers=auth_headers,
    )

    assert response.status_code == 422


def test_duplicate_email_returns_409(
    client, auth_headers, customer_payload
) -> None:
    client.post(
        "/api/v1/customers",
        json=customer_payload,
        headers=auth_headers,
    )

    response = client.post(
        "/api/v1/customers",
        json={
            **customer_payload,
            "name": "Another Customer",
        },
        headers=auth_headers,
    )

    assert response.status_code == 409
    assert response.json()["detail"] == (
        "A customer with this email already exists"
    )
