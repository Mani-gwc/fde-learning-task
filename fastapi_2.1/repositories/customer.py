from itertools import count
from threading import Lock

from exceptions import DuplicateEmailError


class CustomerRepository:
    def __init__(self) -> None:
        self._customers: dict[int, dict] = {}
        self._id_sequence = count(1)
        self._lock = Lock()

    def find_all(self) -> list[dict]:
        with self._lock:
            return [customer.copy() for customer in self._customers.values()]

    def find_by_id(self, customer_id: int) -> dict | None:
        with self._lock:
            customer = self._customers.get(customer_id)
            return customer.copy() if customer is not None else None

    def find_by_email(self, email: str) -> dict | None:
        with self._lock:
            normalized = email.casefold()
            for customer in self._customers.values():
                if customer["email"].casefold() == normalized:
                    return customer.copy()
            return None

    def create(self, customer_data: dict) -> dict:
        with self._lock:
            normalized = customer_data["email"].casefold()
            if any(
                existing["email"].casefold() == normalized
                for existing in self._customers.values()
            ):
                raise DuplicateEmailError(
                    "A customer with this email already exists"
                )
            customer_id = next(self._id_sequence)
            customer = {"id": customer_id, **customer_data}
            self._customers[customer_id] = customer.copy()
            return customer.copy()

    def update(self, customer_id: int, customer_data: dict) -> dict | None:
        with self._lock:
            if customer_id not in self._customers:
                return None
            normalized = customer_data["email"].casefold()
            if any(
                existing_id != customer_id
                and existing["email"].casefold() == normalized
                for existing_id, existing in self._customers.items()
            ):
                raise DuplicateEmailError(
                    "A customer with this email already exists"
                )
            customer = {"id": customer_id, **customer_data}
            self._customers[customer_id] = customer.copy()
            return customer.copy()

    def delete(self, customer_id: int) -> bool:
        with self._lock:
            return self._customers.pop(customer_id, None) is not None
