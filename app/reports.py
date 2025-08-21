import pandas as pd
import matplotlib.pyplot as plt
import io
import base64
from datetime import datetime, timedelta
from app import db
from app.models import Service, CheckResult, ReportConfig
from app.emailer import send_email
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def generate_availability_report():
    """
    Generate an availability report for the last 24 hours.
    
    Returns:
        str: A string containing the report.
    """
    # Calculate the time 24 hours ago
    since = datetime.utcnow() - timedelta(days=1)
    
    # Get all services
    services = Service.query.all()
    
    report_lines = []
    report_lines.append("Service Monitor - Daily Availability Report")
    report_lines.append("=" * 50)
    report_lines.append(f"Report generated on: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC")
    report_lines.append(f"Data period: Last 24 hours (since {since.strftime('%Y-%m-%d %H:%M:%S')} UTC)")
    report_lines.append("")
    
    total_checks = 0
    total_up = 0
    
    for service in services:
        # Get check results for this service in the last 24 hours
        results = CheckResult.query.filter(
            CheckResult.service_id == service.id,
            CheckResult.checked_at >= since
        ).all()
        
        if not results:
            report_lines.append(f"Service: {service.name} ({service.host}:{service.port or 'N/A'})")
            report_lines.append("  No checks performed in the last 24 hours.")
            report_lines.append("")
            continue
        
        # Calculate statistics
        up_count = sum(1 for r in results if r.status == 'up')
        down_count = sum(1 for r in results if r.status == 'down')
        warning_count = sum(1 for r in results if r.status == 'warning')
        total = len(results)
        
        # Calculate availability
        availability = (up_count / total) * 100 if total > 0 else 0
        
        # Calculate average response time
        response_times = [r.response_time for r in results if r.response_time is not None]
        avg_response_time = sum(response_times) / len(response_times) if response_times else 0
        
        # Update totals
        total_checks += total
        total_up += up_count
        
        # Add to report
        report_lines.append(f"Service: {service.name} ({service.host}:{service.port or 'N/A'})")
        report_lines.append(f"  Total Checks: {total}")
        report_lines.append(f"  Up: {up_count} ({(up_count/total)*100:.2f}%)")
        report_lines.append(f"  Down: {down_count} ({(down_count/total)*100:.2f}%)")
        report_lines.append(f"  Warning: {warning_count} ({(warning_count/total)*100:.2f}%)")
        report_lines.append(f"  Availability: {availability:.2f}%")
        report_lines.append(f"  Average Response Time: {avg_response_time:.2f} ms")
        report_lines.append("")
    
    # Overall statistics
    overall_availability = (total_up / total_checks) * 100 if total_checks > 0 else 0
    report_lines.append("Overall Statistics")
    report_lines.append("-" * 20)
    report_lines.append(f"Total Checks: {total_checks}")
    report_lines.append(f"Total Up: {total_up}")
    report_lines.append(f"Overall Availability: {overall_availability:.2f}%")
    
    return "\n".join(report_lines)

def generate_availability_chart():
    """
    Generate an availability chart for the last 24 hours.
    
    Returns:
        str: A base64 encoded PNG image of the chart.
    """
    # Calculate the time 24 hours ago
    since = datetime.utcnow() - timedelta(days=1)
    
    # Get all services
    services = Service.query.all()
    
    # Create a figure and axis
    fig, ax = plt.subplots(figsize=(12, 6))
    
    # Generate data for each service
    for service in services:
        # Get check results for this service in the last 24 hours
        results = CheckResult.query.filter(
            CheckResult.service_id == service.id,
            CheckResult.checked_at >= since
        ).order_by(CheckResult.checked_at).all()
        
        if not results:
            continue
        
        # Prepare data for plotting
        timestamps = [r.checked_at for r in results]
        statuses = [1 if r.status == 'up' else 0 for r in results]  # 1 for up, 0 for down
        
        # Plot the data
        ax.plot(timestamps, statuses, marker='o', label=service.name, linestyle='-')
    
    # Format the chart
    ax.set_xlabel('Time')
    ax.set_ylabel('Status (1=Up, 0=Down)')
    ax.set_title('Service Availability - Last 24 Hours')
    ax.legend()
    ax.grid(True)
    
    # Rotate x-axis labels for better readability
    plt.setp(ax.get_xticklabels(), rotation=45, ha="right")
    
    # Adjust layout to prevent clipping
    plt.tight_layout()
    
    # Save the chart to a BytesIO object
    img_buffer = io.BytesIO()
    plt.savefig(img_buffer, format='png')
    img_buffer.seek(0)
    
    # Encode the image in base64
    img_base64 = base64.b64encode(img_buffer.getvalue()).decode()
    
    # Close the figure to free memory
    plt.close(fig)
    
    return img_base64

