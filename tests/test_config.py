"""Tests for configuration management."""

import json
import os
import tempfile
from unittest.mock import patch

from hawkes_bay_monitor.core.config import (
    AppConfig,
    EmailConfig,
    MonitoringConfig,
    WebhookConfig,
)


def test_email_config_creation() -> None:
    """Test creating EmailConfig."""
    config = EmailConfig(
        enabled=True,
        smtp_server="smtp.test.com",
        smtp_port=587,
        username="test@test.com",
        password="password",
        to_email="recipient@test.com",
    )

    assert config.enabled is True
    assert config.smtp_server == "smtp.test.com"
    assert config.smtp_port == 587
    assert config.username == "test@test.com"
    assert config.password == "password"
    assert config.to_email == "recipient@test.com"


def test_email_config_from_dict() -> None:
    """Test creating EmailConfig from dictionary."""
    data = {
        "enabled": True,
        "smtp_server": "smtp.custom.com",
        "smtp_port": 465,
        "username": "user@custom.com",
        "password": "secret",
        "to_email": "dest@custom.com",
    }

    config = EmailConfig.from_dict(data)
    assert config.enabled is True
    assert config.smtp_server == "smtp.custom.com"
    assert config.smtp_port == 465
    assert config.username == "user@custom.com"
    assert config.password == "secret"
    assert config.to_email == "dest@custom.com"


def test_webhook_config_creation() -> None:
    """Test creating WebhookConfig."""
    config = WebhookConfig(enabled=True, url="https://hooks.slack.com/test")
    assert config.enabled is True
    assert config.url == "https://hooks.slack.com/test"


def test_monitoring_config_creation() -> None:
    """Test creating MonitoringConfig."""
    config = MonitoringConfig(
        interval_minutes=15, max_retries=5, db_path="/custom/path.db"
    )

    assert config.interval_minutes == 15
    assert config.max_retries == 5
    assert config.db_path == "/custom/path.db"


def test_app_config_load_default() -> None:
    """Test loading default configuration."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config_path = os.path.join(tmpdir, "test_config.json")
        config = AppConfig.load(config_path)

        # Check defaults
        assert config.notifications.email.enabled is False
        assert config.notifications.email.smtp_server == "smtp.gmail.com"
        assert config.notifications.webhook.enabled is False
        assert config.monitoring.interval_minutes == 30
        assert config.monitoring.max_retries == 3

        # Check that config file was created
        assert os.path.exists(config_path)


@patch.dict(os.environ, {}, clear=True)
def test_app_config_load_from_file() -> None:
    """Test loading configuration from file."""
    custom_config = {
        "notifications": {
            "email": {
                "enabled": True,
                "smtp_server": "smtp.custom.com",
                "username": "custom@test.com",
            }
        },
        "monitoring": {"interval_minutes": 15},
    }

    with tempfile.NamedTemporaryFile(mode="w", suffix=".json", delete=False) as f:
        json.dump(custom_config, f)
        config_path = f.name

    try:
        config = AppConfig.load(config_path)
        assert config.notifications.email.enabled is True
        assert config.notifications.email.smtp_server == "smtp.custom.com"
        assert config.notifications.email.username == "custom@test.com"
        assert config.monitoring.interval_minutes == 15
    finally:
        os.unlink(config_path)


@patch.dict(
    os.environ,
    {
        "EMAIL_ENABLED": "true",
        "EMAIL_SMTP_SERVER": "smtp.env.com",
        "WEBHOOK_ENABLED": "true",
        "WEBHOOK_URL": "https://env.webhook.url",
        "MONITOR_INTERVAL_MINUTES": "45",
    },
)
def test_app_config_load_with_env_overrides() -> None:
    """Test loading configuration with environment variable overrides."""
    with tempfile.TemporaryDirectory() as tmpdir:
        config_path = os.path.join(tmpdir, "test_config.json")
        config = AppConfig.load(config_path)

        # Check environment overrides
        assert config.notifications.email.enabled is True
        assert config.notifications.email.smtp_server == "smtp.env.com"
        assert config.notifications.webhook.enabled is True
        assert config.notifications.webhook.url == "https://env.webhook.url"
        assert config.monitoring.interval_minutes == 45


def test_app_config_to_dict() -> None:
    """Test converting AppConfig to dictionary."""
    config = AppConfig.load()
    config_dict = config.to_dict()

    assert "notifications" in config_dict
    assert "monitoring" in config_dict
    assert "email" in config_dict["notifications"]
    assert "webhook" in config_dict["notifications"]
    assert "interval_minutes" in config_dict["monitoring"]
