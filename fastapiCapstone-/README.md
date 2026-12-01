# Device API

A small modular FastAPI service for registering and managing network devices with SQLite database persistence. Routes handle HTTP requests, the service layer applies device rules, the repository persists data to a SQLite database, and the events module creates alerts when a device goes offline.

Device and alert data is stored in a local SQLite database (`netpulse.db`). Registered devices and alerts persist across server restarts.

## Architecture

**ASGI vs. WSGI:**
- FastAPI is an ASGI application framework; Uvicorn is the ASGI server.
- ASGI supports both synchronous and asynchronous endpoints, allowing concurrent request handling.
- This lab uses synchronous SQLAlchemy lookups in `def` route handlers (not `async def`).
- For production async contexts, consider async SQLAlchemy drivers or thread-pool offloading to avoid blocking the event loop.
- WSGI (older Python standard) supports only synchronous endpoints and requires separate workers; ASGI is the modern standard.

**Database & Transaction Management:**
- Each HTTP request receives a function-scoped SQLAlchemy session via `Depends(get_session, scope="function")`.
- Repository methods stage writes using `session.add()` and `session.flush()` (not `commit()`).
- The session dependency commits on successful request completion and rolls back on any exception.
- Neither routes nor services call `session.commit()` directly; transaction boundaries are managed by the dependency.

## Setup

From the project root, create and activate a virtual environment, then install the dependencies:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

## Run

Start the development server from the project root:

```bash
python -m uvicorn app.main:app --reload
```

Open [http://127.0.0.1:8000/docs](http://127.0.0.1:8000/docs) for the interactive Swagger UI. The generated OpenAPI document is at [http://127.0.0.1:8000/openapi.json](http://127.0.0.1:8000/openapi.json).

Registered devices and alerts persist in `netpulse.db`; stopping and restarting the server retains all data.

## Examples

Run the standalone CRUD demo (uses a temporary database; does not modify `netpulse.db`):

```bash
python examples/sqlite_crud_demo.py
```

This demonstrates Create (INSERT), Read (SELECT), Update (UPDATE), and Delete (DELETE) operations using SQLAlchemy and SQLite.

## Endpoints

- `POST /devices` registers a device and returns `201`. Duplicate device IDs return `409`.
- `GET /devices` lists all registered devices.
- `GET /devices/summary` returns device totals, status counts, and sorted unique device types.
- `GET /devices/{device_id}` retrieves a device by ID; missing devices return `404`.
- `PATCH /devices/{device_id}/status` updates device status to `online` or `offline`. Returns `404` if device not found.
- `GET /devices/{device_id}/probe` simulates a network probe and returns device reachability (does not modify device state or alerts).
- `GET /alerts` lists all alerts. An alert is created when an existing device transitions from `online` to `offline`.
- `GET /health` returns `{"status":"ok"}`.

Device types are `router`, `switch`, or `server`; IP addresses must be IPv4. Status defaults to `online` when omitted during registration.

## Tests

Run the service and integration tests from the project root:

```bash
python -m pytest -q
```

Tests use in-memory SQLite databases (never the persistent `netpulse.db`). The test suite covers CRUD operations, alert creation, duplicate detection, missing-device errors, transaction rollback atomicity, and async probes.
