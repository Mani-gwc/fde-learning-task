from schemas.customer import CustomerCreate, CustomerUpdate
from exceptions import CustomerNotFoundError, DuplicateEmailError
from repositories.customer import CustomerRepository


class CustomerService:
    def __init__(self, repository: CustomerRepository) -> None:
        self.repository = repository

    def create_customer(self, customer: CustomerCreate) -> dict:
        data = customer.model_dump()
        existing = self.repository.find_by_email(data["email"])
        if existing is not None:
            raise DuplicateEmailError("A customer with this email already exists")
        return self.repository.create(data)

    def get_customers(
        self,
        city: str | None = None,
        search: str | None = None,
        skip: int = 0,
        limit: int | None = 10,
    ) -> list[dict]:
        customers = self.repository.find_all()
        if city is not None:
            city_normalized = city.casefold()
            customers = [
                customer
                for customer in customers
                if customer["city"].casefold() == city_normalized
            ]
        if search is not None:
            search_normalized = search.casefold()
            customers = [
                customer
                for customer in customers
                if search_normalized in customer["name"].casefold()
                or search_normalized in customer["email"].casefold()
            ]
        if limit is None:
            return customers[skip:]
        return customers[skip : skip + limit]

    def get_customer(self, customer_id: int) -> dict:
        customer = self.repository.find_by_id(customer_id)
        if customer is None:
            raise CustomerNotFoundError("Customer not found")
        return customer

    def update_customer(
        self,
        customer_id: int,
        customer: CustomerUpdate,
    ) -> dict:
        current = self.repository.find_by_id(customer_id)
        if current is None:
            raise CustomerNotFoundError("Customer not found")

        data = customer.model_dump()
        existing = self.repository.find_by_email(data["email"])
        if existing is not None and existing["id"] != customer_id:
            raise DuplicateEmailError("A customer with this email already exists")
        return self.repository.update(customer_id, data)

    def delete_customer(self, customer_id: int) -> None:
        deleted = self.repository.delete(customer_id)
        if not deleted:
            raise CustomerNotFoundError("Customer not found")
