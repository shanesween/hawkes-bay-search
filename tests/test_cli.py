"""Tests for CLI functionality."""

from unittest.mock import MagicMock, patch

from hawkes_bay_monitor.cli import main


@patch("hawkes_bay_monitor.cli.PropertyMonitor")
def test_cli_single_run(mock_monitor_class: MagicMock) -> None:
    """Test CLI with --single flag."""
    mock_monitor = MagicMock()
    mock_monitor_class.return_value = mock_monitor

    with patch("sys.argv", ["hawkes-bay-monitor", "--single"]):
        main()

    mock_monitor_class.assert_called_once_with("config.json")
    mock_monitor.run_single_check.assert_called_once()
    mock_monitor.run_continuous.assert_not_called()


@patch("hawkes_bay_monitor.cli.PropertyMonitor")
def test_cli_continuous_run(mock_monitor_class: MagicMock) -> None:
    """Test CLI without flags (continuous run)."""
    mock_monitor = MagicMock()
    mock_monitor_class.return_value = mock_monitor

    with patch("sys.argv", ["hawkes-bay-monitor"]):
        main()

    mock_monitor_class.assert_called_once_with("config.json")
    mock_monitor.run_continuous.assert_called_once()
    mock_monitor.run_single_check.assert_not_called()


@patch("hawkes_bay_monitor.cli.PropertyMonitor")
def test_cli_custom_config(mock_monitor_class: MagicMock) -> None:
    """Test CLI with custom config file."""
    mock_monitor = MagicMock()
    mock_monitor_class.return_value = mock_monitor

    with patch(
        "sys.argv", ["hawkes-bay-monitor", "--config", "custom.json", "--single"]
    ):
        main()

    mock_monitor_class.assert_called_once_with("custom.json")
    mock_monitor.run_single_check.assert_called_once()
