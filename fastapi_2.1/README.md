# FDE Day 5 - FastAPI, GraphQL, API Versioning and Testing

Learning-oriented customer API for curriculum topics 2.1, 2.2, and 2.3.

## Architecture

```text
fastapi_2.1/
├── main.py
├── dependencies.py
├── exceptions.py
├── graphql_api.py
├── verify_api.py
├── routes/
├── schemas/
├── services/
├── repositories/
├── tests/
├── .vscode/
├── requirements.txt
└── README.md
```

- `main.py` creates the application, middleware, CORS, exception handlers, and routers.
- `dependencies.py` provides the shared repository, service, API-key auth, and GraphQL context.
- `exceptions.py` defines service-level business exceptions.
- `routes/customer.py` contains thin REST endpoints and v1/v2 route prefixes.
- `schemas/customer.py` contains Pydantic V2 input and response schemas.
- `services/customer.py` contains customer business rules.
- `repositories/customer.py` contains lock-protected in-memory storage and ID generation.
- `graphql_api.py` defines the Strawberry query and mutation resolvers.
- `tests/` contains isolated pytest coverage for REST, auth, GraphQL,
  versioning, and service behavior.
- `requirements.txt` pins runtime and testing dependencies.
- `.vscode/launch.json` provides portable Uvicorn and pytest debug profiles.
- `.gitignore` excludes virtual environments, caches, and local secrets.
- `README.md` documents setup, usage, and verification.

Storage is temporary: all customers reset when the application restarts. This is a
single-process learning example, not production persistence or multi-worker support.

## Setup (Windows PowerShell)

```powershell
cd D:\Learn\fastapi_2.1
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
$env:CUSTOMER_API_KEY = "local-development-key"
python -m uvicorn main:app --host 127.0.0.1 --port 8002 --reload
```

Open `http://127.0.0.1:8002/docs` for Swagger UI.

## REST endpoints

All customer endpoints require `X-API-Key`.

| Method | Endpoint | Status |
|---|---|---|
| POST | `/api/v1/customers` | 201 |
| GET | `/api/v1/customers` | 200 |
| GET | `/api/v1/customers/{id}` | 200 |
| PUT | `/api/v1/customers/{id}` | 200 |
| DELETE | `/api/v1/customers/{id}` | 204 |
| GET | `/api/v2/customers/{id}` | 200 |
| GET | `/health` | 200 |

Collection query parameters: `city`, `search`, `skip` (minimum 0), and `limit`
(1-100). Filtering occurs before pagination.

Example:

```powershell
$headers = @{ "X-API-Key" = "local-development-key" }
$body = @{
  name = "Demo Customer"
  email = "customer@example.com"
  age = 22
  city = "Hosur"
} | ConvertTo-Json

Invoke-RestMethod -Uri "http://127.0.0.1:8002/api/v1/customers" `
  -Method Post -Headers $headers -ContentType "application/json" -Body $body
```

The v2 response uses `customer_id` and `full_name` while sharing the same
repository and service.

## GraphQL

`/graphql` is protected by the same API key. Send the key in the request header.

```graphql
query {
  customers {
    id
    name
    email
  }
}
```

GraphQL supports field selection and uses the same repository as REST.

Create a customer with direct mutation arguments:

```graphql
mutation {
  createCustomer(
    name: "Mani"
    email: "mani@example.com"
    age: 22
    city: "Hosur"
  ) {
    id
    name
    email
  }
}
```

Mutation input is validated with the existing Pydantic `CustomerCreate` model.
Invalid input returns a GraphQL error, and duplicate email addresses return an
email conflict error. A missing customer also returns a GraphQL error.

## API versioning

Both versions use the same customer service and repository. V1 preserves the
original response shape:

```json
{
  "id": 1,
  "name": "Demo Customer",
  "email": "demo@example.com",
  "age": 22,
  "city": "Hosur"
}
```

V2 changes only the response names for the individual customer endpoint:

```json
{
  "customer_id": 1,
  "full_name": "Demo Customer",
  "email": "demo@example.com",
  "age": 22,
  "city": "Hosur"
}
```

V1 consumers continue to receive `id` and `name`; V2 consumers receive
`customer_id` and `full_name`.

## Verification

Run the complete automated test suite without a manually running server:

```powershell
cd D:\Learn\fastapi_2.1
.\.venv\Scripts\python.exe -m pytest -q
```

The complete Pytest suite result was **19 passed, 0 failed**.

With the server running on port 8002, execute the reproducible verification
script from the project directory:

```powershell
$env:CUSTOMER_API_KEY = "local-development-key"
python verify_api.py
```

The script reads the API key from `CUSTOMER_API_KEY` and requires no
machine-specific paths. Focused verification was executed against a live
Uvicorn server on port 8002.
The result was **45/45 checks passed**.

| Scenario | Expected | Actual | Result |
|---|---|---|---|
| Public health and middleware headers | 200 with request ID/process-time headers | 200 with both headers | PASS |
| Missing, invalid, and Unicode invalid API keys | 401 | 401 for all cases | PASS |
| POST create and normalization | 201 with normalized fields | 201 with normalized fields | PASS |
| GET collection and customer by ID | 200 | 200 | PASS |
| PUT update and own-email retention | 200 | 200 | PASS |
| Duplicate email on create/update | 409 | 409 | PASS |
| Pydantic validation and PUT missing fields | 422 | 422 | PASS |
| Customer not found for GET/PUT/DELETE | 404 | 404 | PASS |
| Filter/search/pagination and empty result | 200, correctly filtered or [] | 200, correct result | PASS |
| Invalid pagination | 422 | 422 | PASS |
| CORS preflight | 200 with allowed origin | 200 with allowed origin | PASS |
| v1/v2 response contracts | Exact response fields | Exact response fields | PASS |
| GraphQL query and field selection | 200 with selected fields only | 200 with selected fields only | PASS |
| REST/GraphQL shared storage | REST-created customer visible in GraphQL | Customer visible | PASS |
| GraphQL mutation and errors | Create, validation, duplicate, and missing-customer behavior | Correct GraphQL results/errors | PASS |
| DELETE and deleted customer retrieval | 204 with empty body, then 404 | 204 empty body, then 404 | PASS |

## Concepts learned

- Router-service-repository separation
- Pydantic V2 validation and model inheritance
- FastAPI dependency injection
- API-key authentication and centralized exceptions
- Middleware, CORS, and API versioning
- Strawberry GraphQL queries, mutations, validation, and field selection
- Pytest fixtures, FastAPI `TestClient`, dependency overrides, and mocks
- VS Code debug profiles for Uvicorn and Pytest

## Known limitations

- In-memory storage resets at restart.
- A single process is supported; this is not multi-worker persistence.
- API-key authentication is intentionally simple and is not a user/session
  authentication system.
- GraphQL intentionally omits subscriptions, federation, authentication
  beyond the shared API key, and advanced infrastructure.
- The test suite uses in-memory state and resets it for each test.
