from datetime import datetime

from sqlalchemy import Column, String, DateTime, Integer, ForeignKey
from sqlalchemy.orm import declarative_base

Base = declarative_base()


class DeviceRow(Base):
	__tablename__ = "devices"

	device_id = Column(String, primary_key=True, index=True)
	name = Column(String, nullable=False)
	device_type = Column(String, nullable=False)
	ip_address = Column(String, nullable=False)
	status = Column(String, nullable=False)


class AlertRow(Base):
	__tablename__ = "alerts"

	id = Column(Integer, primary_key=True, index=True)
	device_id = Column(String, ForeignKey("devices.device_id"), nullable=False, index=True)
	message = Column(String, nullable=False)
	timestamp = Column(DateTime, nullable=False)