def send_daily_report(recipient_emails=None):
    """
    Generate and send the daily report via email.
    
    Args:
        recipient_emails (list, optional): List of recipient email addresses.
                                          If not provided, uses the default from ReportConfig.
    """
    logger.info("Generating daily report")
    
    try:
        # Generate the report
        report_text = generate_availability_report()
        
        # Generate the chart
        chart_base64 = generate_availability_chart()
        
        # Create HTML email body
        html_body = f"""
        <html>
        <body>
        <h2>Service Monitor - Daily Availability Report</h2>
        <p>Report generated on: {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')} UTC</p>
        <p>Data period: Last 24 hours</p>
        
        <h3>Availability Chart</h3>
        <img src="data:image/png;base64,{chart_base64}" alt="Availability Chart" style="max-width:100%;">
        
        <h3>Report Details</h3>
        <pre>{report_text}</pre>
        </body>
        </html>
        """
        
        # Determine recipients
        if recipient_emails is None:
            # Get recipients from report configuration
            report_config = ReportConfig.query.first()
            if report_config and report_config.recipient_emails:
                recipient_emails = [email.strip() for email in report_config.recipient_emails.split(',')]
            else:
                # Fallback to email config if no report config or recipients
                from app.models import EmailConfig
                email_config = EmailConfig.query.first()
                if email_config:
                    recipient_emails = [email_config.recipient_email]
                else:
                    logger.error("No recipient emails configured for report.")
                    return False
        
        # Send email to each recipient
        success_count = 0
        for recipient in recipient_emails:
            subject = f"Service Monitor Daily Report - {datetime.utcnow().strftime('%Y-%m-%d')}"
            success = send_email(subject, html_body, recipient)
            if success:
                success_count += 1
            else:
                logger.error(f"Failed to send report to {recipient}")
        
        # Update last sent time
        report_config = ReportConfig.query.first()
        if report_config:
            report_config.last_sent = datetime.utcnow()
            db.session.commit()
        
        if success_count > 0:
            logger.info(f"Daily report sent successfully to {success_count} recipients")
            return True
        else:
            logger.error("Failed to send daily report to any recipients")
            return False
    except Exception as e:
        logger.error(f"Error generating or sending daily report: {str(e)}")
        return False

def should_send_scheduled_report():
    """
    Check if a scheduled report should be sent based on the current time and report configuration.
    
    Returns:
        bool: True if a report should be sent, False otherwise.
    """
    report_config = ReportConfig.query.first()
    
    # If no report config or reporting is disabled, don't send
    if not report_config or not report_config.is_enabled:
        return False
    
    # If last sent is today, don't send again
    if report_config.last_sent and report_config.last_sent.date() == datetime.utcnow().date():
        return False
    
    # Parse the configured time
    try:
        hour, minute = map(int, report_config.time_of_day.split(':'))
    except (ValueError, AttributeError):
        logger.error("Invalid time format in report configuration")
        return False
    
    # Get current time
    now = datetime.utcnow()
    
    # Check if it's time to send based on schedule type
    if report_config.schedule_type == 'daily':
        # Check if current time matches the configured time (within a 1-minute window)
        return now.hour == hour and now.minute == minute
    elif report_config.schedule_type == 'weekly':
        # Check if it's the right day of the week and time
        if report_config.day_of_week is not None:
            return (now.weekday() == report_config.day_of_week and 
                    now.hour == hour and now.minute == minute)
        else:
            # Default to Monday if day_of_week is not set
            return (now.weekday() == 0 and 
                    now.hour == hour and now.minute == minute)
    elif report_config.schedule_type == 'monthly':
        # Check if it's the right day of the month and time
        if report_config.day_of_month is not None:
            return (now.day == report_config.day_of_month and 
                    now.hour == hour and now.minute == minute)
        else:
            # Default to first day of month if day_of_month is not set
            return (now.day == 1 and 
                    now.hour == hour and now.minute == minute)
    
    # Default to not sending if schedule type is unknown
    return False

if __name__ == '__main__':
    # This is for testing the report functionality independently
    from app import create_app
    
    app = create_app()
    with app.app_context():
        # Generate and print the report
        report = generate_availability_report()
        print(report)
        
        # Send the daily report
        send_daily_report()