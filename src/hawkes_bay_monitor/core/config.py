"""Configuration management with environment variables and validation."""

import json
import os
from dataclasses import dataclass
from typing import Any, Dict

from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()


@dataclass
class EmailConfig:
    enabled: bool = False
    smtp_server: str = "smtp.gmail.com"
    smtp_port: int = 587
    username: str = ""
    password: str = ""
    to_email: str = ""

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "EmailConfig":
        return cls(
            enabled=data.get("enabled", False),
            smtp_server=data.get("smtp_server", "smtp.gmail.com"),
            smtp_port=data.get("smtp_port", 587),
            username=data.get("username", ""),
            password=data.get("password", ""),
            to_email=data.get("to_email", ""),
        )


@dataclass
class WebhookConfig:
    enabled: bool = False
    url: str = ""

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "WebhookConfig":
        return cls(enabled=data.get("enabled", False), url=data.get("url", ""))


@dataclass
class NotificationConfig:
    email: EmailConfig
    webhook: WebhookConfig

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "NotificationConfig":
        return cls(
            email=EmailConfig.from_dict(data.get("email", {})),
            webhook=WebhookConfig.from_dict(data.get("webhook", {})),
        )


@dataclass
class MonitoringConfig:
    interval_minutes: int = 30
    max_retries: int = 3
    db_path: str = "hawkes_bay_properties.db"

    @classmethod
    def from_dict(cls, data: Dict[str, Any]) -> "MonitoringConfig":
        return cls(
            interval_minutes=data.get("interval_minutes", 30),
            max_retries=data.get("max_retries", 3),
            db_path=data.get("db_path", "hawkes_bay_properties.db"),
        )


@dataclass
class AppConfig:
    notifications: NotificationConfig
    monitoring: MonitoringConfig

    @classmethod
    def load(cls, config_path: str = "config.json") -> "AppConfig":
        """Load configuration from file and environment variables"""
        # Default configuration
        default_config = {
            "notifications": {
                "email": {
                    "enabled": False,
                    "smtp_server": "smtp.gmail.com",
                    "smtp_port": 587,
                    "username": "",
                    "password": "",
                    "to_email": "",
                },
                "webhook": {"enabled": False, "url": ""},
            },
            "monitoring": {
                "interval_minutes": 30,
                "max_retries": 3,
                "db_path": "hawkes_bay_properties.db",
            },
        }

        # Load from file if it exists
        config_data = default_config.copy()
        try:
            with open(config_path, "r") as f:
                file_config = json.load(f)
                cls._merge_dict(config_data, file_config)
        except FileNotFoundError:
            # Create default config file
            with open(config_path, "w") as f:
                json.dump(default_config, f, indent=2)

        # Override with environment variables
        cls._load_env_overrides(config_data)

        return cls(
            notifications=NotificationConfig.from_dict(config_data["notifications"]),  # type: ignore
            monitoring=MonitoringConfig.from_dict(config_data["monitoring"]),  # type: ignore
        )

    @staticmethod
    def _merge_dict(base: Dict, update: Dict) -> None:
        """Deep merge update dict into base dict"""
        for key, value in update.items():
            if key in base and isinstance(base[key], dict) and isinstance(value, dict):
                AppConfig._merge_dict(base[key], value)
            else:
                base[key] = value

    @staticmethod
    def _load_env_overrides(config: Dict) -> None:
        """Load configuration overrides from environment variables"""
        AppConfig._load_email_env_overrides(config)
        AppConfig._load_webhook_env_overrides(config)
        AppConfig._load_monitoring_env_overrides(config)

    @staticmethod
    def _load_email_env_overrides(config: Dict) -> None:
        """Load email configuration overrides from environment variables"""
        email_enabled = os.getenv("EMAIL_ENABLED")
        if email_enabled:
            config["notifications"]["email"]["enabled"] = (
                email_enabled.lower() == "true"
            )
        if os.getenv("EMAIL_SMTP_SERVER"):
            config["notifications"]["email"]["smtp_server"] = os.getenv(
                "EMAIL_SMTP_SERVER"
            )
        smtp_port = os.getenv("EMAIL_SMTP_PORT")
        if smtp_port:
            config["notifications"]["email"]["smtp_port"] = int(smtp_port)
        if os.getenv("EMAIL_USERNAME"):
            config["notifications"]["email"]["username"] = os.getenv("EMAIL_USERNAME")
        if os.getenv("EMAIL_PASSWORD"):
            config["notifications"]["email"]["password"] = os.getenv("EMAIL_PASSWORD")
        if os.getenv("EMAIL_TO"):
            config["notifications"]["email"]["to_email"] = os.getenv("EMAIL_TO")

    @staticmethod
    def _load_webhook_env_overrides(config: Dict) -> None:
        """Load webhook configuration overrides from environment variables"""
        webhook_enabled = os.getenv("WEBHOOK_ENABLED")
        if webhook_enabled:
            config["notifications"]["webhook"]["enabled"] = (
                webhook_enabled.lower() == "true"
            )
        if os.getenv("WEBHOOK_URL"):
            config["notifications"]["webhook"]["url"] = os.getenv("WEBHOOK_URL")

    @staticmethod
    def _load_monitoring_env_overrides(config: Dict) -> None:
        """Load monitoring configuration overrides from environment variables"""
        interval_minutes = os.getenv("MONITOR_INTERVAL_MINUTES")
        if interval_minutes:
            config["monitoring"]["interval_minutes"] = int(interval_minutes)
        if os.getenv("DB_PATH"):
            config["monitoring"]["db_path"] = os.getenv("DB_PATH")

    def to_dict(self) -> Dict[str, Any]:
        """Convert configuration to dictionary for backward compatibility"""
        return {
            "notifications": {
                "email": {
                    "enabled": self.notifications.email.enabled,
                    "smtp_server": self.notifications.email.smtp_server,
                    "smtp_port": self.notifications.email.smtp_port,
                    "username": self.notifications.email.username,
                    "password": self.notifications.email.password,
                    "to_email": self.notifications.email.to_email,
                },
                "webhook": {
                    "enabled": self.notifications.webhook.enabled,
                    "url": self.notifications.webhook.url,
                },
            },
            "monitoring": {
                "interval_minutes": self.monitoring.interval_minutes,
                "max_retries": self.monitoring.max_retries,
                "db_path": self.monitoring.db_path,
            },
        }
