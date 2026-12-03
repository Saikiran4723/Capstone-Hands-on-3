from fastapi import APIRouter, Depends, Query, status, HTTPException

from app.dependencies import get_device_service
from app.models import DeviceCreate, DeviceResponse, DeviceSummary, StatusUpdate, DeviceType
from app.services.device_service import DeviceService
from app.services.probe import simulate_device_probe


# Default page size for pagination
DEFAULT_PAGE_SIZE = 10

router = APIRouter(prefix="/devices", tags=["devices"])


@router.post(
	"",
	response_model=DeviceResponse,
	status_code=status.HTTP_201_CREATED,
	responses={409: {"description": "A device with this ID already exists"}},
)
def register_device(
	device: DeviceCreate,
	service: DeviceService = Depends(get_device_service),
) -> DeviceResponse:
	return service.register(device)


@router.get("", response_model=list[DeviceResponse])
def list_devices(
	status_filter: str | None = Query(None, alias="status"),
	device_type: DeviceType | None = Query(None),
	search: str | None = Query(None),
	limit: int | None = Query(None),
	offset: int = Query(0),
	service: DeviceService = Depends(get_device_service),
) -> list[DeviceResponse]:
	# Validate pagination parameters
	if limit is not None and (limit <= 0 or limit > 100):
		raise HTTPException(status_code=422, detail="Invalid limit: must be between 1 and 100")
	if offset < 0:
		raise HTTPException(status_code=422, detail="Invalid offset: must be non-negative")
	
	# Get all devices sorted by device_id
	all_devices = service.list()
	all_devices_sorted = sorted(all_devices, key=lambda d: d.device_id)
	
	# Apply filters
	filtered = all_devices_sorted
	
	# Filter by status
	if status_filter:
		filtered = [d for d in filtered if d.status == status_filter]
	
	# Filter by device_type
	if device_type:
		filtered = [d for d in filtered if d.device_type == device_type]
	
	# Filter by search (case-insensitive search in device_id and name)
	if search:
		search_lower = search.lower()
		filtered = [
			d for d in filtered
			if search_lower in d.device_id.lower() or search_lower in d.name.lower()
		]
	
	# Apply pagination
	if limit is None and offset > 0:
		# If offset but no limit, use DEFAULT_PAGE_SIZE
		limit = DEFAULT_PAGE_SIZE
	
	if limit is None:
		# No pagination specified, return all matching devices
		return filtered
	
	# Apply offset and limit
	start = offset
	end = offset + limit
	return filtered[start:end]


@router.get("/summary", response_model=DeviceSummary)
def get_device_summary(
	service: DeviceService = Depends(get_device_service),
) -> DeviceSummary:
	return service.get_device_summary()


@router.get(
	"/{device_id}",
	response_model=DeviceResponse,
	responses={404: {"description": "Device not found"}},
)
def get_device(
	device_id: str,
	service: DeviceService = Depends(get_device_service),
) -> DeviceResponse:
	return service.get_device(device_id)


@router.get(
	"/{device_id}/probe",
	responses={404: {"description": "Device not found"}},
)
async def probe_device(
	device_id: str,
	service: DeviceService = Depends(get_device_service),
) -> dict[str, str | bool]:
	service.get_device(device_id)
	return await simulate_device_probe(device_id)


@router.patch(
	"/{device_id}/status",
	response_model=DeviceResponse,
	responses={404: {"description": "Device not found"}},
)
def update_device_status(
	device_id: str,
	status_update: StatusUpdate,
	service: DeviceService = Depends(get_device_service),
) -> DeviceResponse:
	return service.update_status(device_id, status_update)
