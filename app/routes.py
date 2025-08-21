from flask import Blueprint, render_template, request, jsonify, current_app
from app import db
from app.models import Service, CheckResult, EmailConfig, ReportConfig
from app.emailer import send_test_email
from app.reports import send_daily_report
import logging

main = Blueprint('main', __name__)

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@main.route('/')
def index():
    """Main dashboard page."""
    services = Service.query.filter_by(is_active=True).all()
    return render_template('index.html', services=services)

@main.route('/services')
def services():
    """Page to manage services."""
    services = Service.query.all()
    return render_template('services.html', services=services)

@main.route('/settings')
def settings():
    """Page to configure settings."""
    email_config = EmailConfig.query.first()
    report_config = ReportConfig.query.first()
    return render_template('settings.html', email_config=email_config, report_config=report_config)

@main.route('/api/services', methods=['GET'])
def api_get_services():
    """API endpoint to get all services."""
    services = Service.query.all()
    return jsonify([{
        'id': s.id,
        'name': s.name,
        'host': s.host,
        'port': s.port,
        'is_active': s.is_active
    } for s in services])

@main.route('/api/services', methods=['POST'])
def api_add_service():
    """API endpoint to add a new service."""
    data = request.get_json()
    service = Service(
        name=data['name'],
        host=data['host'],
        port=data.get('port'),
        is_active=data.get('is_active', True)
    )
    db.session.add(service)
    db.session.commit()
    return jsonify({'message': 'Service added successfully'}), 201

@main.route('/api/services/<int:id>', methods=['GET'])
def api_get_service(id):
    """API endpoint to get a specific service."""
    service = Service.query.get_or_404(id)
    return jsonify({
        'id': service.id,
        'name': service.name,
        'host': service.host,
        'port': service.port,
        'is_active': service.is_active
    })

@main.route('/api/services/<int:id>', methods=['PUT'])
def api_update_service(id):
    """API endpoint to update a service."""
    service = Service.query.get_or_404(id)
    data = request.get_json()
    service.name = data.get('name', service.name)
    service.host = data.get('host', service.host)
    service.port = data.get('port', service.port)
    service.is_active = data.get('is_active', service.is_active)
    db.session.commit()
    return jsonify({'message': 'Service updated successfully'})

@main.route('/api/services/<int:id>', methods=['DELETE'])
def api_delete_service(id):
    """API endpoint to delete a service."""
    service = Service.query.get_or_404(id)
    db.session.delete(service)
    db.session.commit()
    return jsonify({'message': 'Service deleted successfully'})

@main.route('/api/check_results')
def api_get_check_results():
    """API endpoint to get check results, optionally filtered by service_id."""
    service_id = request.args.get('service_id', type=int)
    if service_id:
        results = CheckResult.query.filter_by(service_id=service_id).order_by(CheckResult.checked_at.desc()).limit(100).all()
    else:
        results = CheckResult.query.order_by(CheckResult.checked_at.desc()).limit(100).all()
    
    return jsonify([{
        'id': r.id,
        'service_id': r.service_id,
        'status': r.status,
        'response_time': r.response_time,
        'message': r.message,
        'checked_at': r.checked_at.isoformat()
    } for r in results])

@main.route('/api/email_config', methods=['GET'])
def api_get_email_config():
    """API endpoint to get email configuration."""
    email_config = EmailConfig.query.first()
    if email_config:
        return jsonify({
            'id': email_config.id,
            'smtp_server': email_config.smtp_server,
            'smtp_port': email_config.smtp_port,
            'username': email_config.username,
            'sender_email': email_config.sender_email,
            'recipient_email': email_config.recipient_email
            # Note: We don't send the password for security reasons
        })
    else:
        return jsonify({}), 404

