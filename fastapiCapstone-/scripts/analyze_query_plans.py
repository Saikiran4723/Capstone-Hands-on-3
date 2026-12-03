"""
Analyze SQLite query plans for analytics queries.

This script uses EXPLAIN QUERY PLAN to inspect how SQLite executes
the complex queries in the analytics repository.
"""

import sys
import os

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import text
from app.db.database import SessionLocal


def print_query_plan(title, query_str):
    """Execute EXPLAIN QUERY PLAN and print results."""
    print(f"\n{'='*70}")
    print(f"QUERY: {title}")
    print(f"{'='*70}")
    
    session = SessionLocal()
    try:
        result = session.execute(text(f"EXPLAIN QUERY PLAN {query_str}"))
        for row in result:
            print(row[0])
    finally:
        session.close()


def main():
    """Analyze key query plans."""
    
    # Query 1: Device counts by type and status (GROUP BY)
    print_query_plan(
        "GROUP BY type and status",
        """
        SELECT device_type, status, COUNT(*) as count
        FROM devices
        GROUP BY device_type, status
        ORDER BY device_type, status
        """
    )
    
    # Query 2: Alert counts per device (GROUP BY with JOIN)
    print_query_plan(
        "Alert counts per device (GROUP BY + JOIN)",
        """
        SELECT a.device_id, COUNT(*) as alert_count
        FROM alerts a
        INNER JOIN devices d ON a.device_id = d.device_id
        GROUP BY a.device_id
        ORDER BY a.device_id
        """
    )
    
    # Query 3: Repeated alert devices (GROUP BY + HAVING + JOIN)
    print_query_plan(
        "Repeated alert devices (GROUP BY + HAVING + JOIN)",
        """
        SELECT d.device_id, d.name, d.device_type, d.status, COUNT(a.id) as alert_count
        FROM alerts a
        INNER JOIN devices d ON a.device_id = d.device_id
        GROUP BY a.device_id, d.device_id, d.name, d.device_type, d.status
        HAVING COUNT(a.id) > 1
        ORDER BY alert_count DESC, d.device_id
        """
    )
    
    # Query 4: Latest alerts (ORDER BY DESC + LIMIT + JOIN)
    print_query_plan(
        "Latest alerts (ORDER BY DESC + LIMIT + JOIN)",
        """
        SELECT a.id, a.device_id, d.name, d.device_type, d.status, a.message, a.timestamp
        FROM alerts a
        INNER JOIN devices d ON a.device_id = d.device_id
        ORDER BY a.timestamp DESC
        LIMIT 10
        """
    )
    
    # Query 5: Device summary (COUNT aggregate)
    print_query_plan(
        "Device summary (COUNT aggregate)",
        """
        SELECT
            COUNT(CASE WHEN status = 'online' THEN 1 END) as online,
            COUNT(CASE WHEN status = 'offline' THEN 1 END) as offline,
            COUNT(*) as total
        FROM devices
        """
    )
    
    # Query 6: Alert summary (COUNT aggregate)
    print_query_plan(
        "Alert summary (COUNT aggregate)",
        """
        SELECT COUNT(*) as total_alerts
        FROM alerts
        """
    )
    
    print(f"\n{'='*70}")
    print("Query plan analysis complete.")
    print(f"{'='*70}\n")


if __name__ == "__main__":
    main()
