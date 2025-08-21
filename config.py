class Config:
    """Configuration class for the application."""
    
    # Secret key for Flask sessions
    SECRET_KEY = 'dev-secret-key-change-in-production'
    
    # Database configuration
    SQLALCHEMY_DATABASE_URI = 'sqlite:///monitor.db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    
    # Scheduler configuration
    SCHEDULER_API_ENABLED = True
    
    # Email configuration defaults (hardcoded)
    MAIL_SERVER = 'smtp.chinatelecom.cn'
    MAIL_PORT = 465
    MAIL_USE_TLS = False
    MAIL_USE_SSL = True
    MAIL_USERNAME = 'your-username'  # Replace with your actual username
    MAIL_PASSWORD = '8ng#b6aaGm7y(cZA'  # The password you provided
    MAIL_DEFAULT_SENDER = 'your-email@example.com'  # Replace with your actual sender email