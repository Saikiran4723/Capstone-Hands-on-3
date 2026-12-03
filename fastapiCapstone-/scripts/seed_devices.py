#!/usr/bin/env python3
"""
Idempotent device seeding script.

This script seeds the NetPulse database with 15 demo devices.
It identifies existing demo records by name (stable unique attribute),
skips them on repeated runs, and reports inserted/skipped counts.

Usage:
    python scripts/seed_devices.py

The script uses the existing database and session conventions,
respecting the SQLAlchemy ORM and transaction management.
"""

import sys
from pathlib import Path

# Add parent directory to path so we can import app modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.database import SessionLocal, engine
from app.db.models import Base, DeviceRow


# 15 demo devices dataset
DEMO_DEVICES = [
    {
        "device_id": "RTR-001",
        "name": "Core Router",
        "device_type": "router",
        "ip_address": "192.168.1.1",
        "status": "online",
    },
    {
        "device_id": "RTR-002",
        "name": "Edge Router",
        "device_type": "router",
        "ip_address": "192.168.2.1",
        "status": "online",
    },
    {
        "device_id": "SW-001",
        "name": "Main Switch",
        "device_type": "switch",
        "ip_address": "192.168.1.100",
        "status": "online",
    },
    {
        "device_id": "SW-002",
        "name": "Backup Switch",
        "device_type": "switch",
        "ip_address": "192.168.2.100",
        "status": "offline",
    },
    {
        "device_id": "SRV-001",
        "name": "Web Server 1",
        "device_type": "server",
        "ip_address": "192.168.1.10",
        "status": "online",
    },
    {
        "device_id": "SRV-002",
        "name": "Web Server 2",
        "device_type": "server",
        "ip_address": "192.168.1.11",
        "status": "online",
    },
    {
        "device_id": "SRV-003",
        "name": "DB Server",
        "device_type": "server",
        "ip_address": "192.168.1.20",
        "status": "online",
    },
    {
        "device_id": "RTR-003",
        "name": "Remote Router",
        "device_type": "router",
        "ip_address": "192.168.3.1",
        "status": "offline",
    },
    {
        "device_id": "SW-003",
        "name": "Floor 3 Switch",
        "device_type": "switch",
        "ip_address": "192.168.3.100",
        "status": "online",
    },
    {
        "device_id": "SRV-004",
        "name": "Cache Server",
        "device_type": "server",
        "ip_address": "192.168.1.30",
        "status": "offline",
    },
    {
        "device_id": "RTR-004",
        "name": "Backup Router",
        "device_type": "router",
        "ip_address": "192.168.4.1",
        "status": "online",
    },
    {
        "device_id": "SW-004",
        "name": "Lab Switch",
        "device_type": "switch",
        "ip_address": "192.168.4.100",
        "status": "online",
    },
    {
        "device_id": "SRV-005",
        "name": "Monitoring Server",
        "device_type": "server",
        "ip_address": "192.168.1.40",
        "status": "online",
    },
    {
        "device_id": "RTR-005",
        "name": "DMZ Router",
        "device_type": "router",
        "ip_address": "192.168.5.1",
        "status": "offline",
    },
    {
        "device_id": "SW-005",
        "name": "Wireless Switch",
        "device_type": "switch",
        "ip_address": "192.168.5.100",
        "status": "online",
    },
]


def device_exists(session: Session, device_name: str) -> bool:
    """Check if a device with the given name already exists."""
    stmt = select(DeviceRow).where(DeviceRow.name == device_name)
    return session.execute(stmt).scalar_one_or_none() is not None


def seed_devices() -> tuple[int, int]:
    """
    Seed the database with demo devices.
    
    Returns:
        Tuple of (inserted_count, skipped_count)
    """
    # Ensure tables are created
    Base.metadata.create_all(bind=engine)
    
    session = SessionLocal()
    inserted = 0
    skipped = 0
    
    try:
        for device in DEMO_DEVICES:
            # Check if device with this name already exists (idempotent)
            if device_exists(session, device["name"]):
                print(f"  ⊘ Skipped: {device['name']}")
                skipped += 1
            else:
                # Create and add the device
                device_row = DeviceRow(
                    device_id=device["device_id"],
                    name=device["name"],
                    device_type=device["device_type"],
                    ip_address=device["ip_address"],
                    status=device["status"],
                )
                session.add(device_row)
                print(f"  ✓ Inserted: {device['name']}")
                inserted += 1
        
        # Commit all changes
        session.commit()
        print(f"\n✅ Seeding complete: {inserted} inserted, {skipped} skipped")
        return inserted, skipped
        
    except Exception as e:
        session.rollback()
        print(f"\n❌ Error during seeding: {e}", file=sys.stderr)
        raise
    finally:
        session.close()


if __name__ == "__main__":
    print("🌱 NetPulse Device Seeding Script")
    print("=" * 50)
    print(f"Seeding database with {len(DEMO_DEVICES)} demo devices...\n")
    
    try:
        inserted, skipped = seed_devices()
        print(f"\nSummary:")
        print(f"  Total devices defined: {len(DEMO_DEVICES)}")
        print(f"  Inserted: {inserted}")
        print(f"  Skipped (already exist): {skipped}")
        
        # Non-zero exit only if all were skipped (might indicate a problem)
        # or if there were actual inserts
        sys.exit(0)
    except Exception as e:
        print(f"Failed to seed database", file=sys.stderr)
        sys.exit(1)
