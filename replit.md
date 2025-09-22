# Gmail Account Manager

## Overview
A Flask web application that manages multiple Gmail accounts and checks recent email subjects across different folders (INBOX, SPAM, PROMOTIONS, UPDATES). The application uses Gmail IMAP to securely access email data using app passwords.

## Recent Changes (September 18, 2025)
- Successfully imported GitHub project to Replit environment
- Installed Python dependencies (Flask, gunicorn)
- Created HTML templates for the web interface
- Populated database with 139 Gmail accounts from accounts.txt
- Configured Flask app to bind to 0.0.0.0:5000 for Replit proxy compatibility
- Fixed LSP type checking issues in email parsing
- Set up Flask Server workflow
- Configured deployment settings for production (autoscale with gunicorn)
- Tested application functionality successfully

## Project Architecture

### Backend (Python Flask)
- **app.py**: Main Flask application with routes and email checking logic
- **init_db.py**: Database initialization script
- **accounts.db**: SQLite database storing Gmail account credentials
- Uses IMAP to connect to Gmail and fetch email subjects

### Frontend (HTML/CSS)
- **templates/index.html**: Main page displaying all accounts with check buttons
- **templates/results.html**: Results page showing email subjects by folder
- Responsive design with modern styling

### Configuration Files
- **requirements.txt**: Python dependencies (flask, gunicorn)
- **.replit**: Nix environment configuration (python-3.12)
- **Procfile**: Deployment configuration
- **.gitignore**: Python-specific ignore patterns

## Database Schema
```sql
CREATE TABLE accounts (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    email TEXT,
    app_password TEXT
)
```

## User Preferences
- Clean, modern web interface
- Organized display of email subjects by Gmail folder types
- Error handling for email access issues
- Mobile-friendly responsive design

## Deployment
- Development: Flask dev server on 0.0.0.0:5000
- Production: Gunicorn WSGI server with autoscale deployment
- Database: SQLite for account storage
- Authentication: Gmail app passwords for IMAP access

## Current State
The application is fully functional and ready for use. All 139 Gmail accounts are loaded in the database and the web interface allows users to check recent email subjects across different Gmail folders for each account.