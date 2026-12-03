"""
Alert seeding script for Hands-On 7 analytics demonstration.

This script creates demo alerts for the analytics dashboard.
It is IDEMPOTENT - running it multiple times will not duplicate alerts.
"""

import sys
import os
from datetime import datetime, timedelta

# Add the project root to sys.path so we can import app modules
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.db.database import SessionLocal
from app.db.models import DeviceRow, AlertRow


def seed_demo_alerts():
    """Seed demo alerts for analytics demonstration."""
    session = SessionLocal()
    
    try:
        # Fetch existing devices
        devices = session.query(DeviceRow).all()
        
        if not devices:
            print("❌ No devices found. Please seed devices first using scripts/seed_devices.py")
            return False
        
        print(f"✓ Found {len(devices)} existing devices")
        
        # Define demo alerts - clearly marked with DEMO prefix
        demo_alerts_data = [
            {
                "device_id": devices[0].device_id,  # First device (usually RTR-001 or similar)
                "message": "[DEMO] High CPU usage on RTR-001",
                "timestamp": datetime.now() - timedelta(hours=2),
            },
            {
                "device_id": devices[0].device_id,
                "message": "[DEMO] Memory threshold exceeded on RTR-001",
                "timestamp": datetime.now() - timedelta(hours=1),
            },
            {
                "device_id": devices[1].device_id if len(devices) > 1 else devices[0].device_id,
                "message": "[DEMO] Port error detected",
                "timestamp": datetime.now() - timedelta(minutes=30),
            },
            {
                "device_id": devices[2].device_id if len(devices) > 2 else devices[0].device_id,
                "message": "[DEMO] Device unreachable",
                "timestamp": datetime.now() - timedelta(minutes=15),
            },
        ]
        
        # Count existing demo alerts
        existing_demo_count = session.query(AlertRow).filter(
            AlertRow.message.like("[DEMO]%")
        ).count()
        
        print(f"✓ Found {existing_demo_count} existing DEMO alerts")
        
        inserted_count = 0
        skipped_count = 0
        
        for alert_data in demo_alerts_data:
            # Check if this exact alert already exists (idempotency)
            existing = session.query(AlertRow).filter(
                AlertRow.device_id == alert_data["device_id"],
                AlertRow.message == alert_data["message"],
            ).first()
            
            if existing:
                skipped_count += 1
                print(f"  ⊘ Skipped duplicate: {alert_data['message']}")
            else:
                alert = AlertRow(
                    device_id=alert_data["device_id"],
                    message=alert_data["message"],
                    timestamp=alert_data["timestamp"],
                )
                session.add(alert)
                inserted_count += 1
                print(f"  ✓ Inserted: {alert_data['message']}")
        
        session.commit()
        
        print(f"\n✅ Seeding complete!")
        print(f"   Inserted: {inserted_count} new alerts")
        print(f"   Skipped: {skipped_count} duplicate alerts")
        print(f"   Total DEMO alerts: {existing_demo_count + inserted_count}")
        
        # Verify the alerts were created
        all_alerts = session.query(AlertRow).all()
        print(f"\n📊 Total alerts in database: {len(all_alerts)}")
        
        return True
        
    except Exception as e:
        print(f"❌ Error seeding alerts: {e}")
        session.rollback()
        return False
    finally:
        session.close()


if __name__ == "__main__":
    success = seed_demo_alerts()
    sys.exit(0 if success else 1)
