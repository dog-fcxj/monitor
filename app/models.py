from app import db
from datetime import datetime

class Service(db.Model):
    """Model for storing service information."""
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    host = db.Column(db.String(100), nullable=False)
    port = db.Column(db.Integer, nullable=True)
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Relationship to check results
    checks = db.relationship('CheckResult', backref='service', lazy=True, cascade="all, delete-orphan")
    
    def __repr__(self):
        return f'<Service {self.name}>'

class CheckResult(db.Model):
    """Model for storing service check results."""
    id = db.Column(db.Integer, primary_key=True)
    service_id = db.Column(db.Integer, db.ForeignKey('service.id'), nullable=False)
    status = db.Column(db.String(20), nullable=False)  # 'up', 'down', 'warning'
    response_time = db.Column(db.Float, nullable=True)  # in milliseconds
    message = db.Column(db.Text, nullable=True)
    checked_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    def __repr__(self):
        return f'<CheckResult {self.service_id}>'

class EmailConfig(db.Model):
    """Model for storing email configuration."""
    id = db.Column(db.Integer, primary_key=True)
    smtp_server = db.Column(db.String(100), nullable=False)
    smtp_port = db.Column(db.Integer, nullable=False)
    username = db.Column(db.String(100), nullable=False)
    password = db.Column(db.String(100), nullable=False)
    sender_email = db.Column(db.String(100), nullable=False)
    recipient_email = db.Column(db.String(100), nullable=False)
    is_active = db.Column(db.Boolean, default=True)
    
    def __repr__(self):
        return f'<EmailConfig {self.smtp_server}>'

class ReportConfig(db.Model):
    """Model for storing report configuration."""
    id = db.Column(db.Integer, primary_key=True)
    # Report schedule
    is_enabled = db.Column(db.Boolean, default=True)
    schedule_type = db.Column(db.String(20), default='daily')  # 'daily', 'weekly', 'monthly'
    time_of_day = db.Column(db.String(10), default='09:00')  # HH:MM format
    day_of_week = db.Column(db.Integer, nullable=True)  # 0-6 (Monday-Sunday), used for weekly reports
    day_of_month = db.Column(db.Integer, nullable=True)  # 1-31, used for monthly reports
    
    # Report recipients
    recipient_emails = db.Column(db.Text, nullable=True)  # Comma-separated list of emails
    
    # Last sent
    last_sent = db.Column(db.DateTime, nullable=True)
    
    def __repr__(self):
        return f'<ReportConfig {self.schedule_type} at {self.time_of_day}>'