"""Notification management for new property listings."""

import logging
import smtplib
from email.mime.multipart import MIMEMultipart
from email.mime.text import MIMEText
from typing import Dict, List

import requests

logger = logging.getLogger(__name__)


class NotificationManager:
    """Manages notifications for new property listings"""

    def __init__(self, config: Dict):
        self.email_config = config.get("email", {})
        self.webhook_config = config.get("webhook", {})

    def send_email_notification(self, properties: List[Dict]) -> None:
        """Send email notification for new properties"""
        if not self.email_config.get("enabled", False):
            return

        try:
            smtp_server = self.email_config["smtp_server"]
            smtp_port = self.email_config["smtp_port"]
            username = self.email_config["username"]
            password = self.email_config["password"]
            to_email = self.email_config["to_email"]

            msg = MIMEMultipart()
            msg["From"] = username
            msg["To"] = to_email
            msg[
                "Subject"
            ] = f"New Hawke's Bay Properties Found ({len(properties)} listings)"

            # Create email body
            body = "New property listings found in Hawke's Bay:\n\n"
            for prop in properties:
                body += f"Title: {prop['title']}\n"
                body += f"Price: {prop['price']}\n"
                body += f"Location: {prop['location']}\n"
                body += f"URL: {prop['url']}\n"
                body += f"Source: {prop['source']}\n"
                body += "-" * 50 + "\n\n"

            msg.attach(MIMEText(body, "plain"))

            server = smtplib.SMTP(smtp_server, smtp_port)
            server.starttls()
            server.login(username, password)
            server.send_message(msg)
            server.quit()

            logger.info(f"Email notification sent for {len(properties)} new properties")

        except Exception as e:
            logger.error(f"Failed to send email notification: {e}")

    def send_webhook_notification(self, properties: List[Dict]) -> None:
        """Send webhook notification for new properties"""
        if not self.webhook_config.get("enabled", False):
            return

        try:
            webhook_url = self.webhook_config["url"]
            payload = {
                "text": f"🏠 Found {len(properties)} new properties in Hawke's Bay!",
                "properties": properties,
            }

            response = requests.post(webhook_url, json=payload, timeout=30)
            response.raise_for_status()

            logger.info(
                f"Webhook notification sent for {len(properties)} new properties"
            )

        except Exception as e:
            logger.error(f"Failed to send webhook notification: {e}")
