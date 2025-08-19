"""Main property monitoring application."""

import logging
import time

from hawkes_bay_monitor.core.config import AppConfig
from hawkes_bay_monitor.database.manager import DatabaseManager
from hawkes_bay_monitor.notifications.manager import NotificationManager
from hawkes_bay_monitor.scrapers.trademe import TradeMeScraper

logger = logging.getLogger(__name__)


class PropertyMonitor:
    """Main property monitoring class"""

    def __init__(self, config_path: str = "config.json"):
        self.config = AppConfig.load(config_path)
        self.db = DatabaseManager(self.config.monitoring.db_path)
        self.scrapers = [
            TradeMeScraper(),
            # RealEstateScraper(),  # Enable when implemented
        ]
        self.notifications = NotificationManager(
            self.config.to_dict().get("notifications", {})
        )

    def run_single_check(self) -> None:
        """Run a single check for new properties"""
        logger.info("Starting property check...")
        new_properties = []

        for scraper in self.scrapers:
            try:
                properties = scraper.scrape_properties()
                logger.info(
                    f"Found {len(properties)} properties from {scraper.__class__.__name__}"
                )

                for prop in properties:
                    if self.db.add_property(prop):
                        new_properties.append(prop.to_dict())
                        logger.info(f"New property found: {prop.title} - {prop.price}")

            except Exception as e:
                logger.error(f"Error with scraper {scraper.__class__.__name__}: {e}")

        if new_properties:
            logger.info(f"Total new properties found: {len(new_properties)}")
            self.notifications.send_email_notification(new_properties)
            self.notifications.send_webhook_notification(new_properties)
        else:
            logger.info("No new properties found")

    def run_continuous(self) -> None:
        """Run continuous monitoring"""
        interval_minutes = self.config.monitoring.interval_minutes
        logger.info(
            f"Starting continuous monitoring (checking every {interval_minutes} minutes)"
        )

        while True:
            try:
                self.run_single_check()
            except KeyboardInterrupt:
                logger.info("Monitoring stopped by user")
                break
            except Exception as e:
                logger.error(f"Unexpected error during monitoring: {e}")

            logger.info(f"Sleeping for {interval_minutes} minutes...")
            time.sleep(interval_minutes * 60)
