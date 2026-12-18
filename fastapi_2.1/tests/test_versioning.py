def test_v1_and_v2_response_contracts(
    client, auth_headers, customer_payload
) -> None:
    created = client.post(
        "/api/v1/customers",
        json=customer_payload,
        headers=auth_headers,
    )
    customer_id = created.json()["id"]

    v1 = client.get(
        f"/api/v1/customers/{customer_id}",
        headers=auth_headers,
    )
    v2 = client.get(
        f"/api/v2/customers/{customer_id}",
        headers=auth_headers,
    )

    assert v1.status_code == 200
    assert v1.json() == {
        "id": customer_id,
        "name": "Demo Customer",
        "email": "demo@example.com",
        "age": 22,
        "city": "Hosur",
    }
    assert v2.status_code == 200
    assert v2.json() == {
        "customer_id": customer_id,
        "full_name": "Demo Customer",
        "email": "demo@example.com",
        "age": 22,
        "city": "Hosur",
    }
