from unittest.mock import Mock

from repositories.customer import CustomerRepository
from schemas.customer import CustomerCreate
from services.customer import CustomerService


def test_create_customer_uses_repository_and_returns_created_data() -> None:
    repository = Mock(spec=CustomerRepository)
    repository.find_by_email.return_value = None
    repository.create.return_value = {
        "id": 7,
        "name": "Mocked Customer",
        "email": "mocked@example.com",
        "age": 30,
        "city": "Delhi",
    }
    service = CustomerService(repository)
    customer = CustomerCreate(
        name="Mocked Customer",
        email="mocked@example.com",
        age=30,
        city="Delhi",
    )

    result = service.create_customer(customer)

    repository.find_by_email.assert_called_once_with("mocked@example.com")
    repository.create.assert_called_once_with(
        {
            "name": "Mocked Customer",
            "email": "mocked@example.com",
            "age": 30,
            "city": "Delhi",
        }
    )
    assert result["id"] == 7
