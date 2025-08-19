# Hawke's Bay Property Listing Monitor

A Python application that monitors new property listings in the Hawke's Bay region of New Zealand. It scrapes various real estate websites and can send notifications when new properties are found.

## Features

- 🏠 Monitors multiple property websites (TradeMe, with extensibility for others)
- 📧 Email notifications for new listings
- 🔗 Webhook notifications (Slack, Discord, etc.)
- 🗄️ SQLite database storage to track new vs existing properties
- 🐳 Docker support for easy deployment
- ⚙️ Configurable via JSON file and environment variables
- 🧪 Comprehensive test suite
- 📊 Logging and monitoring

## Quick Start

### Local Development

1. **Clone and setup the environment:**
   ```bash
   git clone <your-repo-url>
   cd hawkes-bay-monitor
   make setup  # Creates .env file from template
   ```

2. **Install dependencies:**
   ```bash
   python -m venv .venv
   source .venv/bin/activate  # On Windows: .venv\Scripts\activate
   make install-dev
   ```

3. **Configure the application:**
   Edit the `.env` file with your settings (email, webhooks, etc.)

4. **Run the application:**
   ```bash
   # Single check
   make run-single

   # Continuous monitoring
   make run
   ```

### Docker Deployment

1. **Build and run with Docker Compose:**
   ```bash
   cp .env.example .env  # Configure your settings
   docker-compose up --build
   ```

2. **For development with Docker:**
   ```bash
   docker-compose --profile dev up hawkes-bay-monitor-dev
   ```

## Configuration

The application can be configured via:

1. **config.json** file (created automatically with defaults)
2. **Environment variables** (see `.env.example`)

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `EMAIL_ENABLED` | Enable email notifications | `false` |
| `EMAIL_SMTP_SERVER` | SMTP server for email | `smtp.gmail.com` |
| `EMAIL_SMTP_PORT` | SMTP port | `587` |
| `EMAIL_USERNAME` | Email username | - |
| `EMAIL_PASSWORD` | Email password/app password | - |
| `EMAIL_TO` | Recipient email address | - |
| `WEBHOOK_ENABLED` | Enable webhook notifications | `false` |
| `WEBHOOK_URL` | Webhook URL (Slack, Discord, etc.) | - |
| `MONITOR_INTERVAL_MINUTES` | Check interval in minutes | `30` |
| `DB_PATH` | Database file path | `hawkes_bay_properties.db` |

## Development

### Running Tests
```bash
make test           # Run tests
make test-cov       # Run tests with coverage report
```

### Code Quality
```bash
make format         # Format code with black and isort
make lint           # Run linting checks
```

### Pre-commit Hooks
```bash
make install-dev    # Installs pre-commit hooks
```

## Architecture

```
src/hawkes_bay_monitor/
├── core/
│   ├── config.py       # Configuration management
│   ├── models.py       # Data models (Property)
│   └── monitor.py      # Main application logic
├── database/
│   └── manager.py      # Database operations
├── scrapers/
│   ├── base.py         # Base scraper class
│   └── trademe.py      # TradeMe scraper implementation
├── notifications/
│   └── manager.py      # Email/webhook notifications
└── cli.py              # Command-line interface
```

## Deployment Options

### 1. Systemd Service (Linux)

Create `/etc/systemd/system/hawkes-bay-monitor.service`:

```ini
[Unit]
Description=Hawke's Bay Property Monitor
After=network.target

[Service]
Type=simple
User=hawkes-monitor
WorkingDirectory=/opt/hawkes-bay-monitor
Environment=PATH=/opt/hawkes-bay-monitor/.venv/bin
ExecStart=/opt/hawkes-bay-monitor/.venv/bin/hawkes-bay-monitor
Restart=always
RestartSec=10

[Install]
WantedBy=multi-user.target
```

Enable and start:
```bash
sudo systemctl enable hawkes-bay-monitor
sudo systemctl start hawkes-bay-monitor
```

### 2. Docker Production Deployment

```bash
# Build production image
docker build -t hawkes-bay-monitor:latest .

# Run with persistent data
docker run -d \
  --name hawkes-bay-monitor \
  --restart unless-stopped \
  -v ./data:/app/data \
  -v ./logs:/app/logs \
  --env-file .env \
  hawkes-bay-monitor:latest
```

### 3. Cloud Deployment (AWS ECS, GCP Cloud Run, etc.)

The Docker image is cloud-ready with:
- Non-root user for security
- Health checks configured
- Proper logging to stdout/stderr
- Environment-based configuration

## Monitoring and Alerts

- Application logs are written to `property_monitor.log`
- Database is stored in `data/hawkes_bay_properties.db`
- Health check endpoint available for Docker
- Supports structured logging for log aggregation

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Run tests and linting: `make test lint`
5. Submit a pull request

## License

MIT License - see LICENSE file for details.
