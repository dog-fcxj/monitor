import smtplib
import ssl
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from app.models import EmailConfig
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def send_email(subject, body, recipient_email=None):
    """
    Send an email notification.
    
    Args:
        subject (str): The subject of the email.
        body (str): The body of the email.
        recipient_email (str, optional): The recipient's email address. 
                                         If not provided, uses the default from EmailConfig.
    """
    # Get email configuration from the database
    email_config = EmailConfig.query.first()
    
    if not email_config:
        logger.error("Email configuration not found in the database.")
        return False
    
    # Use provided recipient or default from config
    to_email = recipient_email or email_config.recipient_email
    
    # Create message
    message = MIMEMultipart("alternative")
    message["Subject"] = subject
    message["From"] = email_config.sender_email
    message["To"] = to_email
    
    # Create the plain-text part of the message
    text_part = MIMEText(body, "plain")
    message.attach(text_part)
    
    # Create secure connection and send email
    try:
        context = ssl.create_default_context()
        with smtplib.SMTP_SSL(email_config.smtp_server, email_config.smtp_port, context=context) as server:
            server.login(email_config.username, email_config.password)
            server.sendmail(email_config.sender_email, to_email, message.as_string())
        
        logger.info(f"Email sent successfully to {to_email}")
        return True
    except Exception as e:
        logger.error(f"Error sending email: {str(e)}")
        return False

def send_service_down_alert(service_name, host, port, error_message):
    """
    Send an alert when a service is down.
    
    Args:
        service_name (str): The name of the service.
        host (str): The host of the service.
        port (int): The port of the service.
        error_message (str): The error message.
    """
    subject = f"Service Alert: {service_name} is DOWN"
    body = f"""
    Service Alert Notification
    ==========================
    
    Service Name: {service_name}
    Host: {host}
    Port: {port or 'N/A'}
    
    Error Message:
    {error_message}
    
    Please check the service immediately.
    """
    
    return send_email(subject, body)

def send_test_email(recipient_email):
    """
    Send a test email.
    
    Args:
        recipient_email (str): The recipient's email address.
    """
    subject = "Service Monitor Test Email"
    body = """
    This is a test email from the Service Monitor application.
    
    If you received this email, it means the email configuration is working correctly.
    """
    
    return send_email(subject, body, recipient_email)

if __name__ == '__main__':
    # This is for testing the email functionality independently
    from app import create_app
    
    app = create_app()
    with app.app_context():
        # Send a test email
        success = send_test_email("test@example.com")
        if success:
            print("Test email sent successfully!")
        else:
            print("Failed to send test email.")