"""Tests for database management."""

import os
import sqlite3
import tempfile
from typing import Generator

import pytest

from hawkes_bay_monitor.core.models import Property
from hawkes_bay_monitor.database.manager import DatabaseManager


@pytest.fixture  # type: ignore
def temp_db() -> Generator[str, None, None]:
    """Create a temporary database for testing."""
    with tempfile.NamedTemporaryFile(suffix=".db", delete=False) as f:
        db_path = f.name

    yield db_path

    # Clean up
    if os.path.exists(db_path):
        os.unlink(db_path)


@pytest.fixture  # type: ignore
def db_manager(temp_db: str) -> DatabaseManager:
    """Create a DatabaseManager instance with temporary database."""
    return DatabaseManager(temp_db)


@pytest.fixture  # type: ignore
def sample_property() -> Property:
    """Create a sample Property for testing."""
    return Property(
        id="test123",
        title="Test Property",
        price="$500,000",
        location="Napier",
        bedrooms=3,
        bathrooms=2,
        property_type="House",
        url="https://example.com/property/123",
        source="TradeMe",
        listing_date="2023-01-01",
        description="A nice test property",
    )


def test_database_initialization(db_manager: DatabaseManager, temp_db: str) -> None:
    """Test database initialization creates the properties table."""
    # Check that the table exists
    conn = sqlite3.connect(temp_db)
    cursor = conn.cursor()
    cursor.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='properties'"
    )
    result = cursor.fetchone()
    conn.close()

    assert result is not None
    assert result[0] == "properties"


def test_add_property(db_manager: DatabaseManager, sample_property: Property) -> None:
    """Test adding a new property."""
    result = db_manager.add_property(sample_property)
    assert result is True  # Should be new

    # Check that property exists
    assert db_manager.property_exists(sample_property.id) is True


def test_add_duplicate_property(
    db_manager: DatabaseManager, sample_property: Property
) -> None:
    """Test adding a duplicate property."""
    # Add property first time
    result1 = db_manager.add_property(sample_property)
    assert result1 is True

    # Add same property again
    result2 = db_manager.add_property(sample_property)
    assert result2 is False  # Should not be added again


def test_property_exists(
    db_manager: DatabaseManager, sample_property: Property
) -> None:
    """Test checking if property exists."""
    # Initially should not exist
    assert db_manager.property_exists(sample_property.id) is False

    # Add property
    db_manager.add_property(sample_property)

    # Should now exist
    assert db_manager.property_exists(sample_property.id) is True

    # Different property should not exist
    assert db_manager.property_exists("nonexistent") is False


def test_get_recent_properties(db_manager: DatabaseManager, temp_db: str) -> None:
    """Test getting recent properties."""
    # Add some test properties with different timestamps
    properties = []
    for i in range(3):
        prop = Property(
            id=f"test{i}",
            title=f"Property {i}",
            price="$500,000",
            location="Napier",
            bedrooms=3,
            bathrooms=2,
            property_type="House",
            url="https://example.com/property/" + str(i),
            source="TradeMe",
            listing_date="2023-01-01",
        )
        properties.append(prop)
        db_manager.add_property(prop)

    # Get recent properties (last 24 hours)
    recent = db_manager.get_recent_properties(24)
    assert len(recent) == 3

    # Check that properties are returned in descending order of first_seen
    for i in range(len(recent) - 1):
        assert recent[i]["first_seen"] >= recent[i + 1]["first_seen"]


def test_get_recent_properties_empty(db_manager: DatabaseManager) -> None:
    """Test getting recent properties when none exist."""
    recent = db_manager.get_recent_properties(24)
    assert len(recent) == 0


def test_property_data_integrity(db_manager: DatabaseManager, temp_db: str) -> None:
    """Test that property data is stored and retrieved correctly."""
    prop = Property(
        id="integrity_test",
        title="Integrity Test Property",
        price="$750,000",
        location="Havelock North",
        bedrooms=4,
        bathrooms=3,
        property_type="Villa",
        url="https://example.com/property/integrity",
        source="RealEstate",
        listing_date="2023-06-15",
        description="Beautiful villa with garden",
    )

    db_manager.add_property(prop)

    # Query the database directly to check stored data
    conn = sqlite3.connect(temp_db)
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM properties WHERE id = ?", (prop.id,))
    row = cursor.fetchone()
    conn.close()

    assert row is not None
    # The exact order depends on the CREATE TABLE statement
    # Check key fields (assuming they're in the order from the CREATE TABLE)
    assert row[0] == prop.id  # id
    assert row[1] == prop.title  # title
    assert row[2] == prop.price  # price
    assert row[3] == prop.location  # location
    assert row[4] == prop.bedrooms  # bedrooms
    assert row[5] == prop.bathrooms  # bathrooms
    assert row[6] == prop.property_type  # property_type
    assert row[7] == prop.url  # url
    assert row[8] == prop.source  # source
    assert row[9] == prop.listing_date  # listing_date
    assert row[10] == prop.description  # description
