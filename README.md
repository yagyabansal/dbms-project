# 🎓 PlacementHub — Campus Placement Cell Management System

A full-stack DBMS project built with **Streamlit** (frontend/backend) and **SQLite** (database),
designed from the ER diagram with a professional dark-themed UI.

---

## 🚀 Quick Start

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Run the App
```bash
streamlit run app.py
```

The app opens at `http://localhost:8501`

---

## 🔐 Login Credentials

### Admin (Placement Cell)
- **Email:** `admin@placement.edu`
- **Password:** `admin123`

### Student
- Register a new account from the login page

---

## 📦 Project Structure

```
placement_system/
├── app.py          # Main Streamlit application (UI + routing)
├── database.py     # SQLite ORM — all DB operations
├── requirements.txt
└── README.md
```

The SQLite database `placement_cell.db` is auto-created on first run.

---

## 🗃️ Database Schema (from ER Diagram)

| Table          | Description                              |
|----------------|------------------------------------------|
| STUDENT        | Student profiles (PK: student_id)        |
| COMPANY        | Partner companies (PK: company_id)       |
| PLACEMENT_SEC  | Admin/coordinator accounts (PK: section_id) |
| JOB            | Job postings (FK: company_id, section_id)|
| APPLICATION    | Student–Job applications (FK: student_id, job_id) |

### Relationships
- `STUDENT` → **applies** → `JOB` (M:N via APPLICATION)
- `PLACEMENT_SEC` → **manages** → `JOB` (1:N)
- `PLACEMENT_SEC` → **oversees** → `APPLICATION` (1:N)
- `COMPANY` → **posts** → `JOB` (1:N)
- `COMPANY` → **links to** → `PLACEMENT_SEC` (FK)

---

## ✨ Features

### Admin Portal
- 📊 Dashboard with live analytics and charts
- 👥 Student management (view, search, delete)
- 🏢 Company CRUD
- 💼 Job posting management (add, toggle status, delete)
- 📋 Application review (filter, update status per applicant)

### Student Portal
- 🔍 Browse & filter active job listings
- ✅ One-click job application with slot tracking
- 📋 Track application status (Pending / Selected / Rejected)
- 👤 Edit profile (skills, bio, GitHub, LinkedIn)

---

## 🎨 UI Design
- Dark theme with glassmorphism cards
- Syne + DM Sans typography
- Plotly interactive charts
- Color-coded status badges
- Fully responsive layout
