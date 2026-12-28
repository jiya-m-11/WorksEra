# WorksEra — Workforce & Project Operations Platform

WorksEra is a full-stack Flask web application for managing HR workflows, recruitment, probation tracking, smart task assignment, payroll calculations, and team performance analytics.

## Key Features

- **Role-Based Access Control (RBAC):** Separate portals and route guards for Admins (`@admin_required`, `@hr_required`, `@project_manager_required`) and Employees (`@employee_required`).
- **Recruitment & Resume Screening:** Rule-based PDF/DOCX resume keyword matching (`pdfplumber`, `python-docx`, regex) and automated PDF offer letter generation (`fpdf`).
- **Smart Task & Workload Assignment:** Weighted scoring algorithm balancing employee capacity and completion efficiency.
- **Probation & Offboarding Management:** Probation lifecycle tracking and employee archiving.
- **Payroll Engine:** Performance-based task bonuses, PF deduction calculations, and formatted payslip summaries.
- **Analytics & Reporting:** Interactive client-side charts (`Chart.js`) and server-side statistical visualizations (`Matplotlib`, `Seaborn`).
- **Employee Portal:** Task tracking, leave applications, password strength validation, and an HR helpdesk chatbot.
- **Enterprise Enquiries CRM:** Lead intake and meeting scheduling with asynchronous SMTP email notifications (falls back to console logging when SMTP credentials are not configured).

## Tech Stack

- **Backend:** Python, Flask (Blueprints & Application Factory), Werkzeug Security (`pbkdf2:sha256`), Gunicorn
- **Database:** SQLite (auto-initialized with schema and sample data on first run)
- **Data & Documents:** Pandas, Matplotlib, Seaborn, pdfplumber, python-docx, FPDF
- **Frontend:** HTML5, CSS3, Bootstrap 5, JavaScript, Chart.js

## Demo Access

When `DEMO_MODE` is enabled (default for portfolio evaluation), the `/login` page provides **1-click Quick Demo Access** buttons for **Super Admin**, **HR Manager**, **Project Manager**, and **Employee** portals—no manual credential entry required.

> **Note:** On free ephemeral hosting (e.g., Render free tier), the SQLite database and uploaded files reset to a clean seeded state whenever the service restarts.

## Local Setup

```bash
# 1. Clone the repository
git clone https://github.com/jiya-m-11/worksera.git
cd worksera

# 2. Create and activate a virtual environment
python -m venv venv
# Windows:
venv\Scripts\activate
# macOS/Linux:
# source venv/bin/activate

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment variables (optional)
cp .env.example .env

# 5. Run the application
python app.py
```

Open `http://127.0.0.1:5002` in your browser.

## Deploying on Render

- **Build Command:** `pip install -r requirements.txt`
- **Start Command:** `gunicorn --workers 1 --threads 4 --timeout 120 --bind 0.0.0.0:$PORT "app:create_app()"` (configured in `Procfile`)
- **Environment Variables:** Set `SECRET_KEY` (and optionally `MAIL_SERVER`, `MAIL_PORT`, `MAIL_USE_TLS`, `MAIL_USERNAME`, `MAIL_PASSWORD`).
