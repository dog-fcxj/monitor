# Service Monitor Deployment Guide

This guide explains how to deploy the Service Monitor application to a server.

## Prerequisites

- Python 3.9 or higher
- pip (Python package manager)
- For systemd deployment: A Linux system with systemd
- For Docker deployment: Docker and Docker Compose installed

## Deployment Options

### 1. Linux Deployment with Systemd

1. Copy the entire application directory to your server.

2. Make the deployment script executable:
   ```bash
   chmod +x deploy.sh
   ```

3. Run the deployment script:
   ```bash
   ./deploy.sh
   ```

4. Start the service:
   ```bash
   sudo systemctl start service-monitor
   ```

5. Check the service status:
   ```bash
   sudo systemctl status service-monitor
   ```

6. View logs:
   ```bash
   journalctl -u service-monitor -f
   ```

The application will be accessible at `http://your-server-ip:5000`.

### 2. Windows Deployment

1. Copy the entire application directory to your Windows server.

2. Run the deployment script:
   ```cmd
   deploy.bat
   ```

3. Start the application:
   ```cmd
   call venv\Scripts\activate.bat
   python run.py
   ```

The application will be accessible at `http://your-server-ip:5000`.

### 3. Docker Deployment

1. Build and run the Docker container:
   ```bash
   docker build -t service-monitor .
   docker run -d -p 5000:5000 --name service-monitor service-monitor
   ```

Or use Docker Compose:
   ```bash
   docker-compose up -d
   ```

The application will be accessible at `http://your-server-ip:5000`.

### 4. Manual Deployment

1. Create a virtual environment:
   ```bash
   python -m venv venv
   ```

2. Activate the virtual environment:
   - On Linux/Mac:
     ```bash
     source venv/bin/activate
     ```
   - On Windows:
     ```cmd
     venv\Scripts\activate
     ```

3. Install the required packages:
   ```bash
   pip install -r requirements.txt
   ```

4. Initialize the database:
   ```bash
   export FLASK_APP=run.py  # On Windows: set FLASK_APP=run.py
   flask shell <<< "from app import db; db.create_all()"
   ```

5. Start the application:
   ```bash
   python run.py
   ```

The application will be accessible at `http://your-server-ip:5000`.

## Configuration

After deployment, you can configure the application through the web interface:

1. Navigate to `http://your-server-ip:5000/settings`
2. Configure email settings
3. Configure report settings
4. Add services to monitor at `http://your-server-ip:5000/services`

## Updating the Application

To update the application:

1. Stop the service (if using systemd):
   ```bash
   sudo systemctl stop service-monitor
   ```

2. Pull the latest code or copy the updated files to the server.

3. If there are new dependencies, update them:
   ```bash
   pip install -r requirements.txt
   ```

4. If there are database changes, update the database schema:
   ```bash
   export FLASK_APP=run.py
   flask shell <<< "from app import db; db.create_all()"
   ```

5. Start the service:
   ```bash
   sudo systemctl start service-monitor
   ```

For Docker deployments, rebuild and restart the container:
```bash
docker-compose down
docker-compose up -d