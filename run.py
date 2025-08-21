from app import create_app
from app import db
from app.models import Service, CheckResult, EmailConfig, ReportConfig
from app.monitor import run_checks
from app.reports import send_daily_report, should_send_scheduled_report
from flask_apscheduler import APScheduler
import atexit
import logging
from datetime import datetime

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

# Create the app
app = create_app()

# Initialize scheduler
scheduler = APScheduler()

def check_services():
    """Function to check all active services."""
    with app.app_context():
        logger.info("Starting scheduled service checks")
        run_checks()
        logger.info("Completed scheduled service checks")

def send_scheduled_reports():
    """Function to send scheduled reports based on configuration."""
    with app.app_context():
        logger.info("Checking if scheduled report should be sent")
        if should_send_scheduled_report():
            logger.info("Sending scheduled report")
            send_daily_report()
        else:
            logger.info("No scheduled report to send at this time")

# Schedule the service check job (runs every 60 seconds)
scheduler.init_app(app)
scheduler.add_job(func=check_services, trigger="interval", seconds=60, id='service_check_job')

# Schedule the report check job (runs every minute to check if a report should be sent)
scheduler.add_job(func=send_scheduled_reports, trigger="interval", seconds=60, id='scheduled_report_job')

scheduler.start()

# Shut down the scheduler when exiting the app
atexit.register(lambda: scheduler.shutdown())

@app.shell_context_processor
def make_shell_context():
    return {'db': db, 'Service': Service, 'CheckResult': CheckResult, 'EmailConfig': EmailConfig, 'ReportConfig': ReportConfig}

if __name__ == '__main__':
    app.run(debug=True)