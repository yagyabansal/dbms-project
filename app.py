import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import database as db

# ─── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="PlacementHub | Campus Placement Cell",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ─── Initialize DB ────────────────────────────────────────────────────────────
db.init_db()

# ─── Custom CSS ───────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Syne:wght@400;500;600;700;800&family=DM+Sans:ital,wght@0,300;0,400;0,500;0,600;1,300&display=swap');

/* ── Root Variables ── */
:root {
    --primary: #0A84FF;
    --primary-dark: #0060D1;
    --primary-glow: rgba(10,132,255,0.18);
    --accent: #FF6B35;
    --accent-2: #30D158;
    --accent-3: #FFD60A;
    --bg-base: #09090F;
    --bg-card: #111118;
    --bg-card-2: #16161F;
    --bg-glass: rgba(17,17,24,0.85);
    --border: rgba(255,255,255,0.07);
    --border-active: rgba(10,132,255,0.5);
    --text-primary: #F0F0FF;
    --text-secondary: #8A8AA8;
    --text-muted: #55556A;
    --radius: 14px;
    --radius-sm: 8px;
    --shadow: 0 8px 32px rgba(0,0,0,0.5);
    --shadow-glow: 0 0 40px rgba(10,132,255,0.12);
}

/* ── Global Reset ── */
* { box-sizing: border-box; }

html, body, .stApp {
    background: var(--bg-base) !important;
    font-family: 'DM Sans', sans-serif !important;
    color: var(--text-primary) !important;
}

/* Background grid texture */
.stApp::before {
    content: '';
    position: fixed;
    inset: 0;
    background-image:
        linear-gradient(rgba(10,132,255,0.03) 1px, transparent 1px),
        linear-gradient(90deg, rgba(10,132,255,0.03) 1px, transparent 1px);
    background-size: 40px 40px;
    pointer-events: none;
    z-index: 0;
}

/* ── Sidebar ── */
[data-testid="stSidebar"] {
    background: var(--bg-card) !important;
    border-right: 1px solid var(--border) !important;
}

[data-testid="stSidebar"] .stMarkdown h1,
[data-testid="stSidebar"] .stMarkdown h2,
[data-testid="stSidebar"] .stMarkdown h3 {
    color: var(--text-primary) !important;
}

/* ── Typography ── */
h1, h2, h3, h4, h5 {
    font-family: 'Syne', sans-serif !important;
    color: var(--text-primary) !important;
    letter-spacing: -0.02em;
}

/* ── Cards ── */
.ph-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 24px;
    margin-bottom: 16px;
    transition: border-color 0.2s, box-shadow 0.2s;
}
.ph-card:hover {
    border-color: var(--border-active);
    box-shadow: var(--shadow-glow);
}

