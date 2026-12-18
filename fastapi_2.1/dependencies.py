import os
from hmac import compare_digest
from typing import Annotated

from fastapi import Depends, HTTPException, Request, status
from fastapi.security import APIKeyHeader

from repositories.customer import CustomerRepository
from services.customer import CustomerService


api_key_header = APIKeyHeader(name="X-API-Key", auto_error=False)
repository = CustomerRepository()


def get_repository() -> CustomerRepository:
    return repository


def get_customer_service(
    customer_repository: Annotated[
        CustomerRepository, Depends(get_repository)
    ],
) -> CustomerService:
    return CustomerService(customer_repository)


def api_key_auth(
    api_key: Annotated[str | None, Depends(api_key_header)],
) -> None:
    expected_key = os.getenv("CUSTOMER_API_KEY")
    if (
        expected_key is None
        or api_key is None
        or not compare_digest(
            api_key.encode("utf-8"),
            expected_key.encode("utf-8"),
        )
    ):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Missing or invalid API key",
        )


def get_graphql_context(request: Request) -> dict[str, CustomerService]:
    customer_repository = request.app.state.customer_repository
    return {"service": get_customer_service(customer_repository)}
