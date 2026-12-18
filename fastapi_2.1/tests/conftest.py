import pytest
from fastapi.testclient import TestClient

from dependencies import get_repository
from main import app
from repositories.customer import CustomerRepository


@pytest.fixture(autouse=True)
def api_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CUSTOMER_API_KEY", "test-api-key")


@pytest.fixture
def repository() -> CustomerRepository:
    return CustomerRepository()


@pytest.fixture
def client(repository: CustomerRepository):
    original_repository = app.state.customer_repository
    app.dependency_overrides[get_repository] = lambda: repository
    app.state.customer_repository = repository
    with TestClient(app) as test_client:
        yield test_client
    app.dependency_overrides.clear()
    app.state.customer_repository = original_repository


@pytest.fixture
def auth_headers() -> dict[str, str]:
    return {"X-API-Key": "test-api-key"}


@pytest.fixture
def customer_payload() -> dict:
    return {
        "name": "Demo Customer",
        "email": "demo@example.com",
        "age": 22,
        "city": "Hosur",
    }
