
import asyncio
import json
import logging
import sys
import time

import httpx


BASE_URL = "http://127.0.0.1:8000"
TOTAL_REQUESTS = 50
MAX_CONCURRENT = 10
TARGET_SPEEDUP = 8


def configure_logging(filename):
    """Configure the error logging system."""

    logging.basicConfig(
        filename=filename,
        filemode="w",
        level=logging.ERROR,
        format="%(asctime)s | %(levelname)s | %(message)s",
        encoding="utf-8"
    )


async def fetch_user(client, user_id, fault=""):
    """Fetch an individual user and handle request failures."""

    try:
        response = await client.get(
            f"/users/{user_id}",
            params={"fault": fault} if fault else None
        )

        response.raise_for_status()

        data = response.json()

        # Validate the response data
        if not isinstance(data, dict) or data.get("id") != user_id:
            raise ValueError("Unexpected response data")

        return {
            "user_id": user_id,
            "success": True,
            "data": data
        }

    except httpx.TimeoutException:
        error = "Request timed out"

    except httpx.HTTPStatusError as e:
        error = f"HTTP {e.response.status_code}"

    except httpx.RequestError as e:
        error = f"Request failed: {e}"

    except ValueError as e:
        error = f"Invalid response: {e}"

    logging.error("User %s | %s", user_id, error)

    return {
        "user_id": user_id,
        "success": False,
        "error": error
    }


async def sequential_requests(client):
    """Execute API requests one at a time."""

    results = []

    for user_id in range(1, TOTAL_REQUESTS + 1):

        result = await fetch_user(client, user_id)

        results.append(result)

    return results


async def limited_fetch(client, user_id, semaphore):
    """Control the number of simultaneous requests."""

    async with semaphore:

        return await fetch_user(client, user_id)


async def concurrent_requests(client):
    """Execute multiple API requests concurrently."""

    semaphore = asyncio.Semaphore(MAX_CONCURRENT)

    coroutines = [
        limited_fetch(client, user_id, semaphore)
        for user_id in range(1, TOTAL_REQUESTS + 1)
    ]

    return await asyncio.gather(*coroutines)


def calculate_summary(results, duration):
    """Calculate request success and performance metrics."""

    successful = sum(
        result["success"]
        for result in results
    )

    return {
        "total": len(results),
        "successful": successful,
        "failed": len(results) - successful,
        "duration_seconds": round(duration, 4)
    }


async def main():
    """Coordinate sequential and concurrent benchmark tests."""

    configure_logging("errors.log")

    async with httpx.AsyncClient(
        base_url=BASE_URL,
        timeout=5.0
    ) as client:

        # Sequential execution
        start = time.perf_counter()

        sequential_results = await sequential_requests(client)

        sequential_time = time.perf_counter() - start

        # Concurrent execution
        start = time.perf_counter()

        concurrent_results = await concurrent_requests(client)

        concurrent_time = time.perf_counter() - start

    # Calculate metrics
    sequential = calculate_summary(
        sequential_results,
        sequential_time
    )

    concurrent = calculate_summary(
        concurrent_results,
        concurrent_time
    )

    speedup = sequential_time / concurrent_time

    target_achieved = (
        sequential["successful"] == TOTAL_REQUESTS
        and concurrent["successful"] == TOTAL_REQUESTS
        and speedup >= TARGET_SPEEDUP
    )

    summary = {
        "total_requests_per_test": TOTAL_REQUESTS,
        "max_concurrent": MAX_CONCURRENT,
        "sequential": sequential,
        "concurrent": concurrent,
        "speedup": round(speedup, 2),
        "time_saved_seconds": round(
            sequential_time - concurrent_time, 4
        ),
        "target_achieved": target_achieved
    }

    # Display results
    print(json.dumps(summary, indent=4))

    # Save results into a JSON file
    with open("results.json", "w", encoding="utf-8") as file:

        json.dump(summary, file, indent=4)


async def test_errors():
    """Test request failure handling independently."""

    configure_logging("failure_tests.log")

    async with httpx.AsyncClient(
        base_url=BASE_URL,
        timeout=1.0
    ) as client:

        results = await asyncio.gather(
            fetch_user(client, 1),
            fetch_user(client, 51),
            fetch_user(client, 2, "server"),
            fetch_user(client, 3, "timeout"),
            fetch_user(client, 4, "json")
        )

    for result in results:
        print(result)


if __name__ == "__main__":

    if "--test-errors" in sys.argv:

        asyncio.run(test_errors())

    else:

        asyncio.run(main())
