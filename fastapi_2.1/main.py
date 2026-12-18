from fastapi import Depends, FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from strawberry.fastapi import GraphQLRouter

from dependencies import api_key_auth, get_graphql_context, repository
from exceptions import CustomerNotFoundError, DuplicateEmailError
from graphql_api import schema
from routes.customer import v1_router, v2_router


app = FastAPI(
    title="FDE Customer Management API",
    description="A learning-oriented REST and GraphQL customer API.",
    version="1.0.0",
)
app.state.customer_repository = repository


@app.exception_handler(CustomerNotFoundError)
async def customer_not_found_handler(
    request: Request, exc: CustomerNotFoundError
) -> JSONResponse:
    return JSONResponse(status_code=404, content={"detail": str(exc)})


@app.exception_handler(DuplicateEmailError)
async def duplicate_email_handler(
    request: Request, exc: DuplicateEmailError
) -> JSONResponse:
    return JSONResponse(status_code=409, content={"detail": str(exc)})


@app.middleware("http")
async def request_tracking_middleware(request: Request, call_next):
    import logging
    import time
    from uuid import uuid4

    request_id = str(uuid4())
    request.state.request_id = request_id
    start = time.perf_counter()
    response = await call_next(request)
    duration = time.perf_counter() - start

    try:
        logging.info(
            "request method=%s path=%s status=%s duration=%.6f",
            request.method,
            request.url.path,
            response.status_code,
            duration,
        )
    except Exception:
        # Logging must never replace the application's response or exception.
        pass

    response.headers["X-Request-ID"] = request_id
    response.headers["X-Process-Time"] = f"{duration:.6f}"
    return response


app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173"],
    allow_methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"],
    allow_headers=["X-API-Key", "Content-Type"],
    expose_headers=["X-Request-ID", "X-Process-Time"],
    allow_credentials=False,
)


@app.get("/health", tags=["Health"], summary="Application health check")
async def health() -> dict[str, str]:
    return {"status": "ok"}


app.include_router(v1_router)
app.include_router(v2_router)

graphql_router = GraphQLRouter(
    schema,
    path="/graphql",
    context_getter=get_graphql_context,
    dependencies=[Depends(api_key_auth)],
)
app.include_router(graphql_router)
