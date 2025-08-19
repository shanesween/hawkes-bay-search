"""TradeMe property scraper for Hawke's Bay region."""

import logging
import time
from datetime import datetime
from typing import List, Optional, Tuple
from urllib.parse import urljoin

from bs4 import BeautifulSoup

from hawkes_bay_monitor.core.models import Property
from hawkes_bay_monitor.scrapers.base import PropertyScraper

logger = logging.getLogger(__name__)


class TradeMeScraper(PropertyScraper):
    """Scraper for TradeMe property listings in Hawke's Bay"""

    def __init__(self) -> None:
        super().__init__()
        self.base_url = "https://www.trademe.co.nz"
        # Hawke's Bay region districts
        self.search_urls = [
            "/a/property/residential/sale/hawkes-bay",
            "/a/property/residential/sale/napier",
            "/a/property/residential/sale/hastings",
            "/a/property/residential/sale/havelock-north",
        ]

    def scrape_properties(self) -> List[Property]:
        """Scrape TradeMe for Hawke's Bay properties"""
        properties = []

        for search_path in self.search_urls:
            try:
                url = f"{self.base_url}{search_path}"
                response = self.session.get(url, timeout=30)
                response.raise_for_status()

                soup = BeautifulSoup(response.content, "html.parser")
                property_cards = soup.find_all("div", class_="tm-property-search-card")

                for card in property_cards:
                    try:
                        property_obj = self._parse_trademe_card(card)
                        if property_obj:
                            properties.append(property_obj)
                    except Exception as e:
                        logger.warning(f"Error parsing TradeMe card: {e}")
                        continue

                time.sleep(2)  # Be respectful to the server

            except Exception as e:
                logger.error(f"Error scraping TradeMe {search_path}: {e}")
                continue

        return properties

    def _parse_trademe_card(self, card: BeautifulSoup) -> Optional[Property]:
        """Parse individual TradeMe property card"""
        try:
            title, property_url = self._extract_title_and_url(card)
            if not title or not property_url:
                return None

            price = self._extract_price(card)
            location = self._extract_location(card)
            bedrooms, bathrooms = self._extract_room_details(card)

            property_id = self.generate_property_id(property_url, title)

            return Property(
                id=property_id,
                title=title,
                price=price,
                location=location,
                bedrooms=bedrooms,
                bathrooms=bathrooms,
                property_type="House",  # Default, could be enhanced
                url=property_url,
                source="TradeMe",
                listing_date=datetime.now().strftime("%Y-%m-%d"),
                description="",
            )

        except Exception as e:
            logger.warning(f"Error parsing TradeMe property: {e}")
            return None

    def _extract_title_and_url(
        self, card: BeautifulSoup
    ) -> Tuple[Optional[str], Optional[str]]:
        """Extract title and URL from property card"""
        title_elem = card.find("h3") or card.find(
            "a", class_="tm-property-search-card__link"
        )
        if not title_elem:
            return None, None

        title = str(title_elem.get_text(strip=True))

        link_elem = card.find("a", class_="tm-property-search-card__link")
        if not link_elem:
            return None, None
        property_url = urljoin(self.base_url, link_elem.get("href", ""))

        return title, property_url

    def _extract_price(self, card: BeautifulSoup) -> str:
        """Extract price from property card"""
        price_elem = card.find("div", class_="tm-property-search-card__price")
        if price_elem:
            return str(price_elem.get_text(strip=True))
        return "Price on application"

    def _extract_location(self, card: BeautifulSoup) -> str:
        """Extract location from property card"""
        location_elem = card.find("div", class_="tm-property-search-card__location")
        if location_elem:
            return str(location_elem.get_text(strip=True))
        return "Hawke's Bay"

    def _extract_room_details(
        self, card: BeautifulSoup
    ) -> Tuple[Optional[int], Optional[int]]:
        """Extract bedroom and bathroom counts from property card"""
        details_elem = card.find("div", class_="tm-property-search-card__attributes")
        bedrooms, bathrooms = None, None

        if details_elem:
            details_text = str(details_elem.get_text())
            bedrooms = self._extract_room_count(details_text, "bed")
            bathrooms = self._extract_room_count(details_text, "bath")

        return bedrooms, bathrooms

    def _extract_room_count(self, details_text: str, room_type: str) -> Optional[int]:
        """Extract room count for a specific room type"""
        if room_type in details_text.lower():
            try:
                return int(
                    "".join(filter(str.isdigit, details_text.split(room_type)[0][-3:]))
                )
            except (ValueError, TypeError):
                pass
        return None
