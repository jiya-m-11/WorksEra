import sqlite3
import os
from config import Config

# Helper to dictionary rows
def dict_factory(cursor, row):
    fields = [column[0] for column in cursor.description]
    return {key: value for key, value in zip(fields, row)}

def get_db_connection():
    """Creates and returns a connection to the SQLite database."""
    try:
        # Check if dir exists
        db_path = Config.SQLITE_DB_PATH
        if not os.path.exists(os.path.dirname(db_path)):
            os.makedirs(os.path.dirname(db_path))
            
        conn = sqlite3.connect(db_path, check_same_thread=False)
        conn.row_factory = dict_factory  # Use dictionary rows to match previous MySQL usage
        return conn
    except Exception as e:
        print(f"Error connecting to SQLite: {e}")
        return None

def ensure_demo_resumes():
    """Creates synthetic demo resume PDFs in static/uploads/resumes if missing."""
    resumes_dir = os.path.join(Config.UPLOAD_FOLDER, 'resumes')
    os.makedirs(resumes_dir, exist_ok=True)

    demo_resumes = [
        (
            'demo_priya_sharma_resume.pdf',
            [
                'Priya Sharma',
                'Email: priya.sharma.demo@example.com | Phone: +91-9876543210',
                'Target Role: Software Engineer',
                '',
                'SUMMARY',
                'Software Engineer with 3+ years of experience building scalable web applications,',
                'REST APIs, and microservices using Python, Flask, Django, JavaScript, and SQL.',
                '',
                'TECHNICAL SKILLS',
                'Languages & Frameworks: Python, Java, JavaScript, Flask, Django, Spring Boot, HTML, CSS',
                'Databases & Tools: SQL, Git, Docker, REST API, Microservices Architecture',
                '',
                'SOFT SKILLS',
                'Teamwork, Analytical Thinking, Time Management, Problem Solving',
                '',
                'EXPERIENCE',
                'Software Developer - TechNova Solutions (2023 - Present)',
                '- Designed RESTful APIs in Python and Flask backed by relational SQL databases.',
                '- Containerized services with Docker and collaborated via Git code reviews.',
            ],
        ),
        (
            'demo_arjun_patel_resume.pdf',
            [
                'Arjun Patel',
                'Email: arjun.patel.demo@example.com | Phone: +91-9876501234',
                'Target Role: UI/UX Designer',
                '',
                'SUMMARY',
                'UI/UX Designer specializing in user research, wireframing, interactive prototyping,',
                'and scalable design systems for SaaS and enterprise dashboards.',
                '',
                'DESIGN & TECHNICAL SKILLS',
                'Tools: Figma, Adobe XD, Sketch',
                'Core Skills: Wireframing, Prototyping, User Research, Usability Testing,',
                'Interaction Design, Design Systems, Information Architecture, User Flows,',
                'Responsive Design, Accessibility, Typography, Color Theory, Visual Design',
                '',
                'SOFT SKILLS',
                'Collaboration, Agile Methodologies, Design Thinking, Communication, Creativity, Empathy',
                '',
                'EXPERIENCE',
                'Product Designer - PixelCraft Studio (2023 - Present)',
                '- Built responsive design systems and interactive Figma prototypes for B2B apps.',
            ],
        ),
    ]

    try:
        from fpdf import FPDF
    except ImportError:
        return

    for filename, lines in demo_resumes:
        file_path = os.path.join(resumes_dir, filename)
        if os.path.exists(file_path):
            continue
        pdf = FPDF()
        pdf.add_page()
        pdf.set_font("Arial", size=11)
        for idx, line in enumerate(lines):
            if idx == 0:
                pdf.set_font("Arial", 'B', 15)
                pdf.cell(0, 10, txt=line, ln=1)
                pdf.set_font("Arial", size=11)
            else:
                pdf.cell(0, 7, txt=line, ln=1)
        pdf.output(file_path)

def ensure_db_initialized():
    """Initializes the SQLite database only if it does not exist or lacks core tables."""
    ensure_demo_resumes()
    db_path = Config.SQLITE_DB_PATH
    if not os.path.exists(db_path):
        init_db()
        return

    conn = get_db_connection()
    if conn:
        try:
            cursor = conn.cursor()
            cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='admin'")
            if not cursor.fetchone():
                cursor.close()
                conn.close()
                init_db()
                return
            cursor.close()
        finally:
            conn.close()