@main.route('/api/email_config', methods=['POST'])
def api_save_email_config():
    """API endpoint to save email configuration."""
    data = request.get_json()
    
    # Check if an email config already exists
    email_config = EmailConfig.query.first()
    
    if email_config:
        # Update existing config
        email_config.smtp_server = data.get('smtp_server', email_config.smtp_server)
        email_config.smtp_port = data.get('smtp_port', email_config.smtp_port)
        email_config.username = data.get('username', email_config.username)
        email_config.password = data.get('password', email_config.password)
        email_config.sender_email = data.get('sender_email', email_config.sender_email)
        email_config.recipient_email = data.get('recipient_email', email_config.recipient_email)
    else:
        # Create new config
        email_config = EmailConfig(
            smtp_server=data['smtp_server'],
            smtp_port=data['smtp_port'],
            username=data['username'],
            password=data['password'],
            sender_email=data['sender_email'],
            recipient_email=data['recipient_email']
        )
        db.session.add(email_config)
    
    db.session.commit()
    return jsonify({'message': 'Email configuration saved successfully'})

@main.route('/api/test_email', methods=['POST'])
def api_test_email():
    """API endpoint to send a test email."""
    data = request.get_json()
    recipient_email = data.get('recipient_email')
    
    if not recipient_email:
        return jsonify({'message': 'Recipient email is required'}), 400
    
    success = send_test_email(recipient_email)
    
    if success:
        return jsonify({'message': 'Test email sent successfully'})
    else:
        return jsonify({'message': 'Failed to send test email'}), 500

@main.route('/api/report_config', methods=['GET'])
def api_get_report_config():
    """API endpoint to get report configuration."""
    report_config = ReportConfig.query.first()
    if report_config:
        return jsonify({
            'id': report_config.id,
            'is_enabled': report_config.is_enabled,
            'schedule_type': report_config.schedule_type,
            'time_of_day': report_config.time_of_day,
            'day_of_week': report_config.day_of_week,
            'day_of_month': report_config.day_of_month,
            'recipient_emails': report_config.recipient_emails,
            'last_sent': report_config.last_sent.isoformat() if report_config.last_sent else None
        })
    else:
        # Return default configuration
        return jsonify({
            'is_enabled': True,
            'schedule_type': 'daily',
            'time_of_day': '09:00',
            'day_of_week': None,
            'day_of_month': None,
            'recipient_emails': None,
            'last_sent': None
        })

@main.route('/api/report_config', methods=['POST'])
def api_save_report_config():
    """API endpoint to save report configuration."""
    data = request.get_json()
    
    # Check if a report config already exists
    report_config = ReportConfig.query.first()
    
    if report_config:
        # Update existing config
        report_config.is_enabled = data.get('is_enabled', report_config.is_enabled)
        report_config.schedule_type = data.get('schedule_type', report_config.schedule_type)
        report_config.time_of_day = data.get('time_of_day', report_config.time_of_day)
        report_config.day_of_week = data.get('day_of_week', report_config.day_of_week)
        report_config.day_of_month = data.get('day_of_month', report_config.day_of_month)
        report_config.recipient_emails = data.get('recipient_emails', report_config.recipient_emails)
    else:
        # Create new config
        report_config = ReportConfig(
            is_enabled=data.get('is_enabled', True),
            schedule_type=data.get('schedule_type', 'daily'),
            time_of_day=data.get('time_of_day', '09:00'),
            day_of_week=data.get('day_of_week'),
            day_of_month=data.get('day_of_month'),
            recipient_emails=data.get('recipient_emails')
        )
        db.session.add(report_config)
    
    db.session.commit()
    return jsonify({'message': 'Report configuration saved successfully'})

@main.route('/api/send_report', methods=['POST'])
def api_send_report():
    """API endpoint to manually send a report."""
    try:
        success = send_daily_report()
        if success:
            return jsonify({'message': 'Report sent successfully'})
        else:
            return jsonify({'message': 'Failed to send report'}), 500
    except Exception as e:
        logger.error(f"Error sending report: {str(e)}")
        return jsonify({'message': f'Error sending report: {str(e)}'}), 500