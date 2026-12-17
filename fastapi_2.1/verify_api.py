import json
import os
import urllib.error
import urllib.request


BASE = "http://127.0.0.1:8002"
KEY = os.environ.get("CUSTOMER_API_KEY")
if not KEY:
    raise RuntimeError("CUSTOMER_API_KEY environment variable is required")
AUTH = {"X-API-Key": KEY}
ROWS = []


def request(method, path, body=None, headers=None):
    request_headers = dict(headers or {})
    data = None
    if body is not None:
        data = json.dumps(body).encode("utf-8")
        request_headers["Content-Type"] = "application/json"
    req = urllib.request.Request(
        BASE + path, data=data, headers=request_headers, method=method
    )
    try:
        with urllib.request.urlopen(req) as response:
            raw = response.read()
            response_headers = {
                key.lower(): value for key, value in response.headers.items()
            }
            return response.status, response_headers, raw
    except urllib.error.HTTPError as error:
        return error.code, {
            key.lower(): value for key, value in error.headers.items()
        }, error.read()


def json_data(result):
    return json.loads(result[2])


def record(scenario, expected, actual, passed):
    ROWS.append((scenario, expected, actual, "PASS" if passed else "FAIL"))


def assert_status(scenario, expected, result):
    record(scenario, str(expected), str(result[0]), result[0] == expected)


def create(payload):
    return request("POST", "/api/v1/customers", payload, AUTH)


# Public health and middleware headers.
health = request("GET", "/health")
record(
    "Public health endpoint",
    "200, status=ok",
    f"{health[0]}, {json_data(health)}",
    health[0] == 200 and json_data(health) == {"status": "ok"},
)
record(
    "Middleware response headers",
    "X-Request-ID and X-Process-Time present",
    f"x-request-id={health[1].get('x-request-id')}, x-process-time={health[1].get('x-process-time')}",
    "x-request-id" in health[1] and "x-process-time" in health[1],
)

# Authentication.
missing = request("GET", "/api/v1/customers")
assert_status("Missing API key", 401, missing)
invalid = request("GET", "/api/v1/customers", headers={"X-API-Key": "wrong"})
assert_status("Invalid API key", 401, invalid)
unicode_invalid = request(
    "GET", "/api/v1/customers", headers={"X-API-Key": "é"}
)
assert_status("Invalid Unicode API key", 401, unicode_invalid)
graphql_missing = request(
    "POST", "/graphql", {"query": "{ customers { id } }"}
)
assert_status("GraphQL missing API key", 401, graphql_missing)

# Create and collection read.
alpha = {
    "name": "Alpha Customer",
    "email": "Alpha@Example.COM",
    "age": 22,
    "city": "Hosur",
}
created = create(alpha)
assert_status("POST create customer", 201, created)
created_data = json_data(created)
alpha_id = created_data["id"]
record(
    "Create normalization",
    "trimmed name/city, lowercase email",
    str(created_data),
    created_data["email"] == "alpha@example.com"
    and created_data["name"] == "Alpha Customer"
    and created_data["city"] == "Hosur",
)

collection = request("GET", "/api/v1/customers", headers=AUTH)
assert_status("GET collection", 200, collection)
record(
    "Shared in-memory repository",
    "Created customer appears in collection",
    str(json_data(collection)),
    any(row["id"] == alpha_id for row in json_data(collection)),
)

# Retrieve by ID.
retrieved = request("GET", f"/api/v1/customers/{alpha_id}", headers=AUTH)
assert_status("GET customer by ID", 200, retrieved)
record(
    "GET customer contract",
    "id, name, email, age, city",
    str(json_data(retrieved)),
    set(json_data(retrieved)) == {"id", "name", "email", "age", "city"},
)

# Update and retain own email.
updated_payload = {
    "name": "Alpha Updated",
    "email": "alpha@example.com",
    "age": 23,
    "city": "Bangalore",
}
updated = request(
    "PUT", f"/api/v1/customers/{alpha_id}", updated_payload, AUTH
)
assert_status("PUT update customer", 200, updated)
record(
    "PUT retains own email",
    "200 and updated fields",
    str(json_data(updated)),
    json_data(updated)["name"] == "Alpha Updated"
    and json_data(updated)["email"] == "alpha@example.com",
)

# Create second customer for duplicate update tests.
beta = {
    "name": "Beta Customer",
    "email": "beta@example.com",
    "age": 30,
    "city": "Chennai",
}
beta_created = create(beta)
assert_status("POST second customer", 201, beta_created)
beta_id = json_data(beta_created)["id"]

duplicate_create = create({
    "name": "Duplicate",
    "email": "ALPHA@EXAMPLE.COM",
    "age": 40,
    "city": "Delhi",
})
assert_status("Duplicate email on create", 409, duplicate_create)

duplicate_update = request(
    "PUT",
    f"/api/v1/customers/{beta_id}",
    {"name": "Beta", "email": "alpha@example.com", "age": 30, "city": "Chennai"},
    AUTH,
)
assert_status("Duplicate email on update", 409, duplicate_update)

own_email_update = request(
    "PUT",
    f"/api/v1/customers/{beta_id}",
    beta,
    AUTH,
)
assert_status("Update retains own email", 200, own_email_update)

# Pydantic validation.
validation_cases = [
    ("Invalid email", {"name": "Valid", "email": "bad", "age": 22, "city": "Hosur"}),
    ("Invalid age", {"name": "Valid", "email": "valid@example.com", "age": 121, "city": "Hosur"}),
    ("Missing required field", {"name": "Valid", "email": "valid@example.com", "age": 22}),
    ("Unexpected field", {
        "name": "Valid",
        "email": "valid@example.com",
        "age": 22,
        "city": "Hosur",
        "id": 999,
    }),
]
for label, payload in validation_cases:
    assert_status(label, 422, create(payload))

put_missing = request(
    "PUT",
    f"/api/v1/customers/{alpha_id}",
    {"name": "Missing", "email": "alpha@example.com", "age": 23},
    AUTH,
)
assert_status("PUT missing required field", 422, put_missing)

# Customer not found.
not_found_get = request("GET", "/api/v1/customers/999999", headers=AUTH)
assert_status("GET customer not found", 404, not_found_get)
not_found_put = request(
    "PUT",
    "/api/v1/customers/999999",
    {"name": "Missing", "email": "missing@example.com", "age": 25, "city": "Delhi"},
    AUTH,
)
assert_status("PUT customer not found", 404, not_found_put)
not_found_delete = request("DELETE", "/api/v1/customers/999999", headers=AUTH)
assert_status("DELETE customer not found", 404, not_found_delete)

# Search/filter/pagination.
for index, payload in enumerate([
    {"name": "Search One", "email": "one@example.com", "age": 20, "city": "Hosur"},
    {"name": "Search Two", "email": "two@example.com", "age": 21, "city": "Hosur"},
    {"name": "Other", "email": "other@example.com", "age": 22, "city": "Chennai"},
]):
    create(payload)

filtered = request(
    "GET",
    "/api/v1/customers?city=hosur&search=SEARCH&skip=1&limit=1",
    headers=AUTH,
)
assert_status("Filter/search/pagination", 200, filtered)
filtered_rows = json_data(filtered)
record(
    "Filter before pagination",
    "One Hosur search row after skip=1",
    str(filtered_rows),
    len(filtered_rows) == 1
    and filtered_rows[0]["city"] == "Hosur"
    and "search" in filtered_rows[0]["name"].lower(),
)
empty = request(
    "GET", "/api/v1/customers?city=nowhere", headers=AUTH
)
assert_status("No matching customers", 200, empty)
record(
    "Empty collection result",
    "[]",
    str(json_data(empty)),
    json_data(empty) == [],
)

bad_skip = request("GET", "/api/v1/customers?skip=-1", headers=AUTH)
assert_status("Invalid pagination skip", 422, bad_skip)
bad_limit = request("GET", "/api/v1/customers?limit=101", headers=AUTH)
assert_status("Invalid pagination limit", 422, bad_limit)

# CORS preflight.
preflight = request(
    "OPTIONS",
    "/api/v1/customers",
    headers={
        "Origin": "http://localhost:5173",
        "Access-Control-Request-Method": "POST",
        "Access-Control-Request-Headers": "X-API-Key,Content-Type",
    },
)
assert_status("CORS preflight", 200, preflight)
record(
    "CORS allowed origin",
    "http://localhost:5173",
    preflight[1].get("access-control-allow-origin"),
    preflight[1].get("access-control-allow-origin") == "http://localhost:5173",
)

# v1/v2 contracts.
v1 = request("GET", f"/api/v1/customers/{beta_id}", headers=AUTH)
assert_status("V1 response", 200, v1)
record(
    "V1 response contract",
    "{id,name,email,age,city}",
    str(json_data(v1)),
    set(json_data(v1)) == {"id", "name", "email", "age", "city"},
)
v2 = request("GET", f"/api/v2/customers/{beta_id}", headers=AUTH)
assert_status("V2 response", 200, v2)
record(
    "V2 response contract",
    "{customer_id,full_name,email,age,city}",
    str(json_data(v2)),
    set(json_data(v2))
    == {"customer_id", "full_name", "email", "age", "city"},
)

# GraphQL field selection and REST/GraphQL shared data.
graphql_customer = request(
    "POST",
    "/graphql",
    {"query": f"{{ customer(id: {beta_id}) {{ name city }} }}"},
    AUTH,
)
assert_status("GraphQL customer query", 200, graphql_customer)
record(
    "GraphQL field selection",
    "{name,city} only",
    str(json_data(graphql_customer)),
    json_data(graphql_customer)["data"]["customer"]
    == {"name": "Beta Customer", "city": "Chennai"},
)
graphql_all = request(
    "POST", "/graphql", {"query": "{ customers { id email } }"}, AUTH
)
assert_status("GraphQL customers query", 200, graphql_all)
record(
    "REST/GraphQL shared storage",
    "REST-created beta appears in GraphQL",
    str(json_data(graphql_all)),
    any(
        row["id"] == beta_id
        for row in json_data(graphql_all)["data"]["customers"]
    ),
)

# DELETE and retrieve deleted customer.
deleted = request("DELETE", f"/api/v1/customers/{alpha_id}", headers=AUTH)
assert_status("DELETE customer", 204, deleted)
record(
    "DELETE empty response body",
    "empty bytes",
    repr(deleted[2]),
    deleted[2] == b"",
)
deleted_get = request(
    "GET", f"/api/v1/customers/{alpha_id}", headers=AUTH
)
assert_status("GET deleted customer", 404, deleted_get)

for row in ROWS:
    print("\t".join(row))

failed = [row for row in ROWS if row[3] == "FAIL"]
print(f"SUMMARY\t{len(ROWS) - len(failed)}\t{len(ROWS)}")
if failed:
    raise SystemExit(1)
