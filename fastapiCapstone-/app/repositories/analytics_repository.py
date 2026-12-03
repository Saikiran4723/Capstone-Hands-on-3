"""Analytics repository for advanced SQLite queries."""

from sqlalchemy import func, text, select
from sqlalchemy.orm import Session

from app.db.models import DeviceRow, AlertRow


class AnalyticsRepository:
    """Repository for analytics queries using SQLAlchemy ORM."""

    def __init__(self, session: Session):
        self.session = session

    def get_device_summary(self) -> dict:
        """Get summary of all devices."""
        query = select(
            func.count(DeviceRow.device_id).label("total_devices"),
            func.count(func.nullif(DeviceRow.status == "online", False)).label("online_count"),
            func.count(func.nullif(DeviceRow.status == "offline", False)).label("offline_count"),
        )
        result = self.session.execute(query).first()
        return {
            "total_devices": result.total_devices or 0,
            "online_count": result.online_count or 0,
            "offline_count": result.offline_count or 0,
        }

    def get_device_counts_by_type_and_status(self) -> list[dict]:
        """Get device counts grouped by type and status."""
        query = select(
            DeviceRow.device_type,
            DeviceRow.status,
            func.count(DeviceRow.device_id).label("count"),
        ).group_by(DeviceRow.device_type, DeviceRow.status)

        results = self.session.execute(query).fetchall()
        return [
            {
                "device_type": row.device_type,
                "status": row.status,
                "count": row.count,
            }
            for row in results
        ]

    def get_alert_summary(self) -> dict:
        """Get summary of all alerts."""
        query = select(func.count(AlertRow.id).label("total_alerts"))
        result = self.session.execute(query).first()
        return {"total_alerts": result.total_alerts or 0}

    def get_alert_counts_per_device(self) -> list[dict]:
        """Get alert counts grouped by device."""
        query = select(
            AlertRow.device_id,
            func.count(AlertRow.id).label("alert_count"),
        ).group_by(AlertRow.device_id)

        results = self.session.execute(query).fetchall()
        return [
            {
                "device_id": row.device_id,
                "alert_count": row.alert_count,
            }
            for row in results
        ]

    def get_repeated_alert_devices(self) -> list[dict]:
        """Get devices with more than one alert (HAVING clause)."""
        query = select(
            AlertRow.device_id,
            func.count(AlertRow.id).label("alert_count"),
            DeviceRow.name,
            DeviceRow.device_type,
            DeviceRow.status,
        ).join(
            DeviceRow, AlertRow.device_id == DeviceRow.device_id
        ).group_by(
            AlertRow.device_id, DeviceRow.name, DeviceRow.device_type, DeviceRow.status
        ).having(
            func.count(AlertRow.id) > 1
        ).order_by(func.count(AlertRow.id).desc())

        results = self.session.execute(query).fetchall()
        return [
            {
                "device_id": row.device_id,
                "name": row.name,
                "device_type": row.device_type,
                "status": row.status,
                "alert_count": row.alert_count,
            }
            for row in results
        ]

    def get_latest_alerts(self, limit: int = 10) -> list[dict]:
        """Get the latest alerts ordered by timestamp (subquery pattern)."""
        query = select(
            AlertRow.id,
            AlertRow.device_id,
            AlertRow.message,
            AlertRow.timestamp,
            DeviceRow.name,
            DeviceRow.device_type,
            DeviceRow.status,
        ).join(
            DeviceRow, AlertRow.device_id == DeviceRow.device_id
        ).order_by(
            AlertRow.timestamp.desc()
        ).limit(limit)

        results = self.session.execute(query).fetchall()
        return [
            {
                "alert_id": row.id,
                "device_id": row.device_id,
                "device_name": row.name,
                "device_type": row.device_type,
                "device_status": row.status,
                "message": row.message,
                "timestamp": row.timestamp.isoformat() if row.timestamp else None,
            }
            for row in results
        ]

    def explain_query_plan(self, query_text: str) -> list[str]:
        """Get SQLite query plan using EXPLAIN QUERY PLAN."""
        try:
            explain_query = f"EXPLAIN QUERY PLAN {query_text}"
            results = self.session.execute(text(explain_query)).fetchall()
            return [str(row[0]) for row in results]
        except Exception as e:
            return [f"Error generating query plan: {str(e)}"]
