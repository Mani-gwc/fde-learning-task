from typing import Any

import strawberry
from pydantic import ValidationError
from strawberry.types import Info

from exceptions import CustomerNotFoundError, DuplicateEmailError
from schemas.customer import CustomerCreate
from services.customer import CustomerService


@strawberry.type
class Customer:
    id: int
    name: str
    email: str
    age: int
    city: str


def get_service(info: Info) -> CustomerService:
    context: dict[str, Any] = info.context
    return context["service"]


@strawberry.type
class Query:
    @strawberry.field
    def customers(self, info: Info) -> list[Customer]:
        return [
            Customer(**customer)
            for customer in get_service(info).get_customers(limit=None)
        ]

    @strawberry.field
    def customer(self, info: Info, id: int) -> Customer:
        try:
            return Customer(**get_service(info).get_customer(id))
        except CustomerNotFoundError as exc:
            raise strawberry.exceptions.GraphQLError("Customer not found") from exc
        except DuplicateEmailError as exc:
            raise strawberry.exceptions.GraphQLError(
                "Email conflict"
            ) from exc


@strawberry.type
class Mutation:
    @strawberry.mutation
    def create_customer(
        self,
        info: Info,
        name: str,
        email: str,
        age: int,
        city: str,
    ) -> Customer:
        try:
            customer = CustomerCreate.model_validate(
                {
                    "name": name,
                    "email": email,
                    "age": age,
                    "city": city,
                }
            )
            return Customer(**get_service(info).create_customer(customer))
        except ValidationError as exc:
            raise strawberry.exceptions.GraphQLError(
                "Invalid customer data"
            ) from exc
        except DuplicateEmailError as exc:
            raise strawberry.exceptions.GraphQLError(
                "Email conflict"
            ) from exc


schema = strawberry.Schema(query=Query, mutation=Mutation)
