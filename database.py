import sqlite3
import hashlib
import os

DB_PATH = "placement_cell.db"

def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn

def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.executescript("""
        CREATE TABLE IF NOT EXISTS STUDENT (
            student_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            roll_no TEXT UNIQUE NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT,
            password TEXT NOT NULL,
            profile_pic TEXT,
            github TEXT,
            linkedin TEXT,
            resume TEXT,
            skills TEXT,
            description TEXT
        );

        CREATE TABLE IF NOT EXISTS COMPANY (
            company_id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            description TEXT,
            website_link TEXT,
            links_to INTEGER,
            location TEXT,
            skills_required TEXT,
            FOREIGN KEY (links_to) REFERENCES PLACEMENT_SEC(section_id)
        );

        CREATE TABLE IF NOT EXISTS PLACEMENT_SEC (
            section_id INTEGER PRIMARY KEY AUTOINCREMENT,
            section_name TEXT NOT NULL,
            email TEXT UNIQUE NOT NULL,
            phone TEXT,
            password TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS JOB (
            job_id INTEGER PRIMARY KEY AUTOINCREMENT,
            company_id INTEGER NOT NULL,
            section_id INTEGER NOT NULL,
            position TEXT NOT NULL,
            description TEXT,
            max_applicants INTEGER DEFAULT 100,
            pay_rate TEXT,
            post_date TEXT DEFAULT (DATE('now')),
            requirement TEXT,
            status TEXT DEFAULT 'Active',
            FOREIGN KEY (company_id) REFERENCES COMPANY(company_id),
            FOREIGN KEY (section_id) REFERENCES PLACEMENT_SEC(section_id)
        );

        CREATE TABLE IF NOT EXISTS APPLICATION (
            app_id INTEGER PRIMARY KEY AUTOINCREMENT,
            student_id INTEGER NOT NULL,
            job_id INTEGER NOT NULL,
            status TEXT DEFAULT 'Pending',
            applied_date TEXT DEFAULT (DATE('now')),
            FOREIGN KEY (student_id) REFERENCES STUDENT(student_id),
            FOREIGN KEY (job_id) REFERENCES JOB(job_id),
            UNIQUE(student_id, job_id)
        );
    """)

    # Insert default placement section admin if not exists
    cur.execute("SELECT COUNT(*) FROM PLACEMENT_SEC")
    if cur.fetchone()[0] == 0:
        cur.execute("""
            INSERT INTO PLACEMENT_SEC (section_name, email, phone, password)
            VALUES (?, ?, ?, ?)
        """, ("Main Placement Cell", "admin@placement.edu", "9999999999", hash_password("admin123")))

    # Insert sample companies
    cur.execute("SELECT COUNT(*) FROM COMPANY")
    if cur.fetchone()[0] == 0:
        companies = [
            ("Google", "Leading technology company specializing in internet services", "https://google.com", None, "Mountain View, CA", "Python, ML, Go, Java"),
            ("Microsoft", "Global technology corporation", "https://microsoft.com", None, "Redmond, WA", "C#, Azure, TypeScript, Python"),
            ("Amazon", "E-commerce and cloud computing giant", "https://amazon.com", None, "Seattle, WA", "Java, AWS, Python, Scala"),
            ("Infosys", "Leading IT services and consulting company", "https://infosys.com", None, "Bangalore, India", "Java, Python, .NET, SAP"),
            ("TCS", "Tata Consultancy Services - IT solutions", "https://tcs.com", None, "Mumbai, India", "Java, Python, Angular, DevOps"),
        ]
        cur.executemany("""
            INSERT INTO COMPANY (name, description, website_link, links_to, location, skills_required)
            VALUES (?, ?, ?, ?, ?, ?)
        """, companies)

    conn.commit()
    conn.close()

# ─── Auth ──────────────────────────────────────────────────────────────────────

def authenticate_student(email, password):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM STUDENT WHERE email=? AND password=?", (email, hash_password(password)))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None

def authenticate_admin(email, password):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM PLACEMENT_SEC WHERE email=? AND password=?", (email, hash_password(password)))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None

# ─── Student CRUD ──────────────────────────────────────────────────────────────

def register_student(name, roll_no, email, phone, password, github="", linkedin="", skills="", description=""):
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO STUDENT (name, roll_no, email, phone, password, github, linkedin, skills, description)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
        """, (name, roll_no, email, phone, hash_password(password), github, linkedin, skills, description))
        conn.commit()
        return True, "Registration successful!"
    except sqlite3.IntegrityError as e:
        return False, f"Error: {str(e)}"
    finally:
        conn.close()

def get_all_students():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM STUDENT")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows

def get_student_by_id(student_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM STUDENT WHERE student_id=?", (student_id,))
    row = cur.fetchone()
    conn.close()
    return dict(row) if row else None

def update_student(student_id, **kwargs):
    conn = get_connection()
    cur = conn.cursor()
    fields = ", ".join(f"{k}=?" for k in kwargs)
    values = list(kwargs.values()) + [student_id]
    cur.execute(f"UPDATE STUDENT SET {fields} WHERE student_id=?", values)
    conn.commit()
    conn.close()

def delete_student(student_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM APPLICATION WHERE student_id=?", (student_id,))
    cur.execute("DELETE FROM STUDENT WHERE student_id=?", (student_id,))
    conn.commit()
    conn.close()

# ─── Company CRUD ─────────────────────────────────────────────────────────────

def get_all_companies():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT * FROM COMPANY")
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows

def add_company(name, description, website_link, location, skills_required):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO COMPANY (name, description, website_link, location, skills_required)
        VALUES (?, ?, ?, ?, ?)
    """, (name, description, website_link, location, skills_required))
    conn.commit()
    conn.close()

