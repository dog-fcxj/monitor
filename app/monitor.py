import socket
import time
import logging
from app import db
from app.models import Service, CheckResult
from app.emailer import send_service_down_alert
import requests

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def check_service(service):
    """
    Check the status of a service.
    
    Args:
        service (Service): The service to check.
        
    Returns:
        dict: A dictionary containing the check results.
    """
    start_time = time.time()
    
    try:
        # If a port is specified, check TCP connectivity
        if service.port:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(10)  # 10 second timeout
            result = sock.connect_ex((service.host, service.port))
            sock.close()
            
            if result == 0:
                # Service is up, measure response time
                response_time = (time.time() - start_time) * 1000  # Convert to milliseconds
                return {
                    'status': 'up',
                    'response_time': response_time,
                    'message': f'Service is up. Response time: {response_time:.2f} ms'
                }
            else:
                return {
                    'status': 'down',
                    'response_time': None,
                    'message': f'Could not connect to {service.host}:{service.port}'
                }
        else:
            # If no port is specified, perform an HTTP check
            try:
                response = requests.get(f'http://{service.host}', timeout=10)
                response_time = (time.time() - start_time) * 1000  # Convert to milliseconds
                
                if response.status_code == 200:
                    return {
                        'status': 'up',
                        'response_time': response_time,
                        'message': f'HTTP service is up. Response time: {response_time:.2f} ms'
                    }
                else:
                    return {
                        'status': 'warning',
                        'response_time': response_time,
                        'message': f'HTTP service returned status code {response.status_code}'
                    }
            except requests.exceptions.RequestException as e:
                return {
                    'status': 'down',
                    'response_time': None,
                    'message': f'HTTP request failed: {str(e)}'
                }
    except Exception as e:
        logger.error(f"Error checking service {service.name}: {str(e)}")
        return {
            'status': 'down',
            'response_time': None,
            'message': f'Error checking service: {str(e)}'
        }

def run_checks():
    """
    Run checks for all active services and store the results.
    Send alerts for services that are down.
    """
    logger.info("Starting service checks")
    
    # Get all active services
    services = Service.query.filter_by(is_active=True).all()
    
    for service in services:
        logger.info(f"Checking service: {service.name} ({service.host}:{service.port})")
        
        # Perform the check
        result_data = check_service(service)
        
        # Create a new CheckResult record
        check_result = CheckResult(
            service_id=service.id,
            status=result_data['status'],
            response_time=result_data['response_time'],
            message=result_data['message']
        )
        
        # Add to database
        db.session.add(check_result)
        
        # Send alert if service is down
        if result_data['status'] == 'down':
            logger.info(f"Service {service.name} is down. Sending alert.")
            send_service_down_alert(
                service.name,
                service.host,
                service.port,
                result_data['message']
            )
        
    # Commit all changes
    db.session.commit()
    
    logger.info(f"Completed checking {len(services)} services")

if __name__ == '__main__':
    # This is for testing the monitor functionality independently
    from app import create_app
    
    app = create_app()
    with app.app_context():
        run_checks()