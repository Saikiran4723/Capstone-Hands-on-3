"""
SQLite CRUD Demo - Demonstrates all four CRUD operations.

This script demonstrates Create, Read, Update, and Delete operations using
SQLAlchemy with a temporary SQLite database. It is NOT a production endpoint
and does not modify the persistent netpulse.db.

CRUD Operations Explained:
  1. Create (INSERT): Add a new device to the database
  2. Read (SELECT): Retrieve existing devices
  3. Update (UPDATE): Modify device status
  4. Delete (DELETE): Remove a device (not exposed in public API)

This demo uses a temporary database to avoid affecting production data.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import create_engine, select
from sqlalchemy.orm import sessionmaker

from app.db.models import Base, DeviceRow
from app.models import DeviceResponse, DeviceCreate
from app.repositories.sqlalchemy_device_repository import SQLAlchemyDeviceRepository
from app.services.device_service import DeviceService


def main():
	print("\n" + "=" * 80)
	print("SQLAlchemy CRUD Demo - SQLite Operations")
	print("=" * 80 + "\n")

	# Create a temporary in-memory SQLite database
	# (In production, this would be netpulse.db with file persistence)
	engine = create_engine("sqlite:///:memory:", echo=False)
	Base.metadata.create_all(bind=engine)
	SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)

	print("✓ Created temporary SQLite database (in-memory)\n")

	# 1. CREATE - Add devices to the database
	print("OPERATION 1: CREATE (INSERT)")
	print("-" * 80)

	session = SessionLocal()
	repository = SQLAlchemyDeviceRepository(session)
	service = DeviceService(repository)

	devices = [
		DeviceCreate(
			device_id="router-01",
			name="Main Router",
			device_type="router",
			ip_address="192.168.1.1",
			status="online",
		),
		DeviceCreate(
			device_id="switch-01",
			name="Core Switch",
			device_type="switch",
			ip_address="192.168.1.2",
			status="online",
		),
		DeviceCreate(
			device_id="server-01",
			name="Web Server",
			device_type="server",
			ip_address="192.168.1.100",
			status="online",
		),
	]

	for device_create in devices:
		registered = service.register(device_create)
		print(f"  ✓ Created: {registered.device_id} ({registered.device_type}) at {registered.ip_address}")

	session.commit()
	session.close()
	print()

	# 2. READ - Retrieve devices from the database
	print("OPERATION 2: READ (SELECT)")
	print("-" * 80)

	session = SessionLocal()
	repository = SQLAlchemyDeviceRepository(session)

	all_devices = repository.list_devices()
	print(f"  ✓ Total devices: {len(all_devices)}")
	for device in all_devices:
		print(f"    - {device.device_id}: {device.name} ({device.status})")

	single_device = repository.get_device("router-01")
	if single_device:
		print(f"  ✓ Retrieved single device: {single_device.device_id}")
		print(f"    Name: {single_device.name}")
		print(f"    Type: {single_device.device_type}")
		print(f"    IP: {single_device.ip_address}")
		print(f"    Status: {single_device.status}")

	session.close()
	print()

	# 3. UPDATE - Modify device status
	print("OPERATION 3: UPDATE")
	print("-" * 80)

	session = SessionLocal()
	repository = SQLAlchemyDeviceRepository(session)
	service = DeviceService(repository)

	print("  Updating router-01 status to 'offline'...")
	updated = service.update_status("router-01", "offline")
	print(f"  ✓ Updated: {updated.device_id} status is now '{updated.status}'")

	session.commit()
	session.close()
	print()

	# 4. DELETE - Remove a device (not exposed in public API)
	print("OPERATION 4: DELETE")
	print("-" * 80)

	session = SessionLocal()

	# Find the server to delete
	stmt = select(DeviceRow).where(DeviceRow.device_id == "server-01")
	server = session.execute(stmt).scalar_one_or_none()

	if server:
		device_id = server.device_id
		device_name = server.name
		print(f"  Found device to delete: {device_id} ({device_name})")
		session.delete(server)
		session.commit()
		print(f"  ✓ Deleted: {device_id}")

	session.close()
	print()

	# Verify deletion by reading remaining devices
	print("VERIFICATION - Remaining Devices After Delete:")
	print("-" * 80)

	session = SessionLocal()
	repository = SQLAlchemyDeviceRepository(session)
	remaining = repository.list_devices()
	print(f"  ✓ Total devices after delete: {len(remaining)}")
	for device in remaining:
		print(f"    - {device.device_id}: {device.name} ({device.status})")

	session.close()
	print()

	print("=" * 80)
	print("✅ CRUD Demo Complete")
	print("=" * 80)
	print("\nSummary:")
	print("  CREATE: Added 3 devices to the database")
	print("  READ:   Retrieved all devices and queried individual device")
	print("  UPDATE: Changed device status from 'online' to 'offline'")
	print("  DELETE: Removed a device (server-01) from the database")
	print("\nNote: This demo used a temporary in-memory SQLite database.")
	print("      The persistent netpulse.db was not modified.\n")


if __name__ == "__main__":
	main()
