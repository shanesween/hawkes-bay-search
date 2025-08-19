"""Tests for the Property model."""

from hawkes_bay_monitor.core.models import Property


def test_property_creation() -> None:
    """Test creating a Property instance."""
    prop = Property(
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
        description="A nice property",
    )

    assert prop.id == "test123"
    assert prop.title == "Test Property"
    assert prop.price == "$500,000"
    assert prop.location == "Napier"
    assert prop.bedrooms == 3
    assert prop.bathrooms == 2
    assert prop.property_type == "House"
    assert prop.url == "https://example.com/property/123"
    assert prop.source == "TradeMe"
    assert prop.listing_date == "2023-01-01"
    assert prop.description == "A nice property"


def test_property_to_dict() -> None:
    """Test converting Property to dictionary."""
    prop = Property(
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
        description="A nice property",
    )

    expected_dict = {
        "id": "test123",
        "title": "Test Property",
        "price": "$500,000",
        "location": "Napier",
        "bedrooms": 3,
        "bathrooms": 2,
        "property_type": "House",
        "url": "https://example.com/property/123",
        "source": "TradeMe",
        "listing_date": "2023-01-01",
        "description": "A nice property",
    }

    assert prop.to_dict() == expected_dict


def test_property_with_none_values() -> None:
    """Test Property with None values for optional fields."""
    prop = Property(
        id="test456",
        title="Another Property",
        price="Price on application",
        location="Hastings",
        bedrooms=None,
        bathrooms=None,
        property_type="Apartment",
        url="https://example.com/property/456",
        source="RealEstate",
        listing_date="2023-01-02",
    )

    assert prop.bedrooms is None
    assert prop.bathrooms is None
    assert prop.description == ""

    prop_dict = prop.to_dict()
    assert prop_dict["bedrooms"] is None
    assert prop_dict["bathrooms"] is None
    assert prop_dict["description"] == ""
