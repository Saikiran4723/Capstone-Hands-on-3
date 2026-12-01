import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.models import Base, DeviceRow, AlertRow
from app.models import DeviceCreate
from app.repositories.sqlalchemy_device_repository import SQLAlchemyDeviceRepository
from app.services.device_service import DeviceService


@pytest.fixture
def db_session_with_rollback_test():
	"""Create an in-memory SQLite database for rollback testing."""
	engine = create_engine("sqlite:///:memory:")
	Base.metadata.create_all(bind=engine)
	SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
	session = SessionLocal()
	yield session, SessionLocal, engine
	session.close()


def test_rollback_atomicity_on_exception(db_session_with_rollback_test):
	"""
	Verify that if an exception occurs after staging device and alert changes,
	neither change is visible in a new session (transaction rollback).
	"""
	session, SessionLocal, engine = db_session_with_rollback_test
	repository = SQLAlchemyDeviceRepository(session)
	service = DeviceService(repository)

	device_create = DeviceCreate(
		device_id="router-01",
		name="Main router",
		device_type="router",
		ip_address="192.168.1.10",
		status="online",
	)

	# Register device (adds to repo)
	service.register(device_create)

	# Update status to offline (triggers alert creation)
	service.update_status("router-01", "offline")

	# At this point, changes are flushed but not committed
	# Simulate an exception that would cause rollback
	try:
		# Simulate a failure after staging changes but before commit
		raise Exception("Simulated failure during request processing")
	except Exception:
		# In real code, get_session() would catch this and rollback
		session.rollback()

	# Close the first session without commit
	session.close()

	# Create a new session to verify rollback happened
	new_session = SessionLocal()
	try:
		# Query for the device in the new session
		device_row = new_session.query(DeviceRow).filter_by(device_id="router-01").first()
		alert_rows = new_session.query(AlertRow).all()

		# After rollback, neither should exist
		assert device_row is None, "Device should not exist after rollback"
		assert len(alert_rows) == 0, "Alerts should not exist after rollback"
	finally:
		new_session.close()


def test_successful_commit_persists_changes(db_session_with_rollback_test):
	"""
	Verify that successful completion (no exception) persists both device and alert.
	"""
	session, SessionLocal, engine = db_session_with_rollback_test
	repository = SQLAlchemyDeviceRepository(session)
	service = DeviceService(repository)

	device_create = DeviceCreate(
		device_id="router-01",
		name="Main router",
		device_type="router",
		ip_address="192.168.1.10",
		status="online",
	)

	# Register device
	service.register(device_create)

	# Update status to offline (triggers alert creation)
	service.update_status("router-01", "offline")

	# Simulate successful request completion with commit
	session.commit()
	session.close()

	# Create a new session to verify changes persisted
	new_session = SessionLocal()
	try:
		# Query for the device
		device_row = new_session.query(DeviceRow).filter_by(device_id="router-01").first()
		alert_rows = new_session.query(AlertRow).all()

		# After commit, both should exist
		assert device_row is not None, "Device should exist after commit"
		assert device_row.status == "offline", "Device status should be updated"
		assert len(alert_rows) == 1, "One alert should exist"
		assert "went offline" in alert_rows[0].message
	finally:
		new_session.close()
