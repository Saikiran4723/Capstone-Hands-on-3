import re

import structlog
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from app.db.database import engine
from app.db.models import Base
from app.logging_config import configure_logging
from app.middleware.request_id import RequestIDMiddleware
from app.routes.alerts import router as alerts_router
from app.routes.analytics import router as analytics_router
from app.routes.devices import router as devices_router
from app.routes.health import router as health_router
from app.services.device_service import DeviceAlreadyExistsError, DeviceNotFoundError


configure_logging()
logger = structlog.get_logger()

Base.metadata.create_all(bind=engine)

app = FastAPI(title="Device API")

# Add CORS middleware for React frontend access
app.add_middleware(
	CORSMiddleware,
	allow_origins=["http://localhost:5173", "http://localhost:3000", "http://127.0.0.1:5173", "http://127.0.0.1:3000"],
	allow_credentials=True,
	allow_methods=["*"],
	allow_headers=["*"],
)

# Add request ID middleware
app.add_middleware(RequestIDMiddleware)


@app.exception_handler(DeviceAlreadyExistsError)
async def device_already_exists_handler(
	request: Request, error: DeviceAlreadyExistsError
) -> JSONResponse:
	# Extract device_id from error message
	device_id = extract_device_id_from_error(str(error))
	logger.warning("device_duplicate_error", device_id=device_id, error_type="DeviceAlreadyExistsError")
	return JSONResponse(status_code=409, content={"detail": str(error)})


@app.exception_handler(DeviceNotFoundError)
async def device_not_found_handler(
	request: Request, error: DeviceNotFoundError
) -> JSONResponse:
	# Extract device_id from error message
	device_id = extract_device_id_from_error(str(error))
	logger.warning("device_not_found_error", device_id=device_id, error_type="DeviceNotFoundError")
	return JSONResponse(status_code=404, content={"detail": str(error)})


def extract_device_id_from_error(error_msg: str) -> str | None:
	"""Extract device_id from error message like Device 'device-id' was not found."""
	match = re.search(r"Device '([^']+)'", error_msg)
	return match.group(1) if match else None


app.include_router(devices_router)
app.include_router(alerts_router)
app.include_router(analytics_router)
app.include_router(health_router)
