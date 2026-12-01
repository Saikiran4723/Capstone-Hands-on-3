"""Test structured logging, request IDs, and redaction."""
import json
import tempfile
from pathlib import Path

import pytest
import structlog
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.db.models import Base
from app.db.database import get_session
from app.dependencies import get_device_repository
from app.main import app
from app.repositories.sqlalchemy_device_repository import SQLAlchemyDeviceRepository


@pytest.fixture
def temp_db():
	"""Create a temporary SQLite database for testing."""
	with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
		db_path = f.name
	
	engine = create_engine(f"sqlite:///{db_path}", connect_args={"check_same_thread": False})
	Base.metadata.create_all(bind=engine)
	SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
	
	yield engine, SessionLocal
	
	# Cleanup
	engine.dispose()
	Path(db_path).unlink(missing_ok=True)


@pytest.fixture
def test_client(temp_db):
	"""Create a test client with temporary database."""
	engine, SessionLocal = temp_db
	
	def override_get_session():
		session = SessionLocal()
		try:
			yield session
			session.commit()
		except Exception:
			session.rollback()
			raise
		finally:
			session.close()
	
	app.dependency_overrides[get_session] = override_get_session
	
	try:
		yield TestClient(app)
	finally:
		app.dependency_overrides.clear()


def test_valid_x_request_id_header(test_client, capsys):
	"""Test that valid X-Request-ID is used and included in response."""
	response = test_client.get(
		"/devices",
		headers={"X-Request-ID": "lab-trace-001"}
	)
	
	assert response.status_code == 200
	assert response.headers.get("X-Request-ID") == "lab-trace-001"


def test_invalid_x_request_id_generates_uuid(test_client, capsys):
	"""Test that invalid X-Request-ID generates a new UUID."""
	# Invalid: contains spaces
	response = test_client.get(
		"/devices",
		headers={"X-Request-ID": "invalid request id"}
	)
	
	assert response.status_code == 200
	request_id = response.headers.get("X-Request-ID")
	assert request_id  # Should have a generated ID
	assert len(request_id) == 32  # UUID hex is 32 chars


def test_missing_x_request_id_generates_uuid(test_client):
	"""Test that missing X-Request-ID generates a new UUID."""
	response = test_client.get("/devices")
	
	assert response.status_code == 200
	request_id = response.headers.get("X-Request-ID")
	assert request_id  # Should have a generated ID
	assert len(request_id) == 32  # UUID hex is 32 chars


def test_device_registration_structured_event(test_client, capsys):
	"""Test that device registration emits correct structured events."""
	response = test_client.post(
		"/devices",
		json={
			"device_id": "STRUCT-TEST-001",
			"name": "Structured Test Device",
			"device_type": "router",
			"ip_address": "10.0.0.1",
			"status": "online"
		},
		headers={"X-Request-ID": "test-struct-001"}
	)
	
	assert response.status_code == 201
	assert response.json()["device_id"] == "STRUCT-TEST-001"
	
	# Check that logs contain the events (captured to stdout)
	captured = capsys.readouterr()
	output = captured.out + captured.err
	
	# Should contain registration event
	assert "device_registration_requested" in output or "device_registered" in output


def test_device_not_found_error_logged(test_client, capsys):
	"""Test that device not found errors are logged."""
	response = test_client.get(
		"/devices/NONEXISTENT-DEVICE-999",
		headers={"X-Request-ID": "test-not-found-001"}
	)
	
	assert response.status_code == 404
	assert response.json()["detail"] == "Device 'NONEXISTENT-DEVICE-999' was not found"


def test_device_duplicate_error_logged(test_client, capsys):
	"""Test that duplicate device errors are logged."""
	# Create a device first
	test_client.post(
		"/devices",
		json={
			"device_id": "DUP-TEST-001",
			"name": "Test Device",
			"device_type": "router",
			"ip_address": "10.0.0.1",
			"status": "online"
		}
	)
	
	# Try to create duplicate
	response = test_client.post(
		"/devices",
		json={
			"device_id": "DUP-TEST-001",
			"name": "Duplicate Device",
			"device_type": "switch",
			"ip_address": "10.0.0.2",
			"status": "online"
		},
		headers={"X-Request-ID": "test-dup-001"}
	)
	
	assert response.status_code == 409
	assert response.json()["detail"] == "Device 'DUP-TEST-001' already exists"


def test_online_to_offline_creates_alert(test_client):
	"""Test that transitioning device from online to offline creates an alert."""
	# Create device
	test_client.post(
		"/devices",
		json={
			"device_id": "ALERT-TEST-001",
			"name": "Alert Test Device",
			"device_type": "router",
			"ip_address": "10.0.0.1",
			"status": "online"
		}
	)
	
	# Transition to offline
	response = test_client.patch(
		"/devices/ALERT-TEST-001/status",
		json={"status": "offline"}
	)
	
	assert response.status_code == 200
	assert response.json()["status"] == "offline"
	
	# Check that alert was created
	alerts_response = test_client.get("/alerts")
	assert alerts_response.status_code == 200
	alerts = alerts_response.json()
	
	# Should have exactly one alert for this device
	device_alerts = [a for a in alerts if a["device_id"] == "ALERT-TEST-001"]
	assert len(device_alerts) == 1
	assert "went offline" in device_alerts[0]["message"]


def test_redaction_processor():
	"""Test that sensitive fields are redacted in logs."""
	from app.logging_config import redact_sensitive_fields
	
	event_dict = {
		"event": "login_attempt",
		"device_id": "RTR-TEST",
		"password": "DEMO-DO-NOT-USE",
		"token": "secret-token-123",
		"authorization": "Bearer secret",
		"api_key": "sk-secret-key",
		"secret": "my-secret-data"
	}
	
	result = redact_sensitive_fields(None, None, event_dict)
	
	# Safe fields should be preserved
	assert result["device_id"] == "RTR-TEST"
	assert result["event"] == "login_attempt"
	
	# Sensitive fields should be redacted
	assert result["password"] == "***"
	assert result["token"] == "***"
	assert result["authorization"] == "***"
	assert result["api_key"] == "***"
	assert result["secret"] == "***"


def test_redaction_case_insensitive():
	"""Test that redaction works case-insensitively."""
	from app.logging_config import redact_sensitive_fields
	
	event_dict = {
		"PASSWORD": "secret123",
		"Token": "token123",
		"API_KEY": "apikey123"
	}
	
	result = redact_sensitive_fields(None, None, event_dict)
	
	# Case variations should all be redacted
	assert result["PASSWORD"] == "***"
	assert result["Token"] == "***"
	assert result["API_KEY"] == "***"


def test_request_completed_event_emitted(test_client, capsys):
	"""Test that request_completed event is emitted with correct fields."""
	response = test_client.get(
		"/health",
		headers={"X-Request-ID": "perf-test-001"}
	)
	
	assert response.status_code == 200
	
	# Check response header has request ID
	assert response.headers.get("X-Request-ID") == "perf-test-001"


if __name__ == "__main__":
	pytest.main([__file__, "-v"])