def init_db():
    """Initializes the database using schema.sql."""
    db_dir = os.path.dirname(os.path.abspath(__file__))
    conn = get_db_connection()
    if conn:
        try:
            with open(os.path.join(db_dir, 'schema.sql'), 'r') as f:
                cursor = conn.cursor()
                # SQLite executescript handles multiple statements
                cursor.executescript(f.read())

            archive_sql_path = os.path.join(db_dir, 'create_archive_table.sql')
            if os.path.exists(archive_sql_path):
                with open(archive_sql_path, 'r') as f:
                    cursor.executescript(f.read())
            
            # seed if empty
            cursor.execute("SELECT count(*) as cnt FROM admin")
            if cursor.fetchone()['cnt'] == 0:
                print("Seeding data...")
                # Insert manually adapted seed data for SQLite
                # Seed Admin, HR Manager, and Project Manager accounts
                try:
                    from werkzeug.security import generate_password_hash
                except ImportError:
                    generate_password_hash = None

                admin_accounts = [
                    ('admin', 'admin@worksera.com', 'admin123', 'Super Admin'),
                    ('HR Manager', 'hrmanager@worksera.com', 'hr123', 'HR Manager'),
                    ('Project Manager', 'pmanager@worksera.com', 'pm123', 'Project Manager'),
                ]
                for username, email, raw_pw, role in admin_accounts:
                    pw_hash = (
                        generate_password_hash(raw_pw, method='pbkdf2:sha256:10000')
                        if generate_password_hash
                        else "pbkdf2:sha256:600000$dummy$hash"
                    )
                    cursor.execute("""
                        INSERT INTO admin (username, email, password_hash, role) 
                        VALUES (?, ?, ?, ?)
                    """, (username, email, pw_hash, role))

                # Seed job roles and task templates
                print("Seeding job roles and task templates...")
                with open(os.path.join(db_dir, 'seed_job_roles.sql'), 'r') as f:
                    cursor.executescript(f.read())

                print("Seeding Employees (Alice, John, Jane) and Tasks...")
                
                # We need a valid hash for "User@123". Since we can't easily rely on imports in this standalone script without
                # complex path setup, we will assume the app context or just insert a known hash if possible.
                # However, to facilitate immediate login, we will use a placeholder and the user can reset, 
                employees = [
                    ('EMP001', 'Alice Johnson', 'alice@worksera.com', 'Alice@123', 'Software Engineer', 'Engineering', 1, '2023-01-15', 75000.00),
                    ('EMP002', 'John Doe', 'john.doe@example.com', 'John@123', 'Junior Developer', 'Engineering', 1, '2023-06-01', 50000.00),
                    ('EMP003', 'Jane Smith', 'jane.smith@example.com', 'Jane@123', 'HR Executive', 'Human Resources', 9, '2023-05-20', 60000.00)
                ]

                from werkzeug.security import generate_password_hash

                for emp in employees:
                    # Generate hash for specific password
                    try:
                        pw_hash = generate_password_hash(emp[3], method='pbkdf2:sha256:10000')
                    except:
                        pw_hash = "pbkdf2:sha256:600000$dummy$hash"

                    cursor.execute("""
                        INSERT INTO employees (user_id, full_name, email, password_hash, designation, department, job_role_id, joining_date, salary)
                        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
                    """, (emp[0], emp[1], emp[2], pw_hash, emp[4], emp[5], emp[6], emp[7], emp[8]))

                # Ensure synthetic demo resume PDFs exist on disk
                ensure_demo_resumes()

                # Generate Projects, Members, Logs, and Tasks (Last 30 Days)
                import random
                from datetime import datetime, timedelta

                today = datetime.now()

                projects_seed = [
                    ('Worksera Analytics Portal', 'Interactive executive KPI and workforce velocity dashboard.', 'Acme Corp', (today + timedelta(days=20)).strftime('%Y-%m-%d'), 'In Progress', 450000.00),
                    ('Enterprise HR Automation', 'Automated onboarding, probation tracking, and payroll engine.', 'NovaTech Ltd', (today + timedelta(days=35)).strftime('%Y-%m-%d'), 'Planning', 320000.00),
                    ('Mobile Onboarding Revamp', 'Responsive employee self-service and leave portal.', 'FinEdge Systems', (today - timedelta(days=5)).strftime('%Y-%m-%d'), 'Completed', 280000.00),
                ]
                project_ids = []
                for title, desc, client_name, proj_deadline, proj_status, budget in projects_seed:
                    cursor.execute("""
                        INSERT INTO projects (title, description, client_name, deadline, status, revenue_budget)
                        VALUES (?, ?, ?, ?, ?, ?)
                    """, (title, desc, client_name, proj_deadline, proj_status, budget))
                    project_ids.append(cursor.lastrowid)

                project_members_seed = [
                    (project_ids[0], 1, 'Lead Developer'),
                    (project_ids[0], 2, 'Frontend Developer'),
                    (project_ids[1], 1, 'Backend Architect'),
                    (project_ids[1], 3, 'HR Domain Consultant'),
                    (project_ids[2], 2, 'Software Developer'),
                    (project_ids[2], 3, 'Process Lead'),
                ]
                for pid, eid, role_in_proj in project_members_seed:
                    cursor.execute("""
                        INSERT INTO project_members (project_id, employee_id, role_in_project)
                        VALUES (?, ?, ?)
                    """, (pid, eid, role_in_proj))

                project_logs_seed = [
                    (project_ids[0], 'Status Update', 'Analytics API endpoints and Chart.js visualizations moved to QA.', 1, 'Project Manager'),
                    (project_ids[0], 'Contribution', 'Implemented SQL aggregation queries for department velocity metrics.', 1, 'Alice Johnson'),
                    (project_ids[1], 'Internal Note', 'Kickoff completed with NovaTech stakeholders; requirements locked.', 1, 'Project Manager'),
                    (project_ids[2], 'Status Update', 'Final mobile rollout signed off and delivered ahead of schedule.', 1, 'Project Manager'),
                ]
                for pid, log_type, content, cid, cname in project_logs_seed:
                    cursor.execute("""
                        INSERT INTO project_logs (project_id, log_type, content, created_by_id, created_by_name)
                        VALUES (?, ?, ?, ?, ?)
                    """, (pid, log_type, content, cid, cname))

                # IDs are 1, 2, 3 based on insertion order
                emp_ids = [1, 2, 3]
                priorities = ['High', 'Medium', 'Low']
                complexities = ['High', 'Medium', 'Low']
                titles = ['Fix Logic', 'Update UI', 'Write Reports', 'Client Meeting', 'Code Review', 'Database Optimization', 'Write Tests', 'Design Schema', 'Deploy App', 'Fix Bug #102']

                for emp_id in emp_ids:
                    for _ in range(30):
                        days_ago = random.randint(0, 30)
                        task_created = today - timedelta(days=days_ago)
                        deadline = task_created + timedelta(days=random.randint(1, 5))

                        if days_ago > 5:
                            status = random.choices(['Completed', 'In Progress', 'Pending'], weights=[70, 20, 10])[0]
                        else:
                            status = random.choices(['Pending', 'In Progress', 'Completed'], weights=[60, 30, 10])[0]

                        complexity = random.choice(complexities)
                        completed_at = (
                            (task_created + timedelta(hours=random.randint(4, 48))).strftime('%Y-%m-%d %H:%M:%S')
                            if status == 'Completed'
                            else None
                        )
                        proj_id = random.choice(project_ids + [None])

                        cursor.execute("""
                            INSERT INTO tasks (title, description, priority, complexity, deadline, status, assigned_to_id, assigned_by_id, project_id, created_at, completed_at)
                            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                        """, (
                            random.choice(titles),
                            "Seeded task for analytics.",
                            random.choice(priorities),
                            complexity,
                            deadline.strftime('%Y-%m-%d'),
                            status,
                            emp_id,
                            1,
                            proj_id,
                            task_created.strftime('%Y-%m-%d %H:%M:%S'),
                            completed_at
                        ))

                # Applicants: 2 pending with real synthetic PDFs for Resume Analyzer + 2 hired references
                cursor.execute("""
                    INSERT INTO applicants (full_name, email, phone, resume_path, applied_for_role_id, status) VALUES 
                    ('Priya Sharma', 'priya.sharma.demo@example.com', '9876543210', 'uploads/resumes/demo_priya_sharma_resume.pdf', 1, 'Applied'),
                    ('Arjun Patel', 'arjun.patel.demo@example.com', '9876501234', 'uploads/resumes/demo_arjun_patel_resume.pdf', 5, 'Applied'),
                    ('John Doe', 'john.doe@example.com', '1234567890', 'uploads/resumes/john_doe.pdf', 1, 'Hired'),
                    ('Jane Smith', 'jane.smith@example.com', '0987654321', 'uploads/resumes/jane_smith.pdf', 9, 'Hired')
                """)

                # Sample Leaves
                cursor.execute("""
                    INSERT INTO leaves (employee_id, leave_type, start_date, end_date, reason, status) VALUES
                    (1, 'Sick Leave', ?, ?, 'Seasonal fever and rest', 'Approved'),
                    (2, 'Casual Leave', ?, ?, 'Family function out of town', 'Pending'),
                    (3, 'Annual Leave', ?, ?, 'Planned vacation', 'Pending')
                """, (
                    (today - timedelta(days=10)).strftime('%Y-%m-%d'),
                    (today - timedelta(days=9)).strftime('%Y-%m-%d'),
                    (today + timedelta(days=3)).strftime('%Y-%m-%d'),
                    (today + timedelta(days=4)).strftime('%Y-%m-%d'),
                    (today + timedelta(days=12)).strftime('%Y-%m-%d'),
                    (today + timedelta(days=14)).strftime('%Y-%m-%d'),
                ))

                # Sample Probation Records
                cursor.execute("""
                    INSERT INTO probation (employee_id, start_date, end_date, status, remarks) VALUES
                    (2, ?, ?, 'Active', 'Mid-probation review on track.'),
                    (3, ?, ?, 'Confirmed', 'Strong HR operations onboarding performance.')
                """, (
                    (today - timedelta(days=60)).strftime('%Y-%m-%d'),
                    (today + timedelta(days=30)).strftime('%Y-%m-%d'),
                    (today - timedelta(days=120)).strftime('%Y-%m-%d'),
                    (today - timedelta(days=10)).strftime('%Y-%m-%d'),
                ))

                # Sample Enterprise Enquiries
                cursor.execute("""
                    INSERT INTO enterprise_enquiries (
                        company_name, contact_person, job_title, company_size, business_email,
                        phone_number, industry, project_type, budget_range, timeline,
                        requirement_description, current_tech, preferred_meeting, nda_required,
                        urgent_project, status, meeting_date, meeting_time, meeting_mode
                    ) VALUES
                    (
                        'Vertex FinTech Pvt Ltd', 'Meera Nair', 'VP Operations', '200-500',
                        'meera.nair@vertexfintech.example.com', '9820011223', 'FinTech',
                        'Custom HR & Payroll Suite', '10L - 25L', '3-6 Months',
                        'Looking to automate recruitment screening, probation workflows, and monthly payroll across 300 staff.',
                        'Legacy Excel + Tally', 'Video Call', 1, 1, 'New', NULL, NULL, NULL
                    ),
                    (
                        'CloudScale Logistics', 'Vikram Rao', 'CTO', '50-200',
                        'vikram.rao@cloudscale.example.com', '9811122334', 'Logistics',
                        'Workflow & Project Analytics', '5L - 10L', '1-3 Months',
                        'Need centralized project tracking, smart task allocation, and real-time burnout dashboards.',
                        'Jira + Google Sheets', 'Video Call', 0, 0, 'Meeting Scheduled', ?, '11:00 AM', 'Video Call'
                    )
                """, ((today + timedelta(days=3)).strftime('%Y-%m-%d'),))

                # Sample Payroll Records for previous 2 months (drives Payroll history & PM Analytics graphs)
                for months_back in (2, 1):
                    ref_date = (today.replace(day=1) - timedelta(days=28 * months_back))
                    m_str = ref_date.strftime('%m')
                    y_int = ref_date.year
                    for eid, annual_sal, hi, md, lo, score, bonus in [
                        (1, 75000.00, 4, 5, 3, 2.5, 500.00),
                        (2, 50000.00, 2, 4, 4, 1.8, 360.00),
                        (3, 60000.00, 3, 4, 2, 1.9, 380.00),
                    ]:
                        base_m = round(annual_sal / 12, 2)
                        pf = round(base_m * 0.12, 2)
                        final_sal = round(base_m + bonus - pf, 2)
                        cursor.execute("""
                            INSERT INTO payroll_records (
                                employee_id, month, year, base_salary, high_tasks_completed,
                                medium_tasks_completed, low_tasks_completed, performance_score,
                                bonus_amount, pf_deduction, final_salary, is_special_user
                            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, 0)
                        """, (eid, m_str, y_int, base_m, hi, md, lo, score, bonus, pf, final_sal))

                # Sample Archived Employee (drives Offboarding / Workforce Attrition chart)
                cursor.execute("""
                    INSERT INTO archived_employees (
                        original_employee_id, user_id, full_name, email, designation,
                        department, job_role_id, joining_date, offboarding_date, offboarding_reason, salary
                    ) VALUES (
                        99, 'EMP000', 'Rohan Verma', 'rohan.verma.demo@example.com', 'QA Engineer',
                        'Engineering', 4, ?, ?, 'Resigned', 55000.00
                    )
                """, (
                    (today - timedelta(days=240)).strftime('%Y-%m-%d'),
                    (today - timedelta(days=20)).strftime('%Y-%m-%d'),
                ))
                
            conn.commit()
            print("Database initialized successfully (SQLite).")
            
        except Exception as e:
            print(f"Error initializing DB: {e}")
        finally:
            conn.close()

if __name__ == '__main__':
    init_db()
