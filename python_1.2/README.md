# Concurrent API Client

**FDE Topic 1.2 — Advanced Python & Async**

## Objective

Build a Python API client that compares sequential and concurrent execution of 50 HTTP requests using `asyncio` and HTTPX. The target is at least 8x speedup with zero failed requests in both benchmark runs.

## Features

- Local FastAPI mock server with a simulated 200 ms asynchronous delay.
- Sequential and concurrent execution of 50 requests each.
- Semaphore-based concurrency control (maximum 10 simultaneous requests).
- Shared HTTPX asynchronous client with connection pooling.
- HTTP status, timeout, network and response validation error handling.
- Performance measurement using `time.perf_counter()`.
- JSON benchmark reporting and separate error logs.
- Independent failure tests for HTTP 404, HTTP 500, timeout and invalid JSON.

## Technologies

- Python, asyncio, HTTPX, FastAPI and Uvicorn
- Python standard library: json, logging, sys and time

## Project Structure

```text
python_1.2/
├── main.py             # API client and benchmark
├── mock_server.py      # Local FastAPI mock server
├── requirements.txt   # Dependencies
├── README.md          # Project documentation
├── results.json       # Generated benchmark results
├── errors.log         # Generated benchmark error log
└── failure_tests.log  # Generated failure-test log
```

## Setup and Execution

Run the following commands from the `python_1.2` directory.

Install dependencies:

```powershell
py -m pip install fastapi uvicorn httpx
```

Alternatively, if `requirements.txt` is present:

```powershell
py -m pip install -r requirements.txt
```

### 1. Start the mock server (Terminal 1)

```powershell
py -m uvicorn mock_server:app --port 8000
```

Test the endpoint at `http://127.0.0.1:8000/users/1` or open Swagger UI at `http://127.0.0.1:8000/docs`.

Keep the server running.

### 2. Run the benchmark (Terminal 2)

```powershell
py main.py
```

The client executes 50 sequential requests followed by 50 concurrent requests. Both use the same HTTP client and request implementation. The concurrent run uses `asyncio.gather()` and an `asyncio.Semaphore(10)`.

### 3. Test error handling

```powershell
py main.py --test-errors
```

| Request | Scenario | Expected result |
|---|---|---|
| `/users/1` | Valid response | Success |
| `/users/51` | User not found | HTTP 404 |
| `/users/2?fault=server` | Server error | HTTP 500 |
| `/users/3?fault=timeout` | Delayed response | Request timeout |
| `/users/4?fault=json` | Invalid JSON | Parsing error |

The failure tests are separate from the performance benchmark. To test connection failures, stop the mock server and run the failure-test command again; restart the server afterward. Each run overwrites its corresponding log file.

## Benchmark Results

The actual measured results are generated in `results.json`. The report includes total requests, success and failure counts, durations, speedup, time saved and whether the target was achieved.

| Metric | Sequential | Concurrent |
|---|---:|---:|
| Requests | 50 | 50 |
| Maximum simultaneous requests | 1 | 10 |
| Successful requests (target) | 50 | 50 |
| Failed requests (target) | 0 | 0 |
| Ideal duration (excluding overhead) | 10 seconds | 1 second |

**Speedup = sequential duration / concurrent duration**

The ideal speedup is 10x. Actual timings depend on the environment and HTTP overhead. The benchmark marks `target_achieved` as `true` only when both runs complete all 50 requests successfully and the measured speedup is at least 8x.

## Learning Outcomes

- Synchronous vs asynchronous execution and blocking vs non-blocking operations.
- I/O-bound vs CPU-bound workloads, concurrency and parallelism.
- Event loops, coroutines, awaitables and `asyncio.run()`.
- Sequential awaiting and concurrent execution using `asyncio.gather()`.
- Concurrency control using semaphores and asynchronous context managers.
- HTTP client reuse, connection pooling, timeouts and exception handling.
- Performance measurement, JSON serialization and error logging.

## Conclusion

Concurrent execution overlaps independent I/O waiting periods and can reduce total execution time without compromising correctness. A concurrency limit helps control resource usage, while structured error handling prevents individual request failures from interrupting the entire batch.
