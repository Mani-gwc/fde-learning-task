def test_missing_api_key_returns_401(client) -> None:
    response = client.get("/api/v1/customers")

    assert response.status_code == 401
    assert response.json()["detail"] == "Missing or invalid API key"


def test_invalid_api_key_returns_401(client) -> None:
    response = client.get(
        "/api/v1/customers",
        headers={"X-API-Key": "wrong"},
    )

    assert response.status_code == 401


def test_graphql_missing_api_key_returns_401(client) -> None:
    response = client.post(
        "/graphql",
        json={"query": "{ customers { id } }"},
    )

    assert response.status_code == 401
