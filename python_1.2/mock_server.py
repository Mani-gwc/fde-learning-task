
import asyncio

from fastapi import FastAPI, HTTPException
from fastapi.responses import PlainTextResponse


app = FastAPI()


@app.get("/users/{user_id}")
async def get_user(user_id: int, fault: str = ""):
    """Return mock customer information."""

    if not 1 <= user_id <= 50:
        raise HTTPException(
            status_code=404,
            detail="User not found"
        )

    # Simulate an external API or database delay
    await asyncio.sleep(0.2)

    # Optional failure scenarios for testing
    if fault == "server":
        raise HTTPException(
            status_code=500,
            detail="Simulated server error"
        )

    if fault == "timeout":
        await asyncio.sleep(10)

    if fault == "json":
        return PlainTextResponse("Invalid JSON response")

    return {
        "id": user_id,
        "name": f"Customer {user_id}",
        "email": f"customer{user_id}@example.com"
    }
