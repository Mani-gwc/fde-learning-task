def graphql(client, query: str, auth_headers: dict[str, str]) -> dict:
    response = client.post(
        "/graphql",
        json={"query": query},
        headers=auth_headers,
    )
    assert response.status_code == 200
    return response.json()


def test_graphql_customers_query_and_field_selection(
    client, auth_headers, customer_payload
) -> None:
    client.post(
        "/api/v1/customers",
        json=customer_payload,
        headers=auth_headers,
    )

    result = graphql(
        client,
        "{ customers { name email } }",
        auth_headers,
    )

    assert result["data"]["customers"] == [
        {"name": "Demo Customer", "email": "demo@example.com"}
    ]
    assert "id" not in result["data"]["customers"][0]


def test_graphql_customer_query(client, auth_headers, customer_payload) -> None:
    created = client.post(
        "/api/v1/customers",
        json=customer_payload,
        headers=auth_headers,
    )
    customer_id = created.json()["id"]

    result = graphql(
        client,
        f"{{ customer(id: {customer_id}) {{ id name city }} }}",
        auth_headers,
    )

    assert result["data"]["customer"] == {
        "id": customer_id,
        "name": "Demo Customer",
        "city": "Hosur",
    }


def test_graphql_create_customer_mutation(
    client, auth_headers
) -> None:
    result = graphql(
        client,
        """
        mutation {
          createCustomer(
            name: "GraphQL Customer"
            email: "graphql@example.com"
            age: 25
            city: "Chennai"
          ) {
            id
            name
            email
          }
        }
        """,
        auth_headers,
    )

    assert result["data"]["createCustomer"] == {
        "id": 1,
        "name": "GraphQL Customer",
        "email": "graphql@example.com",
    }


def test_graphql_validation_error(client, auth_headers) -> None:
    result = graphql(
        client,
        """
        mutation {
          createCustomer(
            name: "X"
            email: "invalid"
            age: 121
            city: ""
          ) {
            id
          }
        }
        """,
        auth_headers,
    )

    assert result["data"] is None
    assert "Invalid customer data" in result["errors"][0]["message"]


def test_graphql_duplicate_email_error(
    client, auth_headers, customer_payload
) -> None:
    client.post(
        "/api/v1/customers",
        json=customer_payload,
        headers=auth_headers,
    )

    result = graphql(
        client,
        """
        mutation {
          createCustomer(
            name: "Duplicate"
            email: "demo@example.com"
            age: 30
            city: "Delhi"
          ) {
            id
          }
        }
        """,
        auth_headers,
    )

    assert result["data"] is None
    assert "Email conflict" in result["errors"][0]["message"]


def test_graphql_missing_customer_error(client, auth_headers) -> None:
    result = graphql(
        client,
        "{ customer(id: 999) { id } }",
        auth_headers,
    )

    assert result["data"] is None
    assert "Customer not found" in result["errors"][0]["message"]


def test_rest_and_graphql_share_data(
    client, auth_headers, customer_payload
) -> None:
    rest_created = client.post(
        "/api/v1/customers",
        json=customer_payload,
        headers=auth_headers,
    )
    rest_id = rest_created.json()["id"]

    graphql_result = graphql(
        client,
        f"{{ customer(id: {rest_id}) {{ email }} }}",
        auth_headers,
    )
    assert graphql_result["data"]["customer"]["email"] == "demo@example.com"

    graphql_created = graphql(
        client,
        """
        mutation {
          createCustomer(
            name: "Shared"
            email: "shared@example.com"
            age: 40
            city: "Delhi"
          ) {
            id
          }
        }
        """,
        auth_headers,
    )
    shared_id = graphql_created["data"]["createCustomer"]["id"]

    rest_result = client.get(
        f"/api/v1/customers/{shared_id}",
        headers=auth_headers,
    )
    assert rest_result.status_code == 200
    assert rest_result.json()["email"] == "shared@example.com"