def delete_company(company_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM JOB WHERE company_id=?", (company_id,))
    cur.execute("DELETE FROM COMPANY WHERE company_id=?", (company_id,))
    conn.commit()
    conn.close()

# ─── Job CRUD ─────────────────────────────────────────────────────────────────

def get_all_jobs():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT j.*, c.name as company_name, c.location, ps.section_name,
               (SELECT COUNT(*) FROM APPLICATION a WHERE a.job_id = j.job_id) as total_applications
        FROM JOB j
        JOIN COMPANY c ON j.company_id = c.company_id
        JOIN PLACEMENT_SEC ps ON j.section_id = ps.section_id
    """)
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows

def add_job(company_id, section_id, position, description, max_applicants, pay_rate, requirement):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO JOB (company_id, section_id, position, description, max_applicants, pay_rate, requirement)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (company_id, section_id, position, description, max_applicants, pay_rate, requirement))
    conn.commit()
    conn.close()

def update_job_status(job_id, status):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE JOB SET status=? WHERE job_id=?", (status, job_id))
    conn.commit()
    conn.close()

def delete_job(job_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("DELETE FROM APPLICATION WHERE job_id=?", (job_id,))
    cur.execute("DELETE FROM JOB WHERE job_id=?", (job_id,))
    conn.commit()
    conn.close()

# ─── Application CRUD ─────────────────────────────────────────────────────────

def apply_for_job(student_id, job_id):
    conn = get_connection()
    cur = conn.cursor()
    try:
        cur.execute("""
            INSERT INTO APPLICATION (student_id, job_id) VALUES (?, ?)
        """, (student_id, job_id))
        conn.commit()
        return True, "Application submitted successfully!"
    except sqlite3.IntegrityError:
        return False, "You have already applied for this job."
    finally:
        conn.close()

def get_student_applications(student_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT a.*, j.position, j.pay_rate, j.post_date, j.status as job_status,
               c.name as company_name, c.location
        FROM APPLICATION a
        JOIN JOB j ON a.job_id = j.job_id
        JOIN COMPANY c ON j.company_id = c.company_id
        WHERE a.student_id = ?
        ORDER BY a.applied_date DESC
    """, (student_id,))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows

def get_all_applications():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT a.*, s.name as student_name, s.roll_no, s.email as student_email,
               s.skills, j.position, c.name as company_name
        FROM APPLICATION a
        JOIN STUDENT s ON a.student_id = s.student_id
        JOIN JOB j ON a.job_id = j.job_id
        JOIN COMPANY c ON j.company_id = c.company_id
        ORDER BY a.applied_date DESC
    """)
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows

def update_application_status(app_id, status):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("UPDATE APPLICATION SET status=? WHERE app_id=?", (status, app_id))
    conn.commit()
    conn.close()

def get_job_applicants(job_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT a.*, s.name as student_name, s.roll_no, s.email as student_email,
               s.phone, s.skills, s.github, s.linkedin
        FROM APPLICATION a
        JOIN STUDENT s ON a.student_id = s.student_id
        WHERE a.job_id = ?
        ORDER BY a.applied_date DESC
    """, (job_id,))
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows

# ─── Dashboard Stats ───────────────────────────────────────────────────────────

def get_dashboard_stats():
    conn = get_connection()
    cur = conn.cursor()
    stats = {}
    cur.execute("SELECT COUNT(*) FROM STUDENT"); stats['total_students'] = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM COMPANY"); stats['total_companies'] = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM JOB WHERE status='Active'"); stats['active_jobs'] = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM APPLICATION"); stats['total_applications'] = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM APPLICATION WHERE status='Selected'"); stats['selected'] = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM APPLICATION WHERE status='Pending'"); stats['pending'] = cur.fetchone()[0]
    cur.execute("SELECT COUNT(*) FROM APPLICATION WHERE status='Rejected'"); stats['rejected'] = cur.fetchone()[0]
    conn.close()
    return stats

def get_placement_stats():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT c.name as company_name, COUNT(a.app_id) as applications,
               SUM(CASE WHEN a.status='Selected' THEN 1 ELSE 0 END) as selected
        FROM COMPANY c
        LEFT JOIN JOB j ON c.company_id = j.company_id
        LEFT JOIN APPLICATION a ON j.job_id = a.job_id
        GROUP BY c.company_id, c.name
        ORDER BY applications DESC LIMIT 10
    """)
    rows = [dict(r) for r in cur.fetchall()]
    conn.close()
    return rows
