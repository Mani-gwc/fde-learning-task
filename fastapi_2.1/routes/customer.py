from typing import Annotated

from fastapi import APIRouter, Depends, Path, Query, Response, status

from dependencies import api_key_auth, get_customer_service
from schemas.customer import (
    CustomerCreate,
    CustomerResponse,
    CustomerResponseV2,
    CustomerUpdate,
)
from services.customer import CustomerService


CustomerServiceDependency = Annotated[
    CustomerService, Depends(get_customer_service)
]
CustomerId = Annotated[int, Path(gt=0)]
CityFilter = Annotated[str | None, Query()]
SearchFilter = Annotated[str | None, Query()]
Skip = Annotated[int, Query(ge=0)]
Limit = Annotated[int, Query(ge=1, le=100)]

v1_router = APIRouter(
    prefix="/api/v1",
    dependencies=[Depends(api_key_auth)],
    tags=["Customers V1"],
)
v2_router = APIRouter(
    prefix="/api/v2",
    dependencies=[Depends(api_key_auth)],
    tags=["Customers V2"],
)


@v1_router.post(
    "/customers",
    response_model=CustomerResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Create a customer",
)
def create_customer(
    customer: CustomerCreate,
    service: CustomerServiceDependency,
) -> dict:
    return service.create_customer(customer)


@v1_router.get(
    "/customers",
    response_model=list[CustomerResponse],
    summary="List customers",
)
def list_customers(
    service: CustomerServiceDependency,
    city: CityFilter = None,
    search: SearchFilter = None,
    skip: Skip = 0,
    limit: Limit = 10,
) -> list[dict]:
    return service.get_customers(
        city=city,
        search=search,
        skip=skip,
        limit=limit,
    )


@v1_router.get(
    "/customers/{customer_id}",
    response_model=CustomerResponse,
    summary="Get a customer",
)
def get_customer(
    customer_id: CustomerId,
    service: CustomerServiceDependency,
) -> dict:
    return service.get_customer(customer_id)


@v1_router.put(
    "/customers/{customer_id}",
    response_model=CustomerResponse,
    summary="Replace a customer",
)
def update_customer(
    customer_id: CustomerId,
    customer: CustomerUpdate,
    service: CustomerServiceDependency,
) -> dict:
    return service.update_customer(customer_id, customer)


@v1_router.delete(
    "/customers/{customer_id}",
    status_code=status.HTTP_204_NO_CONTENT,
    summary="Delete a customer",
)
def delete_customer(
    customer_id: CustomerId,
    service: CustomerServiceDependency,
) -> Response:
    service.delete_customer(customer_id)
    return Response(status_code=status.HTTP_204_NO_CONTENT)


@v2_router.get(
    "/customers/{customer_id}",
    response_model=CustomerResponseV2,
    summary="Get a customer using the v2 response shape",
)
def get_customer_v2(
    customer_id: CustomerId,
    service: CustomerServiceDependency,
) -> dict:
    customer = service.get_customer(customer_id)
    return {
        "customer_id": customer["id"],
        "full_name": customer["name"],
        "email": customer["email"],
        "age": customer["age"],
        "city": customer["city"],
    }