/* ── Stat Cards ── */
.stat-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 20px 24px;
    display: flex;
    flex-direction: column;
    gap: 6px;
    transition: all 0.2s;
    position: relative;
    overflow: hidden;
}
.stat-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0; right: 0;
    height: 2px;
    border-radius: var(--radius) var(--radius) 0 0;
}
.stat-card.blue::before { background: var(--primary); }
.stat-card.orange::before { background: var(--accent); }
.stat-card.green::before { background: var(--accent-2); }
.stat-card.yellow::before { background: var(--accent-3); }
.stat-card.purple::before { background: #BF5AF2; }
.stat-card.red::before { background: #FF453A; }

.stat-value {
    font-family: 'Syne', sans-serif;
    font-size: 2.2rem;
    font-weight: 800;
    line-height: 1;
    color: var(--text-primary);
}
.stat-label {
    font-size: 0.8rem;
    font-weight: 500;
    color: var(--text-secondary);
    text-transform: uppercase;
    letter-spacing: 0.08em;
}
.stat-icon {
    font-size: 1.4rem;
    margin-bottom: 4px;
}

/* ── Page Header ── */
.page-header {
    padding: 8px 0 28px;
    border-bottom: 1px solid var(--border);
    margin-bottom: 28px;
}
.page-header h1 {
    font-size: 2rem;
    font-weight: 800;
    margin: 0;
    background: linear-gradient(135deg, var(--text-primary) 0%, var(--text-secondary) 100%);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}
.page-header p {
    color: var(--text-secondary);
    margin: 6px 0 0;
    font-size: 0.95rem;
}

/* ── Logo ── */
.logo-block {
    display: flex;
    align-items: center;
    gap: 12px;
    padding: 8px 0 20px;
    border-bottom: 1px solid var(--border);
    margin-bottom: 20px;
}
.logo-icon {
    width: 38px; height: 38px;
    background: linear-gradient(135deg, var(--primary) 0%, #5856D6 100%);
    border-radius: 10px;
    display: flex; align-items: center; justify-content: center;
    font-size: 1.2rem;
}
.logo-text {
    font-family: 'Syne', sans-serif;
    font-size: 1.15rem;
    font-weight: 800;
    color: var(--text-primary);
    line-height: 1.1;
}
.logo-sub {
    font-size: 0.7rem;
    color: var(--text-muted);
    font-weight: 400;
    letter-spacing: 0.06em;
    text-transform: uppercase;
}

/* ── Nav Buttons ── */
.nav-user-card {
    background: var(--bg-card-2);
    border: 1px solid var(--border);
    border-radius: var(--radius-sm);
    padding: 12px 14px;
    margin-bottom: 16px;
}
.nav-user-role {
    font-size: 0.68rem;
    color: var(--primary);
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.1em;
}
.nav-user-name {
    font-family: 'Syne', sans-serif;
    font-size: 1rem;
    font-weight: 700;
    color: var(--text-primary);
}

/* ── Job Cards ── */
.job-card {
    background: var(--bg-card);
    border: 1px solid var(--border);
    border-radius: var(--radius);
    padding: 20px;
    margin-bottom: 12px;
    transition: all 0.2s;
}
.job-card:hover {
    border-color: rgba(10,132,255,0.3);
    transform: translateY(-1px);
}
.job-title {
    font-family: 'Syne', sans-serif;
    font-size: 1.05rem;
    font-weight: 700;
    color: var(--text-primary);
    margin: 0 0 4px;
}
.job-company {
    font-size: 0.85rem;
    color: var(--primary);
    font-weight: 500;
}
.job-meta {
    font-size: 0.8rem;
    color: var(--text-secondary);
    margin-top: 8px;
}

/* ── Status Badges ── */
.badge {
    display: inline-block;
    padding: 3px 10px;
    border-radius: 20px;
    font-size: 0.72rem;
    font-weight: 600;
    text-transform: uppercase;
    letter-spacing: 0.06em;
}
.badge-pending { background: rgba(255,214,10,0.15); color: #FFD60A; }
.badge-selected { background: rgba(48,209,88,0.15); color: #30D158; }
.badge-rejected { background: rgba(255,69,58,0.15); color: #FF453A; }
.badge-active { background: rgba(10,132,255,0.15); color: #0A84FF; }
.badge-closed { background: rgba(142,142,147,0.15); color: #8E8E93; }

/* ── Alert Boxes ── */
.alert {
    padding: 12px 16px;
    border-radius: var(--radius-sm);
    margin: 12px 0;
    font-size: 0.88rem;
    font-weight: 500;
}
.alert-info { background: rgba(10,132,255,0.1); border: 1px solid rgba(10,132,255,0.25); color: #5AC8FA; }
.alert-success { background: rgba(48,209,88,0.1); border: 1px solid rgba(48,209,88,0.25); color: #30D158; }
.alert-error { background: rgba(255,69,58,0.1); border: 1px solid rgba(255,69,58,0.25); color: #FF453A; }
.alert-warning { background: rgba(255,214,10,0.1); border: 1px solid rgba(255,214,10,0.25); color: #FFD60A; }

/* ── Streamlit Overrides ── */
.stButton button {
    background: var(--primary) !important;
    color: white !important;
    border: none !important;
    border-radius: var(--radius-sm) !important;
    font-family: 'DM Sans', sans-serif !important;
    font-weight: 600 !important;
    padding: 0.5rem 1.2rem !important;
    transition: all 0.2s !important;
}
.stButton button:hover {
    background: var(--primary-dark) !important;
    box-shadow: 0 4px 16px rgba(10,132,255,0.3) !important;
    transform: translateY(-1px) !important;
}

.stTextInput input, .stTextArea textarea, .stSelectbox select {
    background: var(--bg-card-2) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius-sm) !important;
    color: var(--text-primary) !important;
    font-family: 'DM Sans', sans-serif !important;
}
.stTextInput input:focus, .stTextArea textarea:focus {
    border-color: var(--primary) !important;
    box-shadow: 0 0 0 2px var(--primary-glow) !important;
}

.stSelectbox [data-baseweb="select"] {
    background: var(--bg-card-2) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius-sm) !important;
}

label, .stMarkdown p {
    color: var(--text-secondary) !important;
    font-size: 0.88rem !important;
}

.stDataFrame { border-radius: var(--radius) !important; }
.stDataFrame thead th {
    background: var(--bg-card-2) !important;
    color: var(--text-secondary) !important;
    font-family: 'DM Sans', sans-serif !important;
    font-size: 0.8rem !important;
    text-transform: uppercase !important;
    letter-spacing: 0.06em !important;
}
.stDataFrame tbody td {
    background: var(--bg-card) !important;
    color: var(--text-primary) !important;
    border-bottom: 1px solid var(--border) !important;
}

.stTab [data-baseweb="tab"] {
    font-family: 'DM Sans', sans-serif !important;
    color: var(--text-secondary) !important;
    font-weight: 500 !important;
}
.stTab [aria-selected="true"] {
    color: var(--primary) !important;
}

.stForm { background: transparent !important; }

[data-testid="stMetricValue"] {
    font-family: 'Syne', sans-serif !important;
    font-size: 2rem !important;
    font-weight: 800 !important;
    color: var(--text-primary) !important;
}
[data-testid="stMetricLabel"] {
    color: var(--text-secondary) !important;
    font-size: 0.8rem !important;
}

/* Hide Streamlit branding */
#MainMenu, footer, header { visibility: hidden; }

/* Divider */
hr { border-color: var(--border) !important; }

/* Number input */
.stNumberInput input {
    background: var(--bg-card-2) !important;
    border: 1px solid var(--border) !important;
    color: var(--text-primary) !important;
    border-radius: var(--radius-sm) !important;
}

/* Expander */
.streamlit-expanderHeader {
    background: var(--bg-card) !important;
    border: 1px solid var(--border) !important;
    border-radius: var(--radius-sm) !important;
    color: var(--text-primary) !important;
    font-family: 'DM Sans', sans-serif !important;
}

/* Radio */
.stRadio label { color: var(--text-primary) !important; }

/* Success / Error */
.stSuccess { background: rgba(48,209,88,0.1) !important; border-color: rgba(48,209,88,0.3) !important; }
.stError { background: rgba(255,69,58,0.1) !important; border-color: rgba(255,69,58,0.3) !important; }
.stWarning { background: rgba(255,214,10,0.1) !important; border-color: rgba(255,214,10,0.3) !important; }
.stInfo { background: rgba(10,132,255,0.1) !important; border-color: rgba(10,132,255,0.3) !important; }

</style>
""", unsafe_allow_html=True)

# ─── Session State Init ───────────────────────────────────────────────────────
if "logged_in" not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.role = None
    st.session_state.user = None
    st.session_state.page = "dashboard"

# ─── Helper: Sidebar Logo ─────────────────────────────────────────────────────
def render_logo():
    st.markdown("""
    <div class="logo-block">
        <div class="logo-icon">🎓</div>
        <div>
            <div class="logo-text">PlacementHub</div>
            <div class="logo-sub">Campus Placement Cell</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

def render_page_header(title, subtitle=""):
    st.markdown(f"""
    <div class="page-header">
        <h1>{title}</h1>
        {"<p>" + subtitle + "</p>" if subtitle else ""}
    </div>
    """, unsafe_allow_html=True)

def badge(text, type_="pending"):
    return f'<span class="badge badge-{type_.lower()}">{text}</span>'

def stat_card(icon, value, label, color="blue"):
    return f"""
    <div class="stat-card {color}">
        <div class="stat-icon">{icon}</div>
        <div class="stat-value">{value}</div>
        <div class="stat-label">{label}</div>
    </div>
    """

# ─── LOGIN PAGE ───────────────────────────────────────────────────────────────
def login_page():
    st.markdown("""
    <div style="max-width:480px;margin:60px auto 0;padding:0 16px">
        <div style="text-align:center;margin-bottom:40px">
            <div style="width:64px;height:64px;background:linear-gradient(135deg,#0A84FF,#5856D6);border-radius:18px;margin:0 auto 16px;display:flex;align-items:center;justify-content:center;font-size:1.8rem">🎓</div>
            <h1 style="font-family:Syne,sans-serif;font-size:2rem;font-weight:800;margin:0;background:linear-gradient(135deg,#F0F0FF,#8A8AA8);-webkit-background-clip:text;-webkit-text-fill-color:transparent;background-clip:text">PlacementHub</h1>
            <p style="color:#8A8AA8;margin:8px 0 0;font-size:0.95rem">Campus Placement Cell Management System</p>
        </div>
    </div>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1, 2, 1])
    with col2:
        role = st.radio("Login as", ["Student", "Placement Admin"], horizontal=True)
        st.markdown("")

        with st.form("login_form"):
            email = st.text_input("Email Address", placeholder="you@university.edu")
            password = st.text_input("Password", type="password", placeholder="••••••••")
            submitted = st.form_submit_button("Sign In →", use_container_width=True)

            if submitted:
                if not email or not password:
                    st.error("Please fill in all fields.")
                elif role == "Student":
                    user = db.authenticate_student(email, password)
                    if user:
                        st.session_state.logged_in = True
                        st.session_state.role = "student"
                        st.session_state.user = user
                        st.session_state.page = "dashboard"
                        st.rerun()
                    else:
                        st.error("Invalid credentials. Please try again.")
                else:
                    user = db.authenticate_admin(email, password)
                    if user:
                        st.session_state.logged_in = True
                        st.session_state.role = "admin"
                        st.session_state.user = user
                        st.session_state.page = "dashboard"
                        st.rerun()
                    else:
                        st.error("Invalid admin credentials.")

        st.markdown("""<div style="text-align:center;margin-top:16px">
            <p style="color:#55556A;font-size:0.85rem">Don't have an account?</p>
        </div>""", unsafe_allow_html=True)

        if st.button("Register as Student", use_container_width=True):
            st.session_state.page = "register"
            st.rerun()

        st.markdown("""<div style="margin-top:20px;padding:12px;background:rgba(10,132,255,0.08);border:1px solid rgba(10,132,255,0.2);border-radius:8px">
            <p style="color:#5AC8FA;font-size:0.8rem;margin:0;text-align:center">
                <strong>Demo Admin:</strong> admin@placement.edu / admin123
            </p>
        </div>""", unsafe_allow_html=True)

# ─── REGISTRATION PAGE ────────────────────────────────────────────────────────
def register_page():
    render_page_header("Create Account", "Join the campus placement system")

    col1, col2, col3 = st.columns([1, 3, 1])
    with col2:
        with st.form("register_form"):
            c1, c2 = st.columns(2)
            with c1:
                name = st.text_input("Full Name *", placeholder="John Doe")
                roll_no = st.text_input("Roll Number *", placeholder="CS2024001")
                email = st.text_input("Email *", placeholder="john@university.edu")
                phone = st.text_input("Phone", placeholder="+91 98765 43210")
            with c2:
                password = st.text_input("Password *", type="password")
                confirm_pwd = st.text_input("Confirm Password *", type="password")
                github = st.text_input("GitHub URL", placeholder="https://github.com/username")
                linkedin = st.text_input("LinkedIn URL", placeholder="https://linkedin.com/in/...")

            skills = st.text_input("Skills", placeholder="Python, React, Machine Learning, SQL...")
            description = st.text_area("About Yourself", placeholder="Brief bio about your background and goals...", height=80)

            submitted = st.form_submit_button("Create Account", use_container_width=True)

            if submitted:
                if not all([name, roll_no, email, password]):
                    st.error("Please fill all required fields marked with *")
                elif password != confirm_pwd:
                    st.error("Passwords do not match.")
                elif len(password) < 6:
                    st.error("Password must be at least 6 characters.")
                else:
                    ok, msg = db.register_student(name, roll_no, email, phone, password, github, linkedin, skills, description)
                    if ok:
                        st.success(msg + " Please login.")
                        st.session_state.page = "login"
                        st.rerun()
                    else:
                        st.error(msg)

        if st.button("← Back to Login"):
            st.session_state.page = "login"
            st.rerun()

# ─── ADMIN: DASHBOARD ─────────────────────────────────────────────────────────
def admin_dashboard():
    render_page_header("Admin Dashboard", "Overview of placement cell activities")

    stats = db.get_dashboard_stats()

    # Stat cards row 1
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(stat_card("👥", stats['total_students'], "Total Students", "blue"), unsafe_allow_html=True)
    with c2:
        st.markdown(stat_card("🏢", stats['total_companies'], "Companies", "orange"), unsafe_allow_html=True)
    with c3:
        st.markdown(stat_card("💼", stats['active_jobs'], "Active Jobs", "green"), unsafe_allow_html=True)
    with c4:
        st.markdown(stat_card("📋", stats['total_applications'], "Applications", "yellow"), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    c1, c2, c3 = st.columns(3)
    with c1:
        st.markdown(stat_card("✅", stats['selected'], "Selected", "green"), unsafe_allow_html=True)
    with c2:
        st.markdown(stat_card("⏳", stats['pending'], "Pending Review", "yellow"), unsafe_allow_html=True)
    with c3:
        st.markdown(stat_card("❌", stats['rejected'], "Rejected", "red"), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # Charts
    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="ph-card">', unsafe_allow_html=True)
        # Application status donut
        if stats['total_applications'] > 0:
            fig = go.Figure(data=[go.Pie(
                labels=['Selected', 'Pending', 'Rejected'],
                values=[stats['selected'], stats['pending'], stats['rejected']],
                hole=0.6,
                marker_colors=['#30D158', '#FFD60A', '#FF453A'],
                textfont_color='white',
            )])
            fig.update_layout(
                title=dict(text="Application Status Overview", font=dict(family="Syne", size=15, color="#F0F0FF")),
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(family="DM Sans", color="#8A8AA8"),
                legend=dict(font=dict(color="#8A8AA8")),
                height=300,
                margin=dict(l=10, r=10, t=40, b=10)
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.markdown('<div class="alert alert-info">No application data yet.</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="ph-card">', unsafe_allow_html=True)
        placement_data = db.get_placement_stats()
        if placement_data:
            df = pd.DataFrame(placement_data)
            fig = px.bar(
                df, x='company_name', y='applications',
                color='selected',
                color_continuous_scale=['#0A84FF', '#30D158'],
                labels={'company_name': 'Company', 'applications': 'Applications', 'selected': 'Selected'},
                title='Applications by Company'
            )
            fig.update_layout(
                paper_bgcolor='rgba(0,0,0,0)',
                plot_bgcolor='rgba(0,0,0,0)',
                font=dict(family="DM Sans", color="#8A8AA8"),
                title_font=dict(family="Syne", size=15, color="#F0F0FF"),
                xaxis=dict(tickangle=-30, gridcolor='rgba(255,255,255,0.05)'),
                yaxis=dict(gridcolor='rgba(255,255,255,0.05)'),
                height=300,
                margin=dict(l=10, r=10, t=40, b=10),
                coloraxis_showscale=False
            )
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.markdown('<div class="alert alert-info">No company data yet.</div>', unsafe_allow_html=True)
        st.markdown('</div>', unsafe_allow_html=True)

    # Recent applications
    st.markdown("### Recent Applications")
    apps = db.get_all_applications()
    if apps:
        df = pd.DataFrame(apps[:10])
        display_cols = ['app_id', 'student_name', 'roll_no', 'position', 'company_name', 'status', 'applied_date']
        st.dataframe(df[display_cols].rename(columns={
            'app_id': 'ID', 'student_name': 'Student', 'roll_no': 'Roll No',
            'position': 'Position', 'company_name': 'Company', 'status': 'Status', 'applied_date': 'Applied'
        }), use_container_width=True, hide_index=True)
    else:
        st.markdown('<div class="alert alert-info">No applications yet.</div>', unsafe_allow_html=True)


# ─── ADMIN: STUDENTS ──────────────────────────────────────────────────────────
def admin_students():
    render_page_header("Students", "Manage registered students")

    students = db.get_all_students()

    search = st.text_input("🔍 Search students", placeholder="Name, roll number, skills...")

    if search:
        s = search.lower()
        students = [st_ for st_ in students if
                    s in st_['name'].lower() or
                    s in st_['roll_no'].lower() or
                    s in (st_['skills'] or '').lower()]

    st.markdown(f"**{len(students)}** student(s) found")

    if not students:
        st.markdown('<div class="alert alert-info">No students found.</div>', unsafe_allow_html=True)
        return

    df = pd.DataFrame(students)
    display_cols = ['student_id', 'name', 'roll_no', 'email', 'phone', 'skills']
    available_cols = [c for c in display_cols if c in df.columns]
    st.dataframe(df[available_cols].rename(columns={
        'student_id': 'ID', 'name': 'Name', 'roll_no': 'Roll No',
        'email': 'Email', 'phone': 'Phone', 'skills': 'Skills'
    }), use_container_width=True, hide_index=True)

    st.markdown("---")
    st.markdown("### Student Details")

    student_options = {f"{s['name']} ({s['roll_no']})": s['student_id'] for s in students}
    selected_name = st.selectbox("Select Student", options=list(student_options.keys()))

    if selected_name:
        sid = student_options[selected_name]
        student = db.get_student_by_id(sid)

        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"""
            <div class="ph-card">
                <div class="job-title">{student['name']}</div>
                <div class="job-company">Roll No: {student['roll_no']}</div>
                <div class="job-meta">
                    📧 {student['email']}<br>
                    📱 {student.get('phone', 'N/A')}<br>
                    🔗 GitHub: {student.get('github', 'N/A')}<br>
                    💼 LinkedIn: {student.get('linkedin', 'N/A')}
                </div>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown(f"""
            <div class="ph-card">
                <div class="stat-label">Skills</div>
                <div style="color:var(--text-primary);margin-top:8px">{student.get('skills', 'Not specified')}</div>
                <div class="stat-label" style="margin-top:12px">About</div>
                <div style="color:var(--text-secondary);margin-top:8px;font-size:0.9rem">{student.get('description', 'No description provided')}</div>
            </div>
            """, unsafe_allow_html=True)

        apps = db.get_student_applications(sid)
        st.markdown(f"**Applications ({len(apps)})**")
        if apps:
            for app in apps:
                status_type = app['status'].lower()
                st.markdown(f"""
                <div class="job-card">
                    <div style="display:flex;justify-content:space-between;align-items:start">
                        <div>
                            <div class="job-title">{app['position']}</div>
                            <div class="job-company">{app['company_name']}</div>
                            <div class="job-meta">💰 {app.get('pay_rate','N/A')} &nbsp;·&nbsp; 📍 {app.get('location','N/A')} &nbsp;·&nbsp; 📅 {app['applied_date']}</div>
                        </div>
                        <span class="badge badge-{status_type}">{app['status']}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)

        if st.button("🗑️ Delete Student", type="secondary"):
            db.delete_student(sid)
            st.success("Student deleted.")
            st.rerun()


# ─── ADMIN: COMPANIES ─────────────────────────────────────────────────────────
def admin_companies():
    render_page_header("Companies", "Manage partner companies")

    tab1, tab2 = st.tabs(["📋 All Companies", "➕ Add Company"])

    with tab1:
        companies = db.get_all_companies()
        if not companies:
            st.markdown('<div class="alert alert-info">No companies registered yet.</div>', unsafe_allow_html=True)
        else:
            for c in companies:
                col1, col2 = st.columns([5, 1])
                with col1:
                    st.markdown(f"""
                    <div class="job-card">
                        <div class="job-title">🏢 {c['name']}</div>
                        <div class="job-company">{c.get('location','N/A')}</div>
                        <div class="job-meta">
                            {c.get('description','')[:120]}{'...' if len(c.get('description',''))>120 else ''}<br>
                            🌐 {c.get('website_link','N/A')}<br>
                            🛠️ Skills: {c.get('skills_required','N/A')}
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                with col2:
                    st.markdown("<br><br>", unsafe_allow_html=True)
                    if st.button("Delete", key=f"del_co_{c['company_id']}"):
                        db.delete_company(c['company_id'])
                        st.rerun()

    with tab2:
        with st.form("add_company"):
            c1, c2 = st.columns(2)
            with c1:
                name = st.text_input("Company Name *")
                location = st.text_input("Location *")
                website = st.text_input("Website URL")
            with c2:
                skills = st.text_input("Required Skills", placeholder="Python, Java, SQL...")
                description = st.text_area("Description", height=100)

            if st.form_submit_button("Add Company", use_container_width=True):
                if name and location:
                    db.add_company(name, description, website, location, skills)
                    st.success(f"Company '{name}' added successfully!")
                    st.rerun()
                else:
                    st.error("Name and location are required.")


# ─── ADMIN: JOBS ──────────────────────────────────────────────────────────────
def admin_jobs():
    render_page_header("Job Postings", "Manage job listings for students")

    tab1, tab2 = st.tabs(["📋 All Jobs", "➕ Post New Job"])

    with tab1:
        jobs = db.get_all_jobs()
        if not jobs:
            st.markdown('<div class="alert alert-info">No jobs posted yet.</div>', unsafe_allow_html=True)
        else:
            for j in jobs:
                status_color = "active" if j['status'] == 'Active' else "closed"
                col1, col2, col3 = st.columns([5, 1, 1])
                with col1:
                    st.markdown(f"""
                    <div class="job-card">
                        <div style="display:flex;justify-content:space-between;align-items:start">
                            <div>
                                <div class="job-title">{j['position']}</div>
                                <div class="job-company">{j['company_name']}</div>
                                <div class="job-meta">
                                    💰 {j.get('pay_rate','N/A')} &nbsp;·&nbsp; 📍 {j.get('location','N/A')} &nbsp;·&nbsp; 📅 {j['post_date']}<br>
                                    👥 Applicants: {j['total_applications']} / {j['max_applicants']}
                                </div>
                            </div>
                            <span class="badge badge-{status_color}">{j['status']}</span>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
                with col2:
                    st.markdown("<br><br>", unsafe_allow_html=True)
                    new_status = "Closed" if j['status'] == "Active" else "Active"
                    if st.button(f"{'Close' if j['status']=='Active' else 'Reopen'}", key=f"tog_j_{j['job_id']}"):
                        db.update_job_status(j['job_id'], new_status)
                        st.rerun()
                with col3:
                    st.markdown("<br><br>", unsafe_allow_html=True)
                    if st.button("Delete", key=f"del_j_{j['job_id']}"):
                        db.delete_job(j['job_id'])
                        st.rerun()

    with tab2:
        companies = db.get_all_companies()
        sections = [st.session_state.user]

        if not companies:
            st.markdown('<div class="alert alert-warning">Please add companies first.</div>', unsafe_allow_html=True)
            return

        with st.form("add_job"):
            c1, c2 = st.columns(2)
            with c1:
                company_map = {c['name']: c['company_id'] for c in companies}
                selected_co = st.selectbox("Company *", list(company_map.keys()))
                position = st.text_input("Job Position *", placeholder="Software Engineer")
                pay_rate = st.text_input("Pay Rate / CTC", placeholder="12 LPA / ₹1,00,000/month")
                max_app = st.number_input("Max Applicants", min_value=1, value=50)
            with c2:
                requirement = st.text_area("Requirements", placeholder="B.Tech CSE, 7+ CGPA, DSA skills...", height=80)
                description = st.text_area("Job Description", placeholder="Role responsibilities...", height=80)

            if st.form_submit_button("Post Job", use_container_width=True):
                if position and selected_co:
                    db.add_job(
                        company_map[selected_co],
                        st.session_state.user['section_id'],
                        position, description, max_app, pay_rate, requirement
                    )
                    st.success(f"Job '{position}' posted successfully!")
                    st.rerun()
                else:
                    st.error("Company and position are required.")


# ─── ADMIN: APPLICATIONS ──────────────────────────────────────────────────────
def admin_applications():
    render_page_header("Applications", "Review and manage student applications")

    jobs = db.get_all_jobs()
    if not jobs:
        st.markdown('<div class="alert alert-info">No jobs posted yet.</div>', unsafe_allow_html=True)
        return

    job_map = {f"{j['position']} @ {j['company_name']}": j['job_id'] for j in jobs}
    selected_job_label = st.selectbox("Select Job to Review", list(job_map.keys()))
    selected_job_id = job_map[selected_job_label]

    applicants = db.get_job_applicants(selected_job_id)
    st.markdown(f"**{len(applicants)}** applicant(s)")

    filter_status = st.selectbox("Filter by Status", ["All", "Pending", "Selected", "Rejected"])

    if filter_status != "All":
        applicants = [a for a in applicants if a['status'] == filter_status]

    if not applicants:
        st.markdown('<div class="alert alert-info">No applicants match the filter.</div>', unsafe_allow_html=True)
        return

    for app in applicants:
        status_type = app['status'].lower()
        with st.expander(f"👤 {app['student_name']} ({app['roll_no']}) — {badge(app['status'], status_type)}", expanded=False):
            col1, col2, col3 = st.columns([3, 2, 2])
            with col1:
                st.markdown(f"""
                **Email:** {app['student_email']}  
                **Phone:** {app.get('phone', 'N/A')}  
                **Applied:** {app['applied_date']}
                """)
            with col2:
                st.markdown(f"""
                **Skills:**  
                {app.get('skills', 'Not specified')}
                """)
                if app.get('github'):
                    st.markdown(f"🔗 [GitHub]({app['github']})")
                if app.get('linkedin'):
                    st.markdown(f"💼 [LinkedIn]({app['linkedin']})")
            with col3:
                new_status = st.selectbox(
                    "Update Status",
                    ["Pending", "Selected", "Rejected"],
                    index=["Pending", "Selected", "Rejected"].index(app['status']),
                    key=f"status_{app['app_id']}"
                )
                if st.button("Update", key=f"upd_{app['app_id']}"):
                    db.update_application_status(app['app_id'], new_status)
                    st.success("Status updated!")
                    st.rerun()


# ─── STUDENT: DASHBOARD ───────────────────────────────────────────────────────
def student_dashboard():
    student = st.session_state.user
    render_page_header(f"Welcome back, {student['name'].split()[0]}!", "Your placement journey at a glance")

    apps = db.get_student_applications(student['student_id'])
    jobs = db.get_all_jobs()

    pending = len([a for a in apps if a['status'] == 'Pending'])
    selected = len([a for a in apps if a['status'] == 'Selected'])
    rejected = len([a for a in apps if a['status'] == 'Rejected'])
    active_jobs = len([j for j in jobs if j['status'] == 'Active'])

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        st.markdown(stat_card("📋", len(apps), "Total Applied", "blue"), unsafe_allow_html=True)
    with c2:
        st.markdown(stat_card("⏳", pending, "Pending", "yellow"), unsafe_allow_html=True)
    with c3:
        st.markdown(stat_card("✅", selected, "Selected", "green"), unsafe_allow_html=True)
    with c4:
        st.markdown(stat_card("💼", active_jobs, "Open Positions", "orange"), unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    col1, col2 = st.columns([3, 2])

    with col1:
        st.markdown("### Recent Applications")
        if not apps:
            st.markdown('<div class="alert alert-info">You haven\'t applied to any jobs yet. Browse open positions!</div>', unsafe_allow_html=True)
        else:
            for app in apps[:5]:
                st.markdown(f"""
                <div class="job-card">
                    <div style="display:flex;justify-content:space-between;align-items:start">
                        <div>
                            <div class="job-title">{app['position']}</div>
                            <div class="job-company">{app['company_name']}</div>
                            <div class="job-meta">💰 {app.get('pay_rate','N/A')} &nbsp;·&nbsp; 📅 {app['applied_date']}</div>
                        </div>
                        <span class="badge badge-{app['status'].lower()}">{app['status']}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)

    with col2:
        st.markdown("### Your Profile")
        student_data = db.get_student_by_id(student['student_id'])
        st.markdown(f"""
        <div class="ph-card">
            <div style="width:48px;height:48px;background:linear-gradient(135deg,#0A84FF,#5856D6);border-radius:12px;display:flex;align-items:center;justify-content:center;font-size:1.4rem;margin-bottom:12px">👤</div>
            <div class="job-title">{student_data['name']}</div>
            <div class="job-company">{student_data['roll_no']}</div>
            <div class="job-meta" style="margin-top:10px">
                📧 {student_data['email']}<br>
                📱 {student_data.get('phone','N/A')}<br>
                🛠️ {student_data.get('skills','Not specified')[:80]}
            </div>
        </div>
        """, unsafe_allow_html=True)

        if selected > 0:
            st.markdown('<div class="alert alert-success">🎉 Congratulations! You have been selected by a company!</div>', unsafe_allow_html=True)


# ─── STUDENT: BROWSE JOBS ─────────────────────────────────────────────────────
def student_jobs():
    render_page_header("Browse Jobs", "Explore open positions matching your skills")

    jobs = db.get_all_jobs()
    active_jobs = [j for j in jobs if j['status'] == 'Active']

    search = st.text_input("🔍 Search positions", placeholder="Software Engineer, Data Analyst...")
    col1, col2 = st.columns(2)
    with col1:
        companies = list(set(j['company_name'] for j in active_jobs))
        co_filter = st.selectbox("Filter by Company", ["All"] + companies)
    with col2:
        loc_options = list(set(j.get('location', 'N/A') for j in active_jobs))
        loc_filter = st.selectbox("Filter by Location", ["All"] + loc_options)

    filtered = active_jobs
    if search:
        s = search.lower()
        filtered = [j for j in filtered if s in j['position'].lower() or s in (j.get('description') or '').lower()]
    if co_filter != "All":
        filtered = [j for j in filtered if j['company_name'] == co_filter]
    if loc_filter != "All":
        filtered = [j for j in filtered if j.get('location') == loc_filter]

    st.markdown(f"**{len(filtered)}** position(s) found")

    student_id = st.session_state.user['student_id']
    student_apps = db.get_student_applications(student_id)
    applied_job_ids = {a['job_id'] for a in student_apps}

    for j in filtered:
        already_applied = j['job_id'] in applied_job_ids
        slots_left = j['max_applicants'] - j['total_applications']

        col1, col2 = st.columns([5, 1])
        with col1:
            st.markdown(f"""
            <div class="job-card">
                <div style="display:flex;justify-content:space-between;align-items:start">
                    <div style="flex:1">
                        <div class="job-title">{j['position']}</div>
                        <div class="job-company">🏢 {j['company_name']} &nbsp;·&nbsp; 📍 {j.get('location','N/A')}</div>
                        <div class="job-meta" style="margin-top:8px">
                            💰 {j.get('pay_rate','N/A')} &nbsp;·&nbsp; 📅 Posted: {j['post_date']} &nbsp;·&nbsp; 
                            👥 {j['total_applications']}/{j['max_applicants']} applied<br>
                            📝 {(j.get('description') or 'No description provided')[:120]}
                        </div>
                        {"<div style='margin-top:8px'><span class='badge badge-active'>✓ Applied</span></div>" if already_applied else ""}
                        {"<div class='alert alert-warning' style='padding:6px 10px;margin-top:8px;font-size:0.78rem'>⚠️ Only " + str(slots_left) + " slots left!</div>" if 0 < slots_left <= 10 and not already_applied else ""}
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        with col2:
            st.markdown("<br><br>", unsafe_allow_html=True)
            if already_applied:
                st.button("Applied ✓", key=f"app_{j['job_id']}", disabled=True)
            elif slots_left <= 0:
                st.button("Full", key=f"app_{j['job_id']}", disabled=True)
            else:
                if st.button("Apply →", key=f"app_{j['job_id']}"):
                    ok, msg = db.apply_for_job(student_id, j['job_id'])
                    if ok:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)


# ─── STUDENT: MY APPLICATIONS ─────────────────────────────────────────────────
def student_applications():
    render_page_header("My Applications", "Track your application status")

    student_id = st.session_state.user['student_id']
    apps = db.get_student_applications(student_id)

    if not apps:
        st.markdown('<div class="alert alert-info">You haven\'t applied to any jobs yet. <a href="#">Browse open positions</a></div>', unsafe_allow_html=True)
        return

    filter_status = st.selectbox("Filter by Status", ["All", "Pending", "Selected", "Rejected"])
    filtered = apps if filter_status == "All" else [a for a in apps if a['status'] == filter_status]

    for app in filtered:
        st.markdown(f"""
        <div class="job-card">
            <div style="display:flex;justify-content:space-between;align-items:start">
                <div>
                    <div class="job-title">{app['position']}</div>
                    <div class="job-company">🏢 {app['company_name']}</div>
                    <div class="job-meta">
                        💰 {app.get('pay_rate','N/A')} &nbsp;·&nbsp; 📅 Applied: {app['applied_date']}
                    </div>
                </div>
                <span class="badge badge-{app['status'].lower()}">{app['status']}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)


# ─── STUDENT: PROFILE ─────────────────────────────────────────────────────────
def student_profile():
    render_page_header("My Profile", "Manage your information")

    student = db.get_student_by_id(st.session_state.user['student_id'])

    col1, col2 = st.columns([2, 3])
    with col1:
        st.markdown(f"""
        <div class="ph-card" style="text-align:center">
            <div style="width:80px;height:80px;background:linear-gradient(135deg,#0A84FF,#5856D6);border-radius:20px;margin:0 auto 16px;display:flex;align-items:center;justify-content:center;font-size:2.2rem">👤</div>
            <div class="job-title" style="font-size:1.2rem">{student['name']}</div>
            <div class="job-company">{student['roll_no']}</div>
            <div class="job-meta" style="margin-top:12px">{student['email']}</div>
        </div>
        """, unsafe_allow_html=True)

    with col2:
        with st.form("update_profile"):
            c1, c2 = st.columns(2)
            with c1:
                name = st.text_input("Full Name", value=student['name'])
                phone = st.text_input("Phone", value=student.get('phone', ''))
                github = st.text_input("GitHub URL", value=student.get('github', ''))
            with c2:
                linkedin = st.text_input("LinkedIn URL", value=student.get('linkedin', ''))
                skills = st.text_input("Skills", value=student.get('skills', ''))

            description = st.text_area("About Yourself", value=student.get('description', ''), height=80)

            if st.form_submit_button("Save Changes", use_container_width=True):
                db.update_student(
                    student['student_id'],
                    name=name, phone=phone, github=github,
                    linkedin=linkedin, skills=skills, description=description
                )
                # Update session
                st.session_state.user['name'] = name
                st.success("Profile updated successfully!")
                st.rerun()


# ─── SIDEBAR NAV ──────────────────────────────────────────────────────────────
def render_sidebar():
    with st.sidebar:
        render_logo()

        user = st.session_state.user
        role = st.session_state.role

        if role == "admin":
            st.markdown(f"""
            <div class="nav-user-card">
                <div class="nav-user-role">⚙️ Placement Admin</div>
                <div class="nav-user-name">{user['section_name']}</div>
            </div>
            """, unsafe_allow_html=True)

            nav_items = [
                ("📊", "Dashboard", "dashboard"),
                ("👥", "Students", "students"),
                ("🏢", "Companies", "companies"),
                ("💼", "Job Postings", "jobs"),
                ("📋", "Applications", "applications"),
            ]
        else:
            st.markdown(f"""
            <div class="nav-user-card">
                <div class="nav-user-role">🎓 Student</div>
                <div class="nav-user-name">{user['name']}</div>
            </div>
            """, unsafe_allow_html=True)

            nav_items = [
                ("📊", "Dashboard", "dashboard"),
                ("🔍", "Browse Jobs", "browse_jobs"),
                ("📋", "My Applications", "my_applications"),
                ("👤", "My Profile", "profile"),
            ]

        st.markdown("**Navigation**")
        for icon, label, page_key in nav_items:
            is_active = st.session_state.page == page_key
            btn_label = f"{icon} {label}"
            if st.button(btn_label, key=f"nav_{page_key}", use_container_width=True,
                         type="primary" if is_active else "secondary"):
                st.session_state.page = page_key
                st.rerun()

        st.markdown("---")
        if st.button("🚪 Sign Out", use_container_width=True):
            st.session_state.logged_in = False
            st.session_state.user = None
            st.session_state.role = None
            st.session_state.page = "login"
            st.rerun()

        st.markdown("""
        <div style="position:absolute;bottom:20px;left:20px;right:20px;text-align:center">
            <p style="color:#55556A;font-size:0.72rem;margin:0">PlacementHub v1.0<br>© 2025 Campus Placement Cell</p>
        </div>
        """, unsafe_allow_html=True)


# ─── MAIN ROUTER ──────────────────────────────────────────────────────────────
def main():
    if not st.session_state.logged_in:
        if st.session_state.page == "register":
            register_page()
        else:
            login_page()
        return

    render_sidebar()

    page = st.session_state.page
    role = st.session_state.role

    if role == "admin":
        if page == "dashboard":
            admin_dashboard()
        elif page == "students":
            admin_students()
        elif page == "companies":
            admin_companies()
        elif page == "jobs":
            admin_jobs()
        elif page == "applications":
            admin_applications()
        else:
            admin_dashboard()
    else:
        if page == "dashboard":
            student_dashboard()
        elif page == "browse_jobs":
            student_jobs()
        elif page == "my_applications":
            student_applications()
        elif page == "profile":
            student_profile()
        else:
            student_dashboard()


if __name__ == "__main__":
    main()
