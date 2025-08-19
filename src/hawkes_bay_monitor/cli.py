"""Command line interface for the property monitor."""

import argparse
import logging

from hawkes_bay_monitor.core.monitor import PropertyMonitor

# Configure logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[logging.FileHandler("property_monitor.log"), logging.StreamHandler()],
)


def main() -> None:
    """Main entry point"""
    parser = argparse.ArgumentParser(description="Hawke's Bay Property Listing Monitor")
    parser.add_argument(
        "--single", action="store_true", help="Run single check instead of continuous"
    )
    parser.add_argument(
        "--config", default="config.json", help="Configuration file path"
    )
    args = parser.parse_args()

    monitor = PropertyMonitor(args.config)

    if args.single:
        monitor.run_single_check()
    else:
        monitor.run_continuous()


if __name__ == "__main__":
    main()
