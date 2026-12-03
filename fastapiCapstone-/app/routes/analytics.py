"""Analytics endpoints for device and alert insights."""

from fastapi import APIRouter, Depends
import structlog

from app.models import AnalyticsResponse
from app.repositories.analytics_repository import AnalyticsRepository
from app.db.database import get_session
from sqlalchemy.orm import Session


logger = structlog.get_logger()

router = APIRouter(prefix="/analytics", tags=["analytics"])


def get_analytics_repository(session: Session = Depends(get_session)) -> AnalyticsRepository:
    """Dependency injection for analytics repository."""
    return AnalyticsRepository(session)


@router.get("/devices", response_model=AnalyticsResponse)
def get_devices_analytics(
    repo: AnalyticsRepository = Depends(get_analytics_repository),
) -> AnalyticsResponse:
    """
    Get comprehensive device and alert analytics.
    
    Returns:
    - Total/online/offline device counts
    - Device counts grouped by type and status
    - Alert totals
    - Alert counts per device
    - Devices with multiple alerts (HAVING clause)
    - Latest 10 alerts with device context (JOIN)
    """
    logger.info("analytics_request", endpoint="/analytics/devices")
    
    # Get device summary (total/online/offline)
    device_summary = repo.get_device_summary()
    
    # Get device counts by type and status
    device_counts_by_type_and_status = repo.get_device_counts_by_type_and_status()
    
    # Get alert summary
    alert_summary = repo.get_alert_summary()
    
    # Get alert counts per device
    alert_counts_per_device = repo.get_alert_counts_per_device()
    
    # Get repeated alert devices (using GROUP BY with HAVING)
    repeated_alert_devices = repo.get_repeated_alert_devices()
    
    # Get latest alerts (using JOIN with order by)
    latest_alerts = repo.get_latest_alerts(limit=10)
    
    logger.info(
        "analytics_response",
        total_devices=device_summary["total_devices"],
        total_alerts=alert_summary["total_alerts"],
        repeated_alert_devices_count=len(repeated_alert_devices),
    )
    
    return AnalyticsResponse(
        total_devices=device_summary["total_devices"],
        online_devices=device_summary["online_count"],
        offline_devices=device_summary["offline_count"],
        total_alerts=alert_summary["total_alerts"],
        device_counts_by_type_and_status=device_counts_by_type_and_status,
        alert_counts_per_device=alert_counts_per_device,
        repeated_alert_devices=repeated_alert_devices,
        latest_alerts=latest_alerts,
    )
