from datetime import datetime
from ipaddress import IPv4Address
from typing import Literal

from pydantic import BaseModel, ConfigDict


DeviceType = Literal["router", "switch", "server"]
DeviceStatus = Literal["online", "offline"]


class DeviceCreate(BaseModel):
	model_config = ConfigDict(
		json_schema_extra={
			"examples": [
				{
					"device_id": "router-01",
					"name": "Main router",
					"device_type": "router",
					"ip_address": "192.168.1.10",
					"status": "online",
				}
			]
		}
	)

	device_id: str
	name: str
	device_type: DeviceType
	ip_address: IPv4Address
	status: DeviceStatus = "online"


class DeviceResponse(BaseModel):
	device_id: str
	name: str
	device_type: DeviceType
	ip_address: IPv4Address
	status: DeviceStatus


class DeviceSummary(BaseModel):
	total_devices: int
	online_count: int
	offline_count: int
	device_types: list[DeviceType]


class StatusUpdate(BaseModel):
	model_config = ConfigDict(json_schema_extra={"examples": [{"status": "offline"}]})

	status: DeviceStatus


class AlertResponse(BaseModel):
	device_id: str
	message: str
	timestamp: datetime


class DeviceCountByTypeAndStatus(BaseModel):
	device_type: DeviceType
	status: DeviceStatus
	count: int


class RepeatedAlertDevice(BaseModel):
	device_id: str
	name: str
	device_type: DeviceType
	status: DeviceStatus
	alert_count: int


class LatestAlert(BaseModel):
	alert_id: int
	device_id: str
	device_name: str
	device_type: DeviceType
	device_status: DeviceStatus
	message: str
	timestamp: str


class AnalyticsResponse(BaseModel):
	"""Complete analytics response with device and alert insights."""
	total_devices: int
	online_devices: int
	offline_devices: int
	total_alerts: int
	device_counts_by_type_and_status: list[DeviceCountByTypeAndStatus]
	alert_counts_per_device: list[dict]
	repeated_alert_devices: list[RepeatedAlertDevice]
	latest_alerts: list[LatestAlert]


class HealthResponse(BaseModel):
	status: Literal["ok"]
