# SecOps Platform — Security Assessment & Incident Response

A fully functional web application for managing security assessments, vulnerability findings, incident response, and response playbooks.

## Features

### Dashboard
- Real-time overview of open incidents, findings, and active assessments
- Incident severity breakdown chart
- Recent incidents and findings at a glance

### Security Assessments
- Create and track vulnerability scans, penetration tests, compliance reviews, and security audits
- Automatic risk score calculation based on open findings
- Link assessments to assets

### Findings Management
- Record vulnerabilities with severity, CVSS score, and remediation guidance
- Filter by severity and status
- Mark findings as resolved

### Incident Response
- Report and track security incidents with severity levels
- Status workflow: Open → Investigating → Contained → Resolved → Closed
- Incident timeline with event logging
- Assign playbooks to incidents for guided response

### Asset Inventory
- Track servers, databases, endpoints, and applications
- Criticality classification and ownership

### Response Playbooks
- Pre-built playbooks for malware, phishing, data breach, and DDoS
- Step-by-step response procedures
- Create custom playbooks

## Tech Stack

- **Backend:** Python 3, Flask, SQLAlchemy
- **Database:** SQLite (zero-config, file-based)
- **Frontend:** HTML, CSS, JavaScript (no build step required)
- **API:** RESTful JSON endpoints

## Quick Start

### Prerequisites
- Python 3.10 or later

### Installation

```bash
# Clone or navigate to the project directory
cd project

# Create a virtual environment (recommended)
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt

# Run the application
python app.py
```

Open **http://localhost:5000** in your browser.

The database is created automatically on first run with sample data including assets, assessments, findings, incidents, and playbooks.

## API Endpoints

| Method | Endpoint | Description |
|--------|----------|-------------|
| GET | `/api/dashboard` | Dashboard statistics |
| GET/POST | `/api/assets` | List/create assets |
| GET/POST | `/api/assessments` | List/create assessments |
| GET/PUT/DELETE | `/api/assessments/<id>` | Assessment CRUD |
| GET/POST | `/api/findings` | List/create findings |
| GET/PUT | `/api/findings/<id>` | Update finding |
| GET/POST | `/api/incidents` | List/create incidents |
| GET/PUT | `/api/incidents/<id>` | Incident CRUD |
| POST | `/api/incidents/<id>/events` | Add timeline event |
| GET/POST | `/api/playbooks` | List/create playbooks |

## Project Structure

```
project/
├── app.py              # Application entry point
├── config.py           # Configuration
├── models.py           # Database models
├── routes.py           # API routes
├── seed.py             # Sample data seeder
├── requirements.txt    # Python dependencies
├── static/
│   ├── css/style.css   # Application styles
│   └── js/app.js       # Shared JavaScript utilities
└── templates/          # HTML page templates
    ├── base.html
    ├── index.html      # Dashboard
    ├── incidents.html
    ├── incident_detail.html
    ├── assessments.html
    ├── findings.html
    ├── assets.html
    └── playbooks.html
```

## License

MIT
