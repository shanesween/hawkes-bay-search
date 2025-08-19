"""Database management for property listings."""

import sqlite3
from datetime import datetime, timedelta
from typing import Dict, List

from hawkes_bay_monitor.core.models import Property


class DatabaseManager:
    """Manages SQLite database for storing property listings"""

    def __init__(self, db_path: str = "hawkes_bay_properties.db"):
        self.db_path = db_path
        self.init_database()

    def init_database(self) -> None:
        """Initialize the database with required tables"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS properties (
                id TEXT PRIMARY KEY,
                title TEXT NOT NULL,
                price TEXT,
                location TEXT,
                bedrooms INTEGER,
                bathrooms INTEGER,
                property_type TEXT,
                url TEXT NOT NULL,
                source TEXT NOT NULL,
                listing_date TEXT,
                description TEXT,
                first_seen TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """
        )

        conn.commit()
        conn.close()

    def property_exists(self, property_id: str) -> bool:
        """Check if property already exists in database"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        cursor.execute("SELECT 1 FROM properties WHERE id = ?", (property_id,))
        exists = cursor.fetchone() is not None
        conn.close()
        return exists

    def add_property(self, property_obj: Property) -> bool:
        """Add new property to database, return True if it's actually new"""
        if self.property_exists(property_obj.id):
            return False

        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cursor.execute(
            """
            INSERT INTO properties
            (id, title, price, location, bedrooms, bathrooms, property_type,
             url, source, listing_date, description)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
            (
                property_obj.id,
                property_obj.title,
                property_obj.price,
                property_obj.location,
                property_obj.bedrooms,
                property_obj.bathrooms,
                property_obj.property_type,
                property_obj.url,
                property_obj.source,
                property_obj.listing_date,
                property_obj.description,
            ),
        )

        conn.commit()
        conn.close()
        return True

    def get_recent_properties(self, hours: int = 24) -> List[Dict]:
        """Get properties added in the last N hours"""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()

        cutoff = datetime.now() - timedelta(hours=hours)
        cursor.execute(
            """
            SELECT * FROM properties
            WHERE first_seen > ?
            ORDER BY first_seen DESC
        """,
            (cutoff,),
        )

        columns = [desc[0] for desc in cursor.description]
        properties = [dict(zip(columns, row)) for row in cursor.fetchall()]
        conn.close()
        return properties
