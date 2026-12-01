from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.models import AlertRow, DeviceRow
from app.models import AlertResponse, DeviceResponse, DeviceStatus, StatusUpdate


class SQLAlchemyDeviceRepository:
	def __init__(self, session: Session) -> None:
		self._session = session

	def add_device(self, device: DeviceResponse) -> DeviceResponse:
		device_row = DeviceRow(
			device_id=device.device_id,
			name=device.name,
			device_type=device.device_type,
			ip_address=str(device.ip_address),
			status=device.status,
		)
		self._session.add(device_row)
		self._session.flush()
		return device

	def list_devices(self) -> list[DeviceResponse]:
		stmt = select(DeviceRow)
		rows = self._session.execute(stmt).scalars().all()
		return [
			DeviceResponse(
				device_id=row.device_id,
				name=row.name,
				device_type=row.device_type,
				ip_address=row.ip_address,
				status=row.status,
			)
			for row in rows
		]

	def get_device(self, device_id: str) -> DeviceResponse | None:
		stmt = select(DeviceRow).where(DeviceRow.device_id == device_id)
		row = self._session.execute(stmt).scalar_one_or_none()
		if row is None:
			return None
		return DeviceResponse(
			device_id=row.device_id,
			name=row.name,
			device_type=row.device_type,
			ip_address=row.ip_address,
			status=row.status,
		)

	def update_status(
		self, device_id: str, status: DeviceStatus | StatusUpdate
	) -> DeviceResponse | None:
		stmt = select(DeviceRow).where(DeviceRow.device_id == device_id)
		row = self._session.execute(stmt).scalar_one_or_none()
		if row is None:
			return None

		status_value = status.status if isinstance(status, StatusUpdate) else status
		row.status = status_value
		self._session.flush()

		return DeviceResponse(
			device_id=row.device_id,
			name=row.name,
			device_type=row.device_type,
			ip_address=row.ip_address,
			status=row.status,
		)

	def save_alert(self, alert: AlertResponse) -> AlertResponse:
		alert_row = AlertRow(
			device_id=alert.device_id,
			message=alert.message,
			timestamp=alert.timestamp,
		)
		self._session.add(alert_row)
		self._session.flush()
		return alert

	def list_alerts(self) -> list[AlertResponse]:
		stmt = select(AlertRow)
		rows = self._session.execute(stmt).scalars().all()
		result = []
		for row in rows:
			timestamp = row.timestamp
			if timestamp and timestamp.tzinfo is None:
				from datetime import timezone
				timestamp = timestamp.replace(tzinfo=timezone.utc)
			result.append(
				AlertResponse(
					device_id=row.device_id,
					message=row.message,
					timestamp=timestamp,
				)
			)
		return result
