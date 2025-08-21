@echo off
REM Service Monitor Deployment Script for Windows

REM Colors for output (using PowerShell for colored output)
set "GREEN=[92m"
set "YELLOW=[93m"
set "RED=[91m"
set "NC=[0m"

REM Function to print colored output
set "print_status=powershell write-host '%GREEN%[INFO]%NC% '"
set "print_warning=powershell write-host '%YELLOW%[WARNING]%NC% '"
set "print_error=powershell write-host '%RED%[ERROR]%NC% '"

echo %GREEN%[INFO]%NC% Starting Service Monitor deployment...

REM Check if Python is installed
python --version >nul 2>&1
if %errorlevel% neq 0 (
    %print_error% Python is not installed. Please install Python and try again.
    exit /b 1
)

%print_status% Python is installed

REM Check if pip is installed
pip --version >nul 2>&1
if %errorlevel% neq 0 (
    %print_warning% pip is not installed. Attempting to install...
    python -m ensurepip --upgrade
)

%print_status% pip is installed

REM Create a virtual environment
%print_status% Creating virtual environment...
python -m venv venv

REM Activate the virtual environment
%print_status% Activating virtual environment...
call venv\Scripts\activate.bat

REM Upgrade pip
%print_status% Upgrading pip...
python -m pip install --upgrade pip

REM Install required packages
%print_status% Installing required packages...
pip install -r requirements.txt

REM Create the database
%print_status% Initializing database...
set FLASK_APP=run.py
echo from app import db; db.create_all() | flask shell

%print_status% Database initialized

%print_status% Service Monitor deployment completed!

echo.
%print_status% To start the application, run:
echo   call venv\Scripts\activate.bat
echo   python run.py
echo.
%print_status% The application will be accessible at http://localhost:5000