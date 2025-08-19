"""Base scraper class for property websites."""

import hashlib
from typing import List

import requests

from hawkes_bay_monitor.core.models import Property


class PropertyScraper:
    """Base class for property website scrapers"""

    def __init__(self) -> None:
        self.session = requests.Session()
        self.session.headers.update(
            {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
            }
        )

    def generate_property_id(self, url: str, title: str) -> str:
        """Generate unique ID for property"""
        return hashlib.md5(f"{url}_{title}".encode()).hexdigest()[:12]

    def scrape_properties(self) -> List[Property]:
        """Override this method in subclasses"""
        raise NotImplementedError
