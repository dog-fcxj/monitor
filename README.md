# Service Monitor

A Python-based service monitoring tool that can monitor the status of services by IP address or IP address with port. It provides a web dashboard to visualize service status and historical data, sends email alerts when services are down, and generates daily reports.

## Features

- Monitor services by IP address or IP address with port
- Web dashboard to display current service status and historical data
- Email alerts when services are down
- Daily reports with service status summaries and charts
- Configurable email settings through the web interface
- Configurable report scheduling and manual report sending

## Prerequisites

- Python 3.9 or higher
- Anaconda (recommended for environment management)

## Installation

1. Clone or download this repository to your local machine.

2. Create a new conda environment:
   ```bash
   conda create --name monitor_env python=3.9
   ```

3. Activate the environment:
   ```bash
   conda activate monitor_env
   ```

4. Install the required packages:
   ```bash
   pip install -r requirements.txt
   ```

## Configuration

### Application Configuration (config.py)

The application configuration is defined in `config.py`. All settings are hardcoded in the file:

- `SECRET_KEY`: Used for Flask sessions. Change this to a strong random value in production.
- `SQLALCHEMY_DATABASE_URI`: Database connection string. Defaults to SQLite (`sqlite:///monitor.db`).
- `MAIL_SERVER`: SMTP server for sending emails. Set to `smtp.chinatelecom.cn`.
- `MAIL_PORT`: SMTP port. Set to `465` for SSL.
- `MAIL_USERNAME` and `MAIL_PASSWORD`: SMTP credentials. These are hardcoded in the file.
- `MAIL_DEFAULT_SENDER`: Default sender email address.

### Email Configuration

Email settings can be configured through the web interface:

- SMTP Server: smtp.chinatelecom.cn
- SMTP Port: 465 (SSL)
- POP3 Port: 995 (SSL)
- IMAP Port: 993 (SSL)
- Password: 8ng#b6aaGm7y(cZA

To configure email settings:
1. Start the application
2. Navigate to the "Settings" page
3. Enter your email configuration details
4. Save the configuration
5. Optionally, send a test email to verify the configuration

### Service Configuration

Services to monitor can be configured through the web interface:

1. Navigate to the "Services" page
2. Click "Add Service"
3. Enter the service name, host (IP address), and optional port
4. Save the service

The application will automatically start monitoring the configured services.

### Report Configuration

Reports can be configured to be sent automatically on a schedule or manually on demand:

1. Navigate to the "Settings" page
2. Scroll to the "Report Configuration" section
3. Enable scheduled reports if desired
4. Configure the schedule type (daily, weekly, or monthly)
5. Set the time of day for the report
6. For weekly reports, select the day of the week
7. For monthly reports, select the day of the month
8. Enter recipient email addresses (comma-separated)
9. Save the configuration

To manually send a report at any time:
1. Navigate to the "Settings" page
2. Scroll to the "Manual Report" section
3. Click the "Send Report Now" button

## Deployment

Detailed deployment instructions can be found in [DEPLOYMENT.md](DEPLOYMENT.md). The application can be deployed in several ways:

1. **Linux with Systemd**: Using the provided `deploy.sh` script
2. **Windows**: Using the provided `deploy.bat` script
3. **Docker**: Using the provided `Dockerfile` and `docker-compose.yml`
4. **Manual Deployment**: Following the steps in the deployment guide

## Usage

1. Start the application:
   ```bash
   python run.py
   ```

2. Open your web browser and navigate to `http://localhost:5000`

3. Configure the services you want to monitor through the "Services" page.

4. Configure email settings through the "Settings" page.

## Project Structure

```
service-monitor/
│
├── app/                    # Flask application package
│   ├── __init__.py         # Application initialization
│   ├── models.py           # Database models
│   ├── routes.py           # URL routing
│   ├── monitor.py          # Service monitoring logic
│   ├── emailer.py          # Email sending functionality
│   ├── reports.py          # Report generation
│   ├── templates/          # HTML templates
│   └── static/             # Static files (CSS, JS, images)
│       ├── css/
│       ├── js/
│       └── img/
│
├── config.py              # Configuration settings
├── run.py                 # Application entry point
├── requirements.txt       # Python dependencies
├── deploy.sh              # Linux deployment script
├── deploy.bat             # Windows deployment script
├── Dockerfile             # Docker configuration
├── docker-compose.yml     # Docker Compose configuration
├── README.md              # This file
└── DEPLOYMENT.md          # Deployment guide
```

## API Endpoints

- `GET /` - Main dashboard
- `GET /services` - Service management page
- `GET /settings` - Settings page
- `GET /api/services` - Get all services
- `POST /api/services` - Add a new service
- `GET /api/services/<id>` - Get a specific service
- `PUT /api/services/<id>` - Update a service
- `DELETE /api/services/<id>` - Delete a service
- `GET /api/check_results` - Get service check results
- `GET /api/email_config` - Get email configuration
- `POST /api/email_config` - Save email configuration
- `POST /api/test_email` - Send a test email
- `GET /api/report_config` - Get report configuration
- `POST /api/report_config` - Save report configuration
- `POST /api/send_report` - Manually send a report

## Monitoring Logic

The application checks services at regular intervals (default is every 60 seconds). For services with a port specified, it performs a TCP connection test. For services without a port, it performs an HTTP GET request.

## Email Alerts

When a service is detected as down, an email alert is sent to the configured recipient. The alert includes:
- Service name
- Host and port
- Error message

## Daily Reports

Reports can be configured to be sent automatically on a schedule or manually on demand. The report includes:
- Service availability statistics
- Average response times
- Availability chart

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

## License

This project is licensed under the MIT License - see the LICENSE file for details.