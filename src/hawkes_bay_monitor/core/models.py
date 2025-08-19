"""Data models for the property monitoring system."""

from dataclasses import dataclass
from typing import Dict, Optional


@dataclass
class Property:
    """Property listing data structure"""

    id: str
    title: str
    price: str
    location: str
    bedrooms: Optional[int]
    bathrooms: Optional[int]
    property_type: str
    url: str
    source: str
    listing_date: str
    description: str = ""

    def to_dict(self) -> Dict:
        return {
            "id": self.id,
            "title": self.title,
            "price": self.price,
            "location": self.location,
            "bedrooms": self.bedrooms,
            "bathrooms": self.bathrooms,
            "property_type": self.property_type,
            "url": self.url,
            "source": self.source,
            "listing_date": self.listing_date,
            "description": self.description,
        }
