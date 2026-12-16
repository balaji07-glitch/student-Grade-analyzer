"""
app.py - Premium Streamlit Frontend for Student Grade Analyzer
==============================================================
Project: Student Grade Analyzer
Tagline: Smart Academic Performance & Analytics Platform

This module handles:
- Dark futuristic SaaS UI styling (embedded CSS via st.markdown)
- Left sidebar navigation across 8 pages
- Session state & local CSV persistence orchestration
- Interactive Plotly charts with matching dark theme
- Student registration form with validation & celebratory balloons (>= 90%)
- Searchable/filterable student directory
- Gold/Silver/Bronze podium leaderboard with fair tie handling
- Deep academic analytics
- Individual report cards with PDF & TXT download
- CSV bulk import/export & explicit-consent sample data loader
"""

from __future__ import annotations

import html
import os
from datetime import datetime
from typing import Any

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

import analyzer

# ---------------------------------------------------------------------------
# Page Configuration (Must be the first Streamlit command)
# ---------------------------------------------------------------------------

st.set_page_config(
    page_title="Student Grade Analyzer | Academic Analytics Platform",
    page_icon="🎓",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# Constants & Navigation Definition
# ---------------------------------------------------------------------------

DATA_CSV_PATH: str = os.path.join("data", "students.csv")
REPORTS_DIR: str = "reports"

NAV_PAGES: list[tuple[str, str]] = [
    ("Dashboard", "📊"),
    ("Add Student", "➕"),
    ("All Students", "📋"),
    ("Rankings", "🏆"),
    ("Analytics", "📈"),
    ("Student Reports", "📄"),
    ("Import / Export", "🔄"),
    ("Settings", "⚙️"),
]

GRADE_COLORS: dict[str, str] = {
    "A+": "#06B6D4",
    "A": "#8B5CF6",
    "B": "#6366F1",
    "C": "#3B82F6",
    "D": "#F59E0B",
    "E": "#FB923C",
    "F": "#EF4444",
}

PLOTLY_PALETTE: list[str] = [
    "#8B5CF6",
    "#06B6D4",
    "#6366F1",
    "#22C55E",
    "#F59E0B",
    "#EC4899",
    "#EF4444",
]


# ---------------------------------------------------------------------------
# Embedded SaaS CSS Styling
# ---------------------------------------------------------------------------

def inject_custom_css() -> None:
    """Inject dark futuristic SaaS dashboard CSS using Streamlit's st.markdown."""
    st.markdown(
        """
        <style>
        @import url('https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700;800&display=swap');

        :root {
            --bg-main: #0B1020;
            --bg-secondary: #11182B;
            --bg-card: #161E35;
            --accent-primary: #8B5CF6;
            --accent-secondary: #6366F1;
            --accent-cyan: #06B6D4;
            --success: #22C55E;
            --warning: #F59E0B;
            --danger: #EF4444;
            --text-main: #F8FAFC;
            --text-muted: #94A3B8;
        }

        /* Global Background & Typography */
        html, body, [class*="css"], .stApp {
            font-family: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif !important;
            color: #F8FAFC;
        }

        .stApp {
            background:
                radial-gradient(circle at 15% 10%, rgba(139, 92, 246, 0.14) 0%, transparent 38%),
                radial-gradient(circle at 85% 15%, rgba(6, 182, 212, 0.11) 0%, transparent 35%),
                linear-gradient(180deg, #0B1020 0%, #090D1A 100%) !important;
        }

        .block-container {
            padding-top: 1.5rem !important;
            padding-bottom: 2.5rem !important;
            max-width: 1400px;
        }

        /* Sidebar Styling */
        [data-testid="stSidebar"] {
            background: linear-gradient(180deg, #11182B 0%, #0D1324 100%) !important;
            border-right: 1px solid rgba(139, 92, 246, 0.22) !important;
        }

        [data-testid="stSidebar"] .block-container {
            padding-top: 1.25rem !important;
        }

        /* Sidebar Navigation Buttons */
        [data-testid="stSidebar"] button[kind="secondary"] {
            background: rgba(22, 30, 53, 0.55) !important;
            border: 1px solid rgba(148, 163, 184, 0.12) !important;
            color: #CBD5E1 !important;
            border-radius: 12px !important;
            padding: 0.62rem 0.9rem !important;
            font-weight: 500 !important;
            justify-content: flex-start !important;
            transition: all 0.2s ease !important;
            margin-bottom: 0.25rem !important;
        }

        [data-testid="stSidebar"] button[kind="secondary"]:hover {
            background: rgba(139, 92, 246, 0.16) !important;
            border-color: rgba(139, 92, 246, 0.45) !important;
            color: #F8FAFC !important;
            transform: translateX(3px);
        }

        [data-testid="stSidebar"] button[kind="primary"] {
            background: linear-gradient(135deg, #8B5CF6 0%, #6366F1 100%) !important;
            border: 1px solid rgba(196, 181, 253, 0.4) !important;
            color: #FFFFFF !important;
            border-radius: 12px !important;
            padding: 0.62rem 0.9rem !important;
            font-weight: 600 !important;
            justify-content: flex-start !important;
            box-shadow: 0 6px 20px rgba(139, 92, 246, 0.35) !important;
            margin-bottom: 0.25rem !important;
        }

        /* Sidebar Brand Box */
        .sidebar-brand {
            background: linear-gradient(135deg, rgba(139, 92, 246, 0.18), rgba(6, 182, 212, 0.12));
            border: 1px solid rgba(139, 92, 246, 0.35);
            border-radius: 16px;
            padding: 1rem;
            margin-bottom: 1.25rem;
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.25);
        }

        .sidebar-brand-row {
            display: flex;
            align-items: center;
            gap: 0.75rem;
        }

        .sidebar-logo-box {
            width: 42px;
            height: 42px;
            border-radius: 12px;
            background: linear-gradient(135deg, #8B5CF6, #06B6D4);
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.25rem;
            font-weight: 800;
            color: #FFFFFF;
            box-shadow: 0 4px 14px rgba(139, 92, 246, 0.45);
            flex-shrink: 0;
        }

        .sidebar-brand-title {
            font-size: 0.96rem;
            font-weight: 700;
            color: #F8FAFC;
            line-height: 1.2;
        }

        .sidebar-brand-sub {
            font-size: 0.72rem;
            color: #94A3B8;
            margin-top: 2px;
        }

        .sidebar-section-label {
            font-size: 0.7rem;
            text-transform: uppercase;
            letter-spacing: 0.09em;
            color: #64748B;
            font-weight: 700;
            margin: 0.5rem 0 0.5rem 0.25rem;
        }

        /* Top Main Header Banner */
        .hero-header {
            background: linear-gradient(135deg, rgba(22, 30, 53, 0.92) 0%, rgba(17, 24, 43, 0.96) 100%);
            border: 1px solid rgba(139, 92, 246, 0.3);
            border-radius: 20px;
            padding: 1.35rem 1.75rem;
            margin-bottom: 1.5rem;
            box-shadow: 0 12px 32px rgba(0, 0, 0, 0.35), inset 0 1px 0 rgba(255, 255, 255, 0.06);
            backdrop-filter: blur(12px);
            display: flex;
            flex-wrap: wrap;
            align-items: center;
            justify-content: space-between;
            gap: 1rem;
        }

        .hero-title {
            font-size: 1.65rem;
            font-weight: 800;
            letter-spacing: -0.02em;
            background: linear-gradient(90deg, #F8FAFC 0%, #C4B5FD 55%, #67E8F9 100%);
            -webkit-background-clip: text;
            -webkit-text-fill-color: transparent;
            margin: 0;
            line-height: 1.2;
        }

        .hero-tagline {
            font-size: 0.9rem;
            color: #94A3B8;
            margin-top: 0.3rem;
            font-weight: 500;
        }

        .hero-welcome {
            font-size: 0.8rem;
            color: #A5B4FC;
            margin-top: 0.45rem;
        }

        .hero-right {
            display: flex;
            align-items: center;
            gap: 0.85rem;
            flex-wrap: wrap;
        }

        .hero-pill {
            background: rgba(11, 16, 32, 0.7);
            border: 1px solid rgba(99, 102, 241, 0.35);
            border-radius: 12px;
            padding: 0.48rem 0.85rem;
            font-size: 0.8rem;
            color: #E2E8F0;
            font-weight: 600;
        }

        .hero-pill-cyan {
            border-color: rgba(6, 182, 212, 0.4);
            color: #67E8F9;
        }

        .hero-pill-amber {
            border-color: rgba(245, 158, 11, 0.45);
            color: #FCD34D;
            background: rgba(245, 158, 11, 0.1);
        }

        .avatar-circle {
            width: 44px;
            height: 44px;
            border-radius: 50%;
            background: linear-gradient(135deg, #8B5CF6, #06B6D4);
            border: 2px solid rgba(248, 250, 252, 0.25);
            display: flex;
            align-items: center;
            justify-content: center;
            font-weight: 700;
            font-size: 0.92rem;
            color: #FFFFFF;
            box-shadow: 0 4px 16px rgba(6, 182, 212, 0.3);
        }

        /* Glassmorphism KPI Metric Cards */
        .kpi-card {
            background: linear-gradient(145deg, rgba(22, 30, 53, 0.88), rgba(17, 24, 43, 0.92));
            border: 1px solid rgba(139, 92, 246, 0.26);
            border-radius: 18px;
            padding: 1.15rem 1.25rem;
            backdrop-filter: blur(12px);
            box-shadow: 0 10px 28px rgba(0, 0, 0, 0.28);
            transition: transform 0.22s ease, border-color 0.22s ease, box-shadow 0.22s ease;
            height: 100%;
            min-height: 132px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
        }

        .kpi-card:hover {
            transform: translateY(-3px);
            border-color: rgba(6, 182, 212, 0.55);
            box-shadow: 0 14px 34px rgba(139, 92, 246, 0.22);
        }

        .kpi-top {
            display: flex;
            align-items: center;
            justify-content: space-between;
            margin-bottom: 0.6rem;
        }

        .kpi-label {
            font-size: 0.78rem;
            text-transform: uppercase;
            letter-spacing: 0.06em;
            color: #94A3B8;
            font-weight: 600;
        }

        .kpi-icon {
            width: 34px;
            height: 34px;
            border-radius: 10px;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 1.05rem;
            background: rgba(139, 92, 246, 0.16);
            border: 1px solid rgba(139, 92, 246, 0.3);
        }

        .kpi-value {
            font-size: 1.75rem;
            font-weight: 800;
            color: #F8FAFC;
            line-height: 1.15;
            letter-spacing: -0.02em;
        }

        .kpi-value-sm {
            font-size: 1.22rem;
            font-weight: 700;
            color: #F8FAFC;
            line-height: 1.25;
        }

        .kpi-sub {
            font-size: 0.78rem;
            color: #94A3B8;
            margin-top: 0.35rem;
        }

        /* Glass Panel Container */
        .glass-panel {
            background: rgba(22, 30, 53, 0.78);
            border: 1px solid rgba(139, 92, 246, 0.22);
            border-radius: 18px;
            padding: 1.25rem 1.4rem;
            backdrop-filter: blur(12px);
            box-shadow: 0 8px 26px rgba(0, 0, 0, 0.25);
            margin-bottom: 1.1rem;
        }

        .section-heading {
            font-size: 1.12rem;
            font-weight: 700;
            color: #F8FAFC;
            margin-bottom: 0.35rem;
            display: flex;
            align-items: center;
            gap: 0.5rem;
        }

        .section-caption {
            font-size: 0.84rem;
            color: #94A3B8;
            margin-bottom: 0.9rem;
        }

        /* Empty State */
        .empty-state-box {
            background: linear-gradient(145deg, rgba(22, 30, 53, 0.85), rgba(17, 24, 43, 0.92));
            border: 1px dashed rgba(139, 92, 246, 0.45);
            border-radius: 20px;
            padding: 2.75rem 1.75rem;
            text-align: center;
            margin: 1rem 0 1.5rem 0;
        }

        .empty-state-icon {
            font-size: 2.75rem;
            margin-bottom: 0.75rem;
        }

        .empty-state-title {
            font-size: 1.35rem;
            font-weight: 700;
            color: #F8FAFC;
            margin-bottom: 0.45rem;
        }

        .empty-state-text {
            font-size: 0.92rem;
            color: #94A3B8;
            max-width: 560px;
            margin: 0 auto;
            line-height: 1.55;
        }

        /* Badges */
        .badge {
            display: inline-block;
            padding: 0.22rem 0.62rem;
            border-radius: 8px;
            font-size: 0.76rem;
            font-weight: 700;
            letter-spacing: 0.02em;
        }

        .badge-pass {
            background: rgba(34, 197, 94, 0.16);
            color: #4ADE80;
            border: 1px solid rgba(34, 197, 94, 0.4);
        }

        .badge-fail {
            background: rgba(239, 68, 68, 0.16);
            color: #F87171;
            border: 1px solid rgba(239, 68, 68, 0.4);
        }

        .badge-sample {
            background: rgba(245, 158, 11, 0.15);
            color: #FBBF24;
            border: 1px solid rgba(245, 158, 11, 0.35);
        }

        /* Styled Table for All Students */
        .styled-table-wrap {
            overflow-x: auto;
            border-radius: 16px;
            border: 1px solid rgba(139, 92, 246, 0.22);
            background: rgba(17, 24, 43, 0.85);
            margin-top: 0.75rem;
        }

        table.sga-table {
            width: 100%;
            border-collapse: collapse;
            font-size: 0.88rem;
        }

        table.sga-table thead tr {
            background: linear-gradient(90deg, rgba(139, 92, 246, 0.24), rgba(99, 102, 241, 0.18));
            text-align: left;
        }

        table.sga-table th {
            padding: 0.85rem 1rem;
            color: #E2E8F0;
            font-weight: 700;
            font-size: 0.78rem;
            text-transform: uppercase;
            letter-spacing: 0.05em;
            border-bottom: 1px solid rgba(139, 92, 246, 0.25);
        }

        table.sga-table td {
            padding: 0.78rem 1rem;
            color: #F8FAFC;
            border-bottom: 1px solid rgba(148, 163, 184, 0.1);
            vertical-align: middle;
        }

        table.sga-table tbody tr:hover {
            background: rgba(139, 92, 246, 0.1);
        }

        /* Podium Cards for Rankings */
        .podium-card {
            background: linear-gradient(155deg, rgba(22, 30, 53, 0.94), rgba(11, 16, 32, 0.95));
            border-radius: 20px;
            padding: 1.35rem;
            text-align: center;
            backdrop-filter: blur(12px);
            transition: transform 0.22s ease;
            height: 100%;
        }

        .podium-card:hover {
            transform: translateY(-4px);
        }

        .podium-gold {
            border: 1.5px solid rgba(251, 191, 36, 0.7);
            box-shadow: 0 10px 30px rgba(245, 158, 11, 0.2);
        }

        .podium-silver {
            border: 1.5px solid rgba(203, 213, 225, 0.65);
            box-shadow: 0 10px 28px rgba(148, 163, 184, 0.15);
        }

        .podium-bronze {
            border: 1.5px solid rgba(217, 119, 6, 0.65);
            box-shadow: 0 10px 28px rgba(217, 119, 6, 0.16);
        }

        .progress-track {
            width: 100%;
            height: 9px;
            background: rgba(15, 23, 42, 0.9);
            border-radius: 999px;
            overflow: hidden;
            border: 1px solid rgba(148, 163, 184, 0.15);
            margin-top: 0.45rem;
        }

        .progress-fill {
            height: 100%;
            border-radius: 999px;
            background: linear-gradient(90deg, #8B5CF6, #06B6D4);
        }

        /* Report Card Container */
        .report-card {
            background: linear-gradient(160deg, rgba(22, 30, 53, 0.95), rgba(11, 16, 32, 0.98));
            border: 1px solid rgba(139, 92, 246, 0.4);
            border-radius: 22px;
            padding: 1.75rem;
            box-shadow: 0 16px 40px rgba(0, 0, 0, 0.35);
        }

        .report-banner {
            border-bottom: 1px solid rgba(148, 163, 184, 0.18);
            padding-bottom: 1rem;
            margin-bottom: 1.25rem;
            display: flex;
            flex-wrap: wrap;
            justify-content: space-between;
            align-items: center;
            gap: 1rem;
        }

        /* Streamlit Input & Form Polish */
        .stTextInput input, .stNumberInput input, .stSelectbox > div > div {
            background-color: #11182B !important;
            color: #F8FAFC !important;
            border-color: rgba(139, 92, 246, 0.3) !important;
            border-radius: 10px !important;
        }

        [data-testid="stForm"] {
            background: rgba(22, 30, 53, 0.72);
            border: 1px solid rgba(139, 92, 246, 0.25);
            border-radius: 18px;
            padding: 1.35rem;
        }

        /* Primary Main-Area Buttons */
        .stButton > button[kind="primary"], .stDownloadButton > button {
            background: linear-gradient(135deg, #8B5CF6 0%, #6366F1 100%) !important;
            color: #FFFFFF !important;
            border: none !important;
            border-radius: 11px !important;
            font-weight: 600 !important;
            box-shadow: 0 6px 18px rgba(139, 92, 246, 0.28) !important;
        }

        .stButton > button[kind="secondary"] {
            background: rgba(22, 30, 53, 0.9) !important;
            color: #E2E8F0 !important;
            border: 1px solid rgba(139, 92, 246, 0.32) !important;
            border-radius: 11px !important;
            font-weight: 600 !important;
        }

        /* Hide Streamlit default footer/menu noise while keeping sidebar toggle */
        #MainMenu {visibility: hidden;}
        footer {visibility: hidden;}
        </style>
        """,
        unsafe_allow_html=True,
    )


# ---------------------------------------------------------------------------
# Session State & Persistence Helpers
# ---------------------------------------------------------------------------

def init_session_state() -> None:
    """Initialize Streamlit session state safely without overwriting active data."""
    if "students" not in st.session_state:
        st.session_state.students = analyzer.load_students_from_csv(DATA_CSV_PATH)

    if "current_page" not in st.session_state:
        st.session_state.current_page = "Dashboard"

    if "form_counter" not in st.session_state:
        st.session_state.form_counter = 0

    if "last_added_student" not in st.session_state:
        st.session_state.last_added_student = None

    if "confirm_clear_all" not in st.session_state:
        st.session_state.confirm_clear_all = False


def sync_students_storage() -> None:
    """Save current session students list to local CSV storage."""
    analyzer.save_students_to_csv(st.session_state.students, DATA_CSV_PATH)


def load_demo_data_action() -> int:
    """
    Load demonstration sample students into session state on explicit user action.
    Skips any IDs that already exist so existing user data is never duplicated.
    Returns count of newly added demo students.
    """
    sample_records = analyzer.get_sample_students()
    existing_ids = {str(s.get("student_id", "")).strip().lower() for s in st.session_state.students}

    added_count = 0
    for rec in sample_records:
        sid = str(rec.get("student_id", "")).strip().lower()
        if sid not in existing_ids:
            st.session_state.students.append(rec)
            existing_ids.add(sid)
            added_count += 1

    sync_students_storage()
    return added_count


def clear_all_students_action() -> None:
    """Clear all student records from session state and local CSV storage."""
    st.session_state.students = []
    st.session_state.last_added_student = None
    st.session_state.confirm_clear_all = False
    sync_students_storage()


# ---------------------------------------------------------------------------
# UI Helper Components
# ---------------------------------------------------------------------------

def grade_badge_html(grade: str) -> str:
    """Return an HTML color-coded badge for a student grade."""
    color = GRADE_COLORS.get(grade, "#94A3B8")
    safe_grade = html.escape(str(grade))
    return (
        f'<span class="badge" style="background:{color}22; color:{color}; '
        f'border:1px solid {color}66;">{safe_grade}</span>'
    )


def result_badge_html(result: str) -> str:
    """Return an HTML color-coded badge for Pass or Fail."""
    if result == "Pass":
        return '<span class="badge badge-pass">PASS</span>'
    return '<span class="badge badge-fail">FAIL</span>'


def render_sidebar() -> None:
    """Render the left navigation sidebar with brand card and active gradient highlight."""
    with st.sidebar:
        st.markdown(
            f"""
            <div class="sidebar-brand">
                <div class="sidebar-brand-row">
                    <div class="sidebar-logo-box">🎓</div>
                    <div>
                        <div class="sidebar-brand-title">{html.escape(analyzer.APP_NAME)}</div>
                        <div class="sidebar-brand-sub">Academic SaaS v{html.escape(analyzer.APP_VERSION)}</div>
                    </div>
                </div>
            </div>
            <div class="sidebar-section-label">Navigation</div>
            """,
            unsafe_allow_html=True,
        )

        for page_name, icon in NAV_PAGES:
            is_active = st.session_state.current_page == page_name
            btn_type = "primary" if is_active else "secondary"
            if st.button(f"{icon}  {page_name}", key=f"nav_{page_name}", type=btn_type, use_container_width=True):
                st.session_state.current_page = page_name
                st.session_state.confirm_clear_all = False
                st.rerun()

        st.markdown("<hr style='border-color: rgba(148,163,184,0.14); margin: 1rem 0;'>", unsafe_allow_html=True)

        total_count = len(st.session_state.students)
        sample_count = sum(1 for s in st.session_state.students if s.get("is_sample", False))
        pass_summary = analyzer.calculate_pass_summary(st.session_state.students)

        st.markdown(
            f"""
            <div class="glass-panel" style="padding: 0.9rem 1rem; margin-bottom: 0;">
                <div class="sidebar-section-label" style="margin-top: 0;">Live Workspace</div>
                <div style="display:flex; justify-content:space-between; font-size:0.82rem; margin-bottom:0.35rem;">
                    <span style="color:#94A3B8;">Records</span>
                    <strong style="color:#F8FAFC;">{total_count}</strong>
                </div>
                <div style="display:flex; justify-content:space-between; font-size:0.82rem; margin-bottom:0.35rem;">
                    <span style="color:#94A3B8;">Pass Rate</span>
                    <strong style="color:#22C55E;">{pass_summary['pass_percentage']:.1f}%</strong>
                </div>
                <div style="display:flex; justify-content:space-between; font-size:0.82rem;">
                    <span style="color:#94A3B8;">Demo Rows</span>
                    <strong style="color:#FBBF24;">{sample_count}</strong>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )


def render_main_header() -> None:
    """Render the persistent premium SaaS header banner."""
    students = st.session_state.students
    student_count = len(students)
    sample_count = sum(1 for s in students if s.get("is_sample", False))
    current_date = datetime.now().strftime("%A, %d %b %Y")

    sample_pill = ""
    if sample_count > 0:
        sample_pill = f'<div class="hero-pill hero-pill-amber">Demo Data Active: {sample_count}</div>'

    st.markdown(
        f"""
        <div class="hero-header">
            <div>
                <h1 class="hero-title">{html.escape(analyzer.APP_NAME.upper())}</h1>
                <div class="hero-tagline">{html.escape(analyzer.APP_TAGLINE)}</div>
                <div class="hero-welcome">Welcome back, Academic Administrator — Monitor grades, rankings, and insights in real time.</div>
            </div>
            <div class="hero-right">
                <div class="hero-pill">📅 {html.escape(current_date)}</div>
                <div class="hero-pill hero-pill-cyan">👥 {student_count} Students</div>
                {sample_pill}
                <div class="avatar-circle" title="Academic Admin">AA</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_empty_state(context_title: str, context_text: str) -> None:
    """Render an attractive empty state with explicit-consent quick actions."""
    st.markdown(
        f"""
        <div class="empty-state-box">
            <div class="empty-state-icon">📊</div>
            <div class="empty-state-title">{html.escape(context_title)}</div>
            <div class="empty-state-text">{html.escape(context_text)}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    col_sp1, col_a, col_b, col_sp2 = st.columns([1.2, 1.5, 1.5, 1.2])
    with col_a:
        if st.button("➕ Register First Student", type="primary", use_container_width=True, key=f"empty_add_{st.session_state.current_page}"):
            st.session_state.current_page = "Add Student"
            st.rerun()
    with col_b:
        if st.button("✨ Load Demo Sample Data (12 Students)", type="secondary", use_container_width=True, key=f"empty_demo_{st.session_state.current_page}"):
            added = load_demo_data_action()
            st.toast(f"Loaded {added} demonstration student records.", icon="✨")
            st.rerun()


def style_plotly_fig(fig: go.Figure, height: int = 360) -> go.Figure:
    """Apply consistent dark futuristic SaaS styling to any Plotly chart."""
    fig.update_layout(
        height=height,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="Inter, sans-serif", color="#E2E8F0", size=12),
        margin=dict(l=16, r=16, t=42, b=18),
        legend=dict(
            bgcolor="rgba(17, 24, 43, 0.65)",
            bordercolor="rgba(139, 92, 246, 0.25)",
            borderwidth=1,
            font=dict(color="#E2E8F0", size=11),
        ),
        hoverlabel=dict(
            bgcolor="#11182B",
            bordercolor="#8B5CF6",
            font_color="#F8FAFC",
            font_family="Inter, sans-serif",
        ),
    )
    fig.update_xaxes(
        gridcolor="rgba(148, 163, 184, 0.1)",
        zerolinecolor="rgba(148, 163, 184, 0.15)",
        tickfont=dict(color="#94A3B8"),
        title_font=dict(color="#CBD5E1"),
    )
    fig.update_yaxes(
        gridcolor="rgba(148, 163, 184, 0.1)",
        zerolinecolor="rgba(148, 163, 184, 0.15)",
        tickfont=dict(color="#94A3B8"),
        title_font=dict(color="#CBD5E1"),
    )
    return fig


# ---------------------------------------------------------------------------
# Page 1: Dashboard
# ---------------------------------------------------------------------------

def page_dashboard() -> None:
    students = st.session_state.students
    if not students:
        render_empty_state(
            "No Academic Records Yet",
            "Your Student Grade Analyzer dashboard is ready. Add a student manually, import a CSV class roster, or load the 12-student demonstration dataset to preview all interactive charts.",
        )
        return

    ranked = analyzer.calculate_rankings(students)
    class_avg = analyzer.calculate_class_average(students)
    pass_summary = analyzer.calculate_pass_summary(students)
    topper = analyzer.get_topper(students)
    subject_stats = analyzer.calculate_subject_statistics(students)
    grade_dist = analyzer.calculate_grade_distribution(students)

    # Top 5 Metric Cards
    c1, c2, c3, c4, c5 = st.columns(5)

    with c1:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-top">
                    <span class="kpi-label">Total Students</span>
                    <span class="kpi-icon">👥</span>
                </div>
                <div class="kpi-value">{pass_summary['total_students']}</div>
                <div class="kpi-sub">Active registered profiles</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c2:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-top">
                    <span class="kpi-label">Class Average</span>
                    <span class="kpi-icon" style="background:rgba(6,182,212,0.16); border-color:rgba(6,182,212,0.35);">📊</span>
                </div>
                <div class="kpi-value" style="color:#67E8F9;">{class_avg:.2f}%</div>
                <div class="kpi-sub">Grade {html.escape(analyzer.calculate_grade(class_avg))} overall pace</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c3:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-top">
                    <span class="kpi-label">Pass Percentage</span>
                    <span class="kpi-icon" style="background:rgba(34,197,94,0.16); border-color:rgba(34,197,94,0.35);">✅</span>
                </div>
                <div class="kpi-value" style="color:#4ADE80;">{pass_summary['pass_percentage']:.1f}%</div>
                <div class="kpi-sub">{pass_summary['passed_count']} passed all subjects</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c4:
        st.markdown(
            f"""
            <div class="kpi-card">
                <div class="kpi-top">
                    <span class="kpi-label">Failed Students</span>
                    <span class="kpi-icon" style="background:rgba(239,68,68,0.16); border-color:rgba(239,68,68,0.35);">⚠️</span>
                </div>
                <div class="kpi-value" style="color:#F87171;">{pass_summary['failed_count']}</div>
                <div class="kpi-sub">{pass_summary['fail_percentage']:.1f}% below 35 in ≥1 subject</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    with c5:
        topper_name = html.escape(topper["name"]) if topper else "N/A"
        topper_avg = f"{topper['average']:.2f}% ({topper['grade']})" if topper else "—"
        st.markdown(
            f"""
            <div class="kpi-card" style="border-color: rgba(245,158,11,0.4);">
                <div class="kpi-top">
                    <span class="kpi-label">Topper</span>
                    <span class="kpi-icon" style="background:rgba(245,158,11,0.18); border-color:rgba(245,158,11,0.4);">🏆</span>
                </div>
                <div class="kpi-value-sm" style="color:#FDE68A;">{topper_name}</div>
                <div class="kpi-sub">{html.escape(topper_avg)}</div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<div style='height: 1.15rem;'></div>", unsafe_allow_html=True)

    # Row 1 Charts: Student Performance & Subject-wise Performance
    col_left, col_right = st.columns(2)

    with col_left:
        st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
        st.markdown('<div class="section-heading">📊 Student Performance Chart</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-caption">Average marks across registered students (sorted by standing)</div>', unsafe_allow_html=True)

        perf_df = pd.DataFrame(
            [
                {
                    "Student": s["name"],
                    "Student ID": s["student_id"],
                    "Average": s["average"],
                    "Total": s["total"],
                    "Grade": s["grade"],
                    "Result": s["result"],
                }
                for s in ranked
            ]
        )
        fig_perf = px.bar(
            perf_df,
            x="Student",
            y="Average",
            color="Result",
            color_discrete_map={"Pass": "#8B5CF6", "Fail": "#EF4444"},
            hover_data={"Student ID": True, "Total": True, "Grade": True, "Average": ":.2f"},
            text="Average",
        )
        fig_perf.update_traces(texttemplate="%{text:.1f}%", textposition="outside", marker_line_width=0)
        fig_perf.update_yaxes(range=[0, 112], title="Average (%)")
        fig_perf.update_xaxes(title="", tickangle=-25)
        style_plotly_fig(fig_perf, height=365)
        st.plotly_chart(fig_perf, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with col_right:
        st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
        st.markdown('<div class="section-heading">📚 Subject-Wise Performance</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-caption">Class average, highest, and lowest marks across all 5 subjects</div>', unsafe_allow_html=True)

        sub_rows = [
            {
                "Subject": sub,
                "Average": subject_stats[sub]["average"],
                "Highest": subject_stats[sub]["highest"],
                "Lowest": subject_stats[sub]["lowest"],
            }
            for sub in analyzer.SUBJECTS
        ]
        sub_df = pd.DataFrame(sub_rows)

        fig_sub = go.Figure()
        fig_sub.add_trace(
            go.Bar(
                name="Average",
                x=sub_df["Subject"],
                y=sub_df["Average"],
                marker_color="#06B6D4",
                text=sub_df["Average"].round(1),
                textposition="outside",
            )
        )
        fig_sub.add_trace(
            go.Bar(
                name="Highest",
                x=sub_df["Subject"],
                y=sub_df["Highest"],
                marker_color="#8B5CF6",
            )
        )
        fig_sub.add_trace(
            go.Bar(
                name="Lowest",
                x=sub_df["Subject"],
                y=sub_df["Lowest"],
                marker_color="#F59E0B",
            )
        )
        fig_sub.add_hline(
            y=analyzer.PASS_MARK,
            line_dash="dot",
            line_color="#EF4444",
            annotation_text="Pass Mark (35)",
            annotation_position="top right",
        )
        fig_sub.update_layout(barmode="group")
        fig_sub.update_yaxes(range=[0, 112], title="Marks (0–100)")
        style_plotly_fig(fig_sub, height=365)
        st.plotly_chart(fig_sub, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    # Row 2 Charts: Grade Distribution Donut & Pass vs Fail Donut
    col_d1, col_d2 = st.columns(2)

    with col_d1:
        st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
        st.markdown('<div class="section-heading">🎯 Grade Distribution</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-caption">Proportion of students across A+ through F grades</div>', unsafe_allow_html=True)

        non_zero_grades = [(g, c) for g, c in grade_dist.items() if c > 0]
        gd_df = pd.DataFrame(non_zero_grades, columns=["Grade", "Students"])
        fig_grade = px.pie(
            gd_df,
            names="Grade",
            values="Students",
            hole=0.58,
            color="Grade",
            color_discrete_map=GRADE_COLORS,
        )
        fig_grade.update_traces(
            textinfo="label+percent",
            textfont_color="#F8FAFC",
            marker=dict(line=dict(color="#0B1020", width=2)),
        )
        style_plotly_fig(fig_grade, height=340)
        st.plotly_chart(fig_grade, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with col_d2:
        st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
        st.markdown('<div class="section-heading">⚖️ Pass vs Fail Analysis</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-caption">Strict pass evaluation (≥ 35 marks required in all 5 subjects)</div>', unsafe_allow_html=True)

        pf_rows = []
        if pass_summary["passed_count"] > 0:
            pf_rows.append({"Status": "Pass", "Count": pass_summary["passed_count"]})
        if pass_summary["failed_count"] > 0:
            pf_rows.append({"Status": "Fail", "Count": pass_summary["failed_count"]})

        pf_df = pd.DataFrame(pf_rows)
        fig_pf = px.pie(
            pf_df,
            names="Status",
            values="Count",
            hole=0.58,
            color="Status",
            color_discrete_map={"Pass": "#22C55E", "Fail": "#EF4444"},
        )
        fig_pf.update_traces(
            textinfo="label+value+percent",
            textfont_color="#F8FAFC",
            marker=dict(line=dict(color="#0B1020", width=2)),
        )
        style_plotly_fig(fig_pf, height=340)
        st.plotly_chart(fig_pf, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    # Row 3 Chart: Performance Overview vs Class Average
    st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">📈 Performance Overview — Student Averages vs Class Average</div>', unsafe_allow_html=True)
    st.markdown(
        f'<div class="section-caption">Comparing every student against the class benchmark of {class_avg:.2f}%</div>',
        unsafe_allow_html=True,
    )

    overview_df = pd.DataFrame(
        [
            {
                "Student": f"{s['name']} ({s['student_id']})",
                "Average": s["average"],
                "Delta": round(s["average"] - class_avg, 2),
                "Standing": "Above / At Class Avg" if s["average"] >= class_avg else "Below Class Avg",
            }
            for s in ranked
        ]
    )

    fig_overview = px.bar(
        overview_df,
        x="Student",
        y="Average",
        color="Standing",
        color_discrete_map={"Above / At Class Avg": "#06B6D4", "Below Class Avg": "#6366F1"},
        hover_data={"Delta": "+.2f", "Average": ":.2f"},
    )
    fig_overview.add_hline(
        y=class_avg,
        line_dash="dash",
        line_color="#F59E0B",
        line_width=2.5,
        annotation_text=f"Class Average: {class_avg:.2f}%",
        annotation_position="top left",
    )
    fig_overview.update_yaxes(range=[0, 108], title="Average (%)")
    fig_overview.update_xaxes(title="", tickangle=-22)
    style_plotly_fig(fig_overview, height=360)
    st.plotly_chart(fig_overview, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Page 2: Add Student
# ---------------------------------------------------------------------------

def page_add_student() -> None:
    st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">➕ Student Registration & Marks Entry</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-caption">Enter student academic details and subject marks (0–100). Averages, grades, and pass/fail status are computed automatically.</div>',
        unsafe_allow_html=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)

    fc = st.session_state.form_counter

    with st.form(key=f"add_student_form_{fc}"):
        col1, col2 = st.columns(2)
        with col1:
            student_name = st.text_input(
                "Student Name *",
                placeholder="e.g., Aarav Sharma",
                key=f"input_name_{fc}",
            )
            department = st.selectbox(
                "Department *",
                options=analyzer.DEPARTMENTS,
                key=f"input_dept_{fc}",
            )
        with col2:
            student_id = st.text_input(
                "Student ID *",
                placeholder="e.g., SGA-201",
                key=f"input_id_{fc}",
            )
            semester = st.selectbox(
                "Year / Semester *",
                options=analyzer.SEMESTERS,
                key=f"input_sem_{fc}",
            )

        st.markdown("<hr style='border-color: rgba(148,163,184,0.15); margin: 0.9rem 0;'>", unsafe_allow_html=True)
        st.markdown("**Subject Marks (0 to 100)** — *Minimum 35 required in each subject to pass*")

        m_col1, m_col2, m_col3, m_col4, m_col5 = st.columns(5)
        with m_col1:
            maths = st.number_input("Maths *", min_value=0.0, max_value=100.0, value=0.0, step=1.0, key=f"input_maths_{fc}")
        with m_col2:
            physics = st.number_input("Physics *", min_value=0.0, max_value=100.0, value=0.0, step=1.0, key=f"input_physics_{fc}")
        with m_col3:
            chemistry = st.number_input("Chemistry *", min_value=0.0, max_value=100.0, value=0.0, step=1.0, key=f"input_chem_{fc}")
        with m_col4:
            english = st.number_input("English *", min_value=0.0, max_value=100.0, value=0.0, step=1.0, key=f"input_eng_{fc}")
        with m_col5:
            cs = st.number_input("Computer Science *", min_value=0.0, max_value=100.0, value=0.0, step=1.0, key=f"input_cs_{fc}")

        submitted = st.form_submit_button("✅ Register Student & Calculate Results", type="primary", use_container_width=True)

    if submitted:
        raw_marks = {
            "Maths": maths,
            "Physics": physics,
            "Chemistry": chemistry,
            "English": english,
            "Computer Science": cs,
        }
        ok_student, student_errors = analyzer.validate_student(
            student_id=student_id,
            name=student_name,
            department=department,
            semester=semester,
            existing_students=st.session_state.students,
        )
        ok_marks, marks_errors, cleaned_marks = analyzer.validate_marks(raw_marks)

        all_errors = student_errors + marks_errors
        if all_errors:
            for err in all_errors:
                st.error(err)
        else:
            new_record = analyzer.build_student_record(
                student_id=student_id,
                name=student_name,
                department=department,
                semester=semester,
                marks=cleaned_marks,
                is_sample=False,
            )
            st.session_state.students.append(new_record)
            sync_students_storage()
            st.session_state.last_added_student = new_record
            st.session_state.form_counter += 1
            st.rerun()

    # Display last added student confirmation & celebratory balloons if average >= 90
    if st.session_state.last_added_student:
        rec = st.session_state.last_added_student
        st.success(f"Student **{rec['name']}** (`{rec['student_id']}`) has been successfully registered!")
        if rec["average"] >= 90.0:
            st.balloons()
            st.info(f"🎉 Outstanding Achievement! {rec['name']} scored an average of {rec['average']:.2f}% (Grade A+)!")

        failed_text = ", ".join(rec["failed_subjects"]) if rec["failed_subjects"] else "None"
        st.markdown(
            f"""
            <div class="glass-panel" style="margin-top: 0.75rem;">
                <div class="section-heading">🧾 Instant Calculation Summary</div>
                <div style="display:grid; grid-template-columns: repeat(auto-fit, minmax(170px, 1fr)); gap: 0.9rem; margin-top: 0.8rem;">
                    <div><span style="color:#94A3B8; font-size:0.8rem;">Total Marks</span><br><strong style="font-size:1.25rem;">{rec['total']:.2f} / 500</strong></div>
                    <div><span style="color:#94A3B8; font-size:0.8rem;">Average</span><br><strong style="font-size:1.25rem; color:#67E8F9;">{rec['average']:.2f}%</strong></div>
                    <div><span style="color:#94A3B8; font-size:0.8rem;">Grade</span><br>{grade_badge_html(rec['grade'])}</div>
                    <div><span style="color:#94A3B8; font-size:0.8rem;">Result</span><br>{result_badge_html(rec['result'])}</div>
                    <div><span style="color:#94A3B8; font-size:0.8rem;">Failed Subjects</span><br><strong style="color:#FCA5A5;">{html.escape(failed_text)}</strong></div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
        if st.button("Dismiss Summary", key="dismiss_last_added"):
            st.session_state.last_added_student = None
            st.rerun()


# ---------------------------------------------------------------------------
# Page 3: All Students
# ---------------------------------------------------------------------------

def page_all_students() -> None:
    students = st.session_state.students
    if not students:
        render_empty_state(
            "No Registered Students Found",
            "Add students or import a CSV roster to browse, search, filter, and inspect full student records.",
        )
        return

    ranked = analyzer.calculate_rankings(students)

    st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">📋 Student Directory & Filters</div>', unsafe_allow_html=True)

    f1, f2, f3, f4, f5 = st.columns([2, 1.4, 1.1, 1.1, 1.4])
    with f1:
        search_query = st.text_input("Search by Name or Student ID", placeholder="Type name or ID...")
    with f2:
        dept_options = ["All"] + sorted({s["department"] for s in ranked})
        selected_dept = st.selectbox("Department", dept_options)
    with f3:
        selected_grade = st.selectbox("Grade", ["All"] + analyzer.GRADE_ORDER)
    with f4:
        selected_result = st.selectbox("Result", ["All", "Pass", "Fail"])
    with f5:
        sort_by = st.selectbox(
            "Sort By",
            ["Average (High → Low)", "Average (Low → High)", "Total Marks (High → Low)", "Total Marks (Low → High)"],
        )
    st.markdown("</div>", unsafe_allow_html=True)

    # Apply search & filters
    filtered: list[dict[str, Any]] = []
    q = search_query.strip().lower()
    for s in ranked:
        if q:
            if q not in s["name"].lower() and q not in s["student_id"].lower():
                continue
        if selected_dept != "All" and s["department"] != selected_dept:
            continue
        if selected_grade != "All" and s["grade"] != selected_grade:
            continue
        if selected_result != "All" and s["result"] != selected_result:
            continue
        filtered.append(s)

    # Apply sort
    if sort_by == "Average (High → Low)":
        filtered.sort(key=lambda x: (-x["average"], x["rank"]))
    elif sort_by == "Average (Low → High)":
        filtered.sort(key=lambda x: (x["average"], -x["rank"]))
    elif sort_by == "Total Marks (High → Low)":
        filtered.sort(key=lambda x: (-x["total"], x["rank"]))
    elif sort_by == "Total Marks (Low → High)":
        filtered.sort(key=lambda x: (x["total"], -x["rank"]))

    st.caption(f"Showing **{len(filtered)}** of **{len(ranked)}** registered students.")

    if not filtered:
        st.warning("No students match the selected search or filter criteria.")
        return

    # Color-coded HTML table
    rows_html = []
    for s in filtered:
        sample_tag = ' <span class="badge badge-sample">DEMO</span>' if s.get("is_sample") else ""
        rows_html.append(
            f"<tr>"
            f"<td><strong>#{s['rank']}</strong></td>"
            f"<td><code>{html.escape(s['student_id'])}</code></td>"
            f"<td><strong>{html.escape(s['name'])}</strong>{sample_tag}</td>"
            f"<td>{html.escape(s['department'])}</td>"
            f"<td>{s['total']:.2f} / 500</td>"
            f"<td><strong>{s['average']:.2f}%</strong></td>"
            f"<td>{grade_badge_html(s['grade'])}</td>"
            f"<td>{result_badge_html(s['result'])}</td>"
            f"</tr>"
        )

    table_html = (
        '<div class="styled-table-wrap"><table class="sga-table">'
        "<thead><tr>"
        "<th>Rank</th><th>Student ID</th><th>Student Name</th><th>Department</th>"
        "<th>Total Marks</th><th>Average</th><th>Grade</th><th>Result</th>"
        "</tr></thead>"
        f"<tbody>{''.join(rows_html)}</tbody></table></div>"
    )
    st.markdown(table_html, unsafe_allow_html=True)

    st.markdown("<div style='height: 1.25rem;'></div>", unsafe_allow_html=True)

    # Individual Student Detail Inspector & Delete Action
    st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">🔍 Individual Student Details</div>', unsafe_allow_html=True)
    student_labels = {f"{s['student_id']} — {s['name']}": s for s in filtered}
    selected_label = st.selectbox("Select a student to inspect marks or delete record", list(student_labels.keys()))
    detail = student_labels[selected_label]

    d1, d2, d3, d4 = st.columns(4)
    d1.metric("Class Rank", f"#{detail['rank']} of {len(ranked)}")
    d2.metric("Semester", detail["semester"])
    d3.metric("Total / Average", f"{detail['total']:.1f} ({detail['average']:.2f}%)")
    d4.metric("Status", f"{detail['result']} ({detail['grade']})")

    marks_cols = st.columns(5)
    for idx, subject in enumerate(analyzer.SUBJECTS):
        score = detail["marks"][subject]
        tag = "Pass" if score >= analyzer.PASS_MARK else "Fail (<35)"
        marks_cols[idx].metric(subject, f"{score:.1f} / 100", tag, delta_color="normal" if score >= analyzer.PASS_MARK else "inverse")

    if detail["failed_subjects"]:
        st.error(f"Failed Subjects: {', '.join(detail['failed_subjects'])}")

    act_col1, act_col2, _ = st.columns([1.4, 1.4, 3])
    with act_col1:
        if st.button("📄 Open Full Report Card", type="primary", use_container_width=True):
            st.session_state.selected_report_id = detail["student_id"]
            st.session_state.current_page = "Student Reports"
            st.rerun()
    with act_col2:
        if st.button("🗑️ Delete Student Record", type="secondary", use_container_width=True):
            st.session_state.students = [
                item for item in st.session_state.students if item["student_id"] != detail["student_id"]
            ]
            sync_students_storage()
            st.toast(f"Deleted {detail['name']} ({detail['student_id']}).", icon="🗑️")
            st.rerun()
    st.markdown("</div>", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Page 4: Rankings
# ---------------------------------------------------------------------------

def page_rankings() -> None:
    students = st.session_state.students
    if not students:
        render_empty_state(
            "Leaderboard Unavailable",
            "Register students or load demonstration data to view the Gold, Silver, and Bronze academic leaderboard.",
        )
        return

    ranked = analyzer.calculate_rankings(students)

    st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">🏆 Academic Leaderboard & Top Performers</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-caption">Students are ranked by average marks. Ties receive equal rank fairly.</div>',
        unsafe_allow_html=True,
    )
    st.markdown("</div>", unsafe_allow_html=True)

    # Top 3 Podium Cards
    top_three = ranked[:3]
    podium_styles = [
        ("🥇", "1st Place", "podium-gold", "#FBBF24"),
        ("🥈", "2nd Place", "podium-silver", "#E2E8F0"),
        ("🥉", "3rd Place", "podium-bronze", "#F59E0B"),
    ]

    p_cols = st.columns(3)
    for idx in range(3):
        with p_cols[idx]:
            if idx < len(top_three):
                st_rec = top_three[idx]
                medal, default_label, css_cls, accent = podium_styles[idx]
                actual_rank_label = f"Rank #{st_rec['rank']}" if st_rec["rank"] != (idx + 1) else default_label
                st.markdown(
                    f"""
                    <div class="podium-card {css_cls}">
                        <div style="font-size: 2.3rem; margin-bottom: 0.25rem;">{medal}</div>
                        <div style="font-size: 0.8rem; font-weight: 700; text-transform: uppercase; letter-spacing: 0.08em; color: {accent};">
                            {html.escape(actual_rank_label)}
                        </div>
                        <div style="font-size: 1.2rem; font-weight: 800; color: #F8FAFC; margin-top: 0.35rem;">
                            {html.escape(st_rec['name'])}
                        </div>
                        <div style="font-size: 0.82rem; color: #94A3B8; margin-bottom: 0.8rem;">
                            {html.escape(st_rec['student_id'])} • {html.escape(st_rec['department'])}
                        </div>
                        <div style="display:flex; justify-content:space-around; align-items:center; margin-bottom: 0.75rem;">
                            <div>
                                <div style="font-size:0.72rem; color:#94A3B8;">AVERAGE</div>
                                <div style="font-size:1.3rem; font-weight:800; color:#67E8F9;">{st_rec['average']:.2f}%</div>
                            </div>
                            <div>
                                <div style="font-size:0.72rem; color:#94A3B8;">TOTAL</div>
                                <div style="font-size:1.1rem; font-weight:700; color:#F8FAFC;">{st_rec['total']:.0f}/500</div>
                            </div>
                            <div>{grade_badge_html(st_rec['grade'])}</div>
                        </div>
                        <div class="progress-track">
                            <div class="progress-fill" style="width: {min(100.0, max(0.0, st_rec['average']))}%;"></div>
                        </div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )
            else:
                st.markdown(
                    """
                    <div class="podium-card" style="border: 1px dashed rgba(148,163,184,0.25); opacity:0.6;">
                        <div style="font-size:2rem; margin-bottom:0.4rem;">🎖️</div>
                        <div style="color:#94A3B8; font-weight:600;">Podium Spot Open</div>
                        <div style="color:#64748B; font-size:0.82rem; margin-top:0.35rem;">Add more students to fill this rank.</div>
                    </div>
                    """,
                    unsafe_allow_html=True,
                )

    # Remaining students below top 3
    remaining = ranked[3:]
    if remaining:
        st.markdown("<div style='height: 1.25rem;'></div>", unsafe_allow_html=True)
        st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
        st.markdown('<div class="section-heading">📊 Remaining Rankings</div>', unsafe_allow_html=True)

        rows_html = []
        for s in remaining:
            width_pct = min(100.0, max(0.0, s["average"]))
            rows_html.append(
                f"<tr>"
                f"<td><strong>#{s['rank']}</strong></td>"
                f"<td><code>{html.escape(s['student_id'])}</code></td>"
                f"<td><strong>{html.escape(s['name'])}</strong></td>"
                f"<td>{s['total']:.1f} / 500</td>"
                f"<td><strong>{s['average']:.2f}%</strong></td>"
                f"<td>{grade_badge_html(s['grade'])}</td>"
                f"<td style='min-width:150px;'>"
                f"<div class='progress-track'><div class='progress-fill' style='width:{width_pct}%;'></div></div>"
                f"</td>"
                f"<td>{result_badge_html(s['result'])}</td>"
                f"</tr>"
            )

        st.markdown(
            '<div class="styled-table-wrap"><table class="sga-table">'
            "<thead><tr>"
            "<th>Rank</th><th>Student ID</th><th>Student Name</th><th>Total</th>"
            "<th>Average</th><th>Grade</th><th>Performance</th><th>Result</th>"
            "</tr></thead>"
            f"<tbody>{''.join(rows_html)}</tbody></table></div>",
            unsafe_allow_html=True,
        )
        st.markdown("</div>", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Page 5: Analytics
# ---------------------------------------------------------------------------

def page_analytics() -> None:
    students = st.session_state.students
    if not students:
        render_empty_state(
            "Academic Analytics Unavailable",
            "There is no student data yet. Add students or load demonstration data to unlock subject-level analytics and comparisons.",
        )
        return

    st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">📈 Detailed Academic Analytics</div>', unsafe_allow_html=True)

    f_col1, f_col2 = st.columns(2)
    with f_col1:
        dept_filter = st.selectbox("Filter Analytics by Department", ["All Departments"] + sorted({s["department"] for s in students}))
    with f_col2:
        res_filter = st.selectbox("Filter by Result Status", ["All Results", "Pass Only", "Fail Only"])
    st.markdown("</div>", unsafe_allow_html=True)

    filtered_students = [
        s for s in students
        if (dept_filter == "All Departments" or s["department"] == dept_filter)
        and (
            res_filter == "All Results"
            or (res_filter == "Pass Only" and s["result"] == "Pass")
            or (res_filter == "Fail Only" and s["result"] == "Fail")
        )
    ]

    if not filtered_students:
        st.warning("No students match the chosen analytics filters. Adjust filters to avoid empty statistics.")
        return

    class_avg = analyzer.calculate_class_average(filtered_students)
    pass_summary = analyzer.calculate_pass_summary(filtered_students)
    subject_stats = analyzer.calculate_subject_statistics(filtered_students)
    grade_dist = analyzer.calculate_grade_distribution(filtered_students)
    topper = analyzer.get_topper(filtered_students)

    best_subject = max(subject_stats.items(), key=lambda item: item[1]["average"])
    weakest_subject = min(subject_stats.items(), key=lambda item: item[1]["average"])

    # Key Insights Strip
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Overall Average", f"{class_avg:.2f}%", f"{len(filtered_students)} students")
    k2.metric("Pass / Fail Rate", f"{pass_summary['pass_percentage']:.1f}% Pass", f"{pass_summary['fail_percentage']:.1f}% Fail")
    k3.metric("Highest-Performing Subject", best_subject[0], f"{best_subject[1]['average']:.2f} avg")
    k4.metric("Lowest-Performing Subject", weakest_subject[0], f"{weakest_subject[1]['average']:.2f} avg")

    if topper:
        st.info(
            f"🏆 **Topper in Current View:** {topper['name']} ({topper['student_id']}) — "
            f"{topper['department']} | Average: **{topper['average']:.2f}%** | Total: **{topper['total']:.0f}/500** | Grade: **{topper['grade']}**"
        )

    # Subject-wise Table + Chart
    st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">📚 Subject-Wise Statistics (Average, Highest & Lowest)</div>', unsafe_allow_html=True)

    sub_table_rows = []
    for sub in analyzer.SUBJECTS:
        st_info = subject_stats[sub]
        sub_table_rows.append(
            {
                "Subject": sub,
                "Average Marks": st_info["average"],
                "Highest Marks": f"{st_info['highest']:.1f} ({st_info['highest_student']})",
                "Lowest Marks": f"{st_info['lowest']:.1f} ({st_info['lowest_student']})",
                "Passed": st_info["pass_count"],
                "Failed": st_info["fail_count"],
                "Pass Rate (%)": st_info["pass_rate"],
            }
        )
    st.dataframe(pd.DataFrame(sub_table_rows), use_container_width=True, hide_index=True)

    # Box / Range comparison chart across subjects
    box_rows = []
    for s in filtered_students:
        for sub in analyzer.SUBJECTS:
            box_rows.append({"Subject": sub, "Marks": s["marks"][sub], "Student": s["name"]})
    box_df = pd.DataFrame(box_rows)

    fig_box = px.box(
        box_df,
        x="Subject",
        y="Marks",
        color="Subject",
        points="all",
        hover_data=["Student"],
        color_discrete_sequence=PLOTLY_PALETTE,
        title="Score Spread & Outliers by Subject",
    )
    fig_box.add_hline(y=analyzer.PASS_MARK, line_dash="dot", line_color="#EF4444", annotation_text="Pass Threshold (35)")
    fig_box.update_yaxes(range=[-2, 105])
    style_plotly_fig(fig_box, height=390)
    st.plotly_chart(fig_box, use_container_width=True)
    st.markdown("</div>", unsafe_allow_html=True)

    # Grade Distribution Bar & Student Comparison Chart
    col_a1, col_a2 = st.columns(2)
    with col_a1:
        st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
        st.markdown('<div class="section-heading">🏅 Grade Distribution Breakdown</div>', unsafe_allow_html=True)
        gd_df = pd.DataFrame([{"Grade": g, "Students": c} for g, c in grade_dist.items()])
        fig_gd = px.bar(
            gd_df,
            x="Grade",
            y="Students",
            color="Grade",
            color_discrete_map=GRADE_COLORS,
            text="Students",
        )
        fig_gd.update_traces(textposition="outside")
        fig_gd.update_yaxes(dtick=1, title="Number of Students")
        style_plotly_fig(fig_gd, height=350)
        st.plotly_chart(fig_gd, use_container_width=True)
        st.markdown("</div>", unsafe_allow_html=True)

    with col_a2:
        st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
        st.markdown('<div class="section-heading">🔬 Multi-Subject Student Comparison</div>', unsafe_allow_html=True)
        student_names = [f"{s['name']} ({s['student_id']})" for s in filtered_students]
        default_selection = student_names[: min(4, len(student_names))]
        chosen_labels = st.multiselect("Select students to compare across subjects", student_names, default=default_selection)

        if chosen_labels:
            cmp_rows = []
            label_lookup = {f"{s['name']} ({s['student_id']})": s for s in filtered_students}
            for lbl in chosen_labels:
                rec = label_lookup[lbl]
                for sub in analyzer.SUBJECTS:
                    cmp_rows.append({"Student": rec["name"], "Subject": sub, "Marks": rec["marks"][sub]})
            cmp_df = pd.DataFrame(cmp_rows)
            fig_cmp = px.line(
                cmp_df,
                x="Subject",
                y="Marks",
                color="Student",
                markers=True,
                color_discrete_sequence=PLOTLY_PALETTE,
            )
            fig_cmp.update_yaxes(range=[0, 105])
            style_plotly_fig(fig_cmp, height=300)
            st.plotly_chart(fig_cmp, use_container_width=True)
        else:
            st.info("Select at least one student above to compare subject scores.")
        st.markdown("</div>", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Page 6: Student Reports
# ---------------------------------------------------------------------------

def page_student_reports() -> None:
    students = st.session_state.students
    if not students:
        render_empty_state(
            "No Student Reports Available",
            "Register at least one student or load sample data to preview and download formatted PDF and text report cards.",
        )
        return

    ranked = analyzer.calculate_rankings(students)
    total_students = len(ranked)

    options = [f"{s['student_id']} — {s['name']}" for s in ranked]
    default_index = 0
    preselected_id = st.session_state.get("selected_report_id")
    if preselected_id:
        for i, s in enumerate(ranked):
            if s["student_id"] == preselected_id:
                default_index = i
                break

    selected_opt = st.selectbox("Select Student for Report Card", options, index=default_index)
    selected_idx = options.index(selected_opt)
    student = ranked[selected_idx]
    st.session_state.selected_report_id = student["student_id"]

    # Build progress rows HTML
    subject_rows_html = []
    for subject in analyzer.SUBJECTS:
        score = student["marks"][subject]
        sub_pass = score >= analyzer.PASS_MARK
        sub_badge = '<span class="badge badge-pass">PASS</span>' if sub_pass else '<span class="badge badge-fail">FAIL</span>'
        bar_color = "linear-gradient(90deg, #8B5CF6, #06B6D4)" if sub_pass else "linear-gradient(90deg, #EF4444, #F97316)"
        subject_rows_html.append(
            f"""
            <div style="margin-bottom: 0.85rem;">
                <div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:0.25rem;">
                    <span style="font-weight:600; color:#F8FAFC;">{html.escape(subject)}</span>
                    <span style="display:flex; align-items:center; gap:0.65rem;">
                        <strong style="color:#E2E8F0;">{score:.2f} / 100</strong>
                        {sub_badge}
                    </span>
                </div>
                <div class="progress-track">
                    <div class="progress-fill" style="width:{min(100.0, max(0.0, score))}%; background:{bar_color};"></div>
                </div>
            </div>
            """
        )

    failed_list = ", ".join(student["failed_subjects"]) if student["failed_subjects"] else "None"

    st.markdown(
        f"""
        <div class="report-card">
            <div class="report-banner">
                <div>
                    <div style="font-size:0.75rem; text-transform:uppercase; letter-spacing:0.1em; color:#A78BFA; font-weight:700;">
                        {html.escape(analyzer.APP_NAME)} • Official Report Card
                    </div>
                    <h2 style="margin:0.25rem 0 0 0; color:#F8FAFC; font-size:1.45rem;">{html.escape(student['name'])}</h2>
                    <div style="color:#94A3B8; font-size:0.88rem; margin-top:0.2rem;">
                        ID: <strong>{html.escape(student['student_id'])}</strong> &nbsp;|&nbsp;
                        {html.escape(student['department'])} &nbsp;|&nbsp;
                        {html.escape(student['semester'])}
                    </div>
                </div>
                <div style="text-align:right;">
                    <div style="font-size:0.75rem; color:#94A3B8; margin-bottom:0.25rem;">CLASS RANK</div>
                    <div style="font-size:1.5rem; font-weight:800; color:#67E8F9;">#{student['rank']} <span style="font-size:0.9rem; color:#94A3B8;">/ {total_students}</span></div>
                </div>
            </div>

            <div style="margin-bottom: 1.25rem;">
                {''.join(subject_rows_html)}
            </div>

            <div style="background: rgba(11, 16, 32, 0.72); border: 1px solid rgba(139, 92, 246, 0.25); border-radius: 14px; padding: 1.1rem; display:grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 1rem;">
                <div>
                    <div style="font-size:0.75rem; color:#94A3B8;">TOTAL MARKS</div>
                    <div style="font-size:1.25rem; font-weight:800; color:#F8FAFC;">{student['total']:.2f} / 500</div>
                </div>
                <div>
                    <div style="font-size:0.75rem; color:#94A3B8;">AVERAGE</div>
                    <div style="font-size:1.25rem; font-weight:800; color:#67E8F9;">{student['average']:.2f}%</div>
                </div>
                <div>
                    <div style="font-size:0.75rem; color:#94A3B8;">GRADE</div>
                    <div style="margin-top:0.25rem;">{grade_badge_html(student['grade'])}</div>
                </div>
                <div>
                    <div style="font-size:0.75rem; color:#94A3B8;">FINAL RESULT</div>
                    <div style="margin-top:0.25rem;">{result_badge_html(student['result'])}</div>
                </div>
                <div>
                    <div style="font-size:0.75rem; color:#94A3B8;">FAILED SUBJECTS</div>
                    <div style="font-size:0.92rem; font-weight:700; color:#FCA5A5; margin-top:0.2rem;">{html.escape(failed_list)}</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )

    st.markdown("<div style='height: 1rem;'></div>", unsafe_allow_html=True)

    txt_report = analyzer.generate_student_report(student, student["rank"], total_students)
    pdf_bytes = analyzer.generate_student_report_pdf(student, student["rank"], total_students)

    dl1, dl2, dl3 = st.columns(3)
    with dl1:
        st.download_button(
            label="📥 Download PDF Report Card",
            data=pdf_bytes,
            file_name=f"report_{student['student_id']}.pdf",
            mime="application/pdf",
            use_container_width=True,
        )
    with dl2:
        st.download_button(
            label="📝 Download Plain Text Report",
            data=txt_report,
            file_name=f"report_{student['student_id']}.txt",
            mime="text/plain",
            use_container_width=True,
        )
    with dl3:
        if st.button("💾 Save TXT Copy to reports/ Folder", type="secondary", use_container_width=True):
            try:
                saved_path = analyzer.save_report_to_file(txt_report, student["student_id"], REPORTS_DIR)
                st.success(f"Saved report locally to `{saved_path}`")
            except IOError as exc:
                st.error(str(exc))


# ---------------------------------------------------------------------------
# Page 7: Import / Export
# ---------------------------------------------------------------------------

def page_import_export() -> None:
    students = st.session_state.students

    # Demonstration Data & Data Reset Controls
    st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
    st.markdown('<div class="section-heading">✨ Demonstration Sample Data & Quick Reset</div>', unsafe_allow_html=True)
    st.markdown(
        '<div class="section-caption">Sample records are synthetic demonstration data (12 students covering A+ to F, ties, and pass/fail cases) and are clearly badged as DEMO.</div>',
        unsafe_allow_html=True,
    )

    d_col1, d_col2 = st.columns(2)
    with d_col1:
        if st.button("✨ Load Sample Data (12 Demo Students)", type="primary", use_container_width=True):
            added = load_demo_data_action()
            if added > 0:
                st.success(f"Loaded {added} demonstration student records.")
            else:
                st.info("All 12 demonstration student IDs are already present in your dataset.")
            st.rerun()

    with d_col2:
        if not st.session_state.confirm_clear_all:
            if st.button("🗑️ Clear All Data", type="secondary", use_container_width=True, disabled=len(students) == 0):
                st.session_state.confirm_clear_all = True
                st.rerun()
        else:
            c_yes, c_no = st.columns(2)
            with c_yes:
                if st.button("⚠️ Confirm Clear All", type="primary", use_container_width=True):
                    clear_all_students_action()
                    st.toast("All student records cleared.", icon="🗑️")
                    st.rerun()
            with c_no:
                if st.button("Cancel", type="secondary", use_container_width=True):
                    st.session_state.confirm_clear_all = False
                    st.rerun()

    st.markdown("</div>", unsafe_allow_html=True)

    # CSV Import Section
    col_imp, col_exp = st.columns(2)

    with col_imp:
        st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
        st.markdown('<div class="section-heading">📤 Import Students from CSV</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="section-caption">Upload a CSV file containing Student ID, Student Name, Department, Semester, and marks for all 5 subjects (0–100).</div>',
            unsafe_allow_html=True,
        )

        st.download_button(
            label="📋 Download CSV Import Template",
            data=analyzer.generate_csv_template(),
            file_name="student_import_template.csv",
            mime="text/csv",
            use_container_width=True,
        )

        uploaded_file = st.file_uploader("Choose a CSV file", type=["csv"], key="csv_uploader")
        if uploaded_file is not None:
            try:
                uploaded_df = pd.read_csv(uploaded_file)
                st.caption(f"Previewing `{uploaded_file.name}` ({len(uploaded_df)} rows):")
                st.dataframe(uploaded_df.head(5), use_container_width=True, hide_index=True)

                if st.button("🚀 Validate & Import Records", type="primary", use_container_width=True):
                    valid_new, import_errors = analyzer.parse_uploaded_csv(uploaded_df, st.session_state.students)
                    if valid_new:
                        st.session_state.students.extend(valid_new)
                        sync_students_storage()
                        st.success(f"Successfully imported {len(valid_new)} valid student record(s)!")
                    else:
                        st.warning("No valid records were imported.")

                    if import_errors:
                        with st.expander(f"⚠️ {len(import_errors)} Validation Issue(s) Found", expanded=True):
                            for err in import_errors:
                                st.error(err)
            except Exception as exc:
                st.error(f"Could not read the uploaded CSV file: {exc}")

        st.markdown("</div>", unsafe_allow_html=True)

    # CSV & Summary Export Section
    with col_exp:
        st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
        st.markdown('<div class="section-heading">📥 Export Academic Data & Reports</div>', unsafe_allow_html=True)
        st.markdown(
            '<div class="section-caption">Download complete student marksheets, class analytics summaries, or individual report cards.</div>',
            unsafe_allow_html=True,
        )

        if not students:
            st.info("Add or import students first to enable CSV and report downloads.")
        else:
            all_df = analyzer.students_to_dataframe(analyzer.calculate_rankings(students))
            st.download_button(
                label="📊 Download All Student Records (CSV)",
                data=all_df.to_csv(index=False),
                file_name="student_grade_records.csv",
                mime="text/csv",
                use_container_width=True,
            )

            st.download_button(
                label="📈 Download Class Summary Report (CSV)",
                data=analyzer.generate_class_summary_csv(students),
                file_name="class_performance_summary.csv",
                mime="text/csv",
                use_container_width=True,
            )

            st.markdown("<hr style='border-color: rgba(148,163,184,0.15); margin: 0.9rem 0;'>", unsafe_allow_html=True)
            ranked = analyzer.calculate_rankings(students)
            quick_opts = [f"{s['student_id']} — {s['name']}" for s in ranked]
            quick_pick = st.selectbox("Quick Individual Report Export", quick_opts, key="export_individual_pick")
            picked_student = ranked[quick_opts.index(quick_pick)]

            q1, q2 = st.columns(2)
            with q1:
                st.download_button(
                    label="📥 PDF Report",
                    data=analyzer.generate_student_report_pdf(picked_student, picked_student["rank"], len(ranked)),
                    file_name=f"report_{picked_student['student_id']}.pdf",
                    mime="application/pdf",
                    use_container_width=True,
                    key="exp_ind_pdf",
                )
            with q2:
                st.download_button(
                    label="📝 Text Report",
                    data=analyzer.generate_student_report(picked_student, picked_student["rank"], len(ranked)),
                    file_name=f"report_{picked_student['student_id']}.txt",
                    mime="text/plain",
                    use_container_width=True,
                    key="exp_ind_txt",
                )

        st.markdown("</div>", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Page 8: Settings
# ---------------------------------------------------------------------------

def page_settings() -> None:
    col1, col2 = st.columns(2)

    with col1:
        st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
        st.markdown('<div class="section-heading">ℹ️ Project Information</div>', unsafe_allow_html=True)
        st.markdown(
            f"""
            - **Application Name:** {analyzer.APP_NAME}
            - **Tagline:** {analyzer.APP_TAGLINE}
            - **Version:** `v{analyzer.APP_VERSION}`
            - **Technology Stack:** Python 3, Streamlit, Plotly, Pandas, ReportLab
            - **Storage Engine:** Local CSV (`{DATA_CSV_PATH}`) + Streamlit Session State
            - **Target Users:** Teachers, Students, Educational Institutions, Academic Administrators
            """
        )
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
        st.markdown('<div class="section-heading">📚 Subject Configuration</div>', unsafe_allow_html=True)
        subj_df = pd.DataFrame(
            [
                {
                    "Subject": sub,
                    "Minimum Marks": int(analyzer.MIN_MARKS),
                    "Pass Mark": int(analyzer.PASS_MARK),
                    "Maximum Marks": int(analyzer.MAX_MARKS),
                }
                for sub in analyzer.SUBJECTS
            ]
        )
        st.dataframe(subj_df, use_container_width=True, hide_index=True)
        st.caption(f"Total Maximum Marks across {len(analyzer.SUBJECTS)} subjects: **{int(analyzer.TOTAL_MAX_MARKS)}**")
        st.markdown("</div>", unsafe_allow_html=True)

    with col2:
        st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
        st.markdown('<div class="section-heading">🎓 Grading System & Pass Rule</div>', unsafe_allow_html=True)
        st.dataframe(pd.DataFrame(analyzer.GRADE_RULES), use_container_width=True, hide_index=True)
        st.info(
            f"**Pass Rule:** A student passes **only** if every single subject has at least **{int(analyzer.PASS_MARK)} marks**. "
            "If even one subject is below 35, the final result is **Fail** and the failed subject(s) are highlighted."
        )
        st.markdown("</div>", unsafe_allow_html=True)

        st.markdown('<div class="glass-panel">', unsafe_allow_html=True)
        st.markdown('<div class="section-heading">🗄️ Data Management & Storage</div>', unsafe_allow_html=True)
        st.write(f"Current records stored in session & `{DATA_CSV_PATH}`: **{len(st.session_state.students)}**")
        st.caption(
            "Local CSV storage persists records across browser refreshes on your local machine. "
            "On free cloud hosting (Streamlit Community Cloud), filesystem storage is ephemeral across container restarts, "
            "so export a CSV backup whenever needed."
        )

        s_col1, s_col2 = st.columns(2)
        with s_col1:
            if st.button("✨ Load Demo Data", type="secondary", use_container_width=True, key="settings_demo_btn"):
                added = load_demo_data_action()
                st.toast(f"Added {added} demo students.", icon="✨")
                st.rerun()
        with s_col2:
            if not st.session_state.confirm_clear_all:
                if st.button(
                    "🗑️ Clear All Data",
                    type="secondary",
                    use_container_width=True,
                    disabled=len(st.session_state.students) == 0,
                    key="settings_clear_btn",
                ):
                    st.session_state.confirm_clear_all = True
                    st.rerun()
            else:
                if st.button("⚠️ Click Again to Confirm Clear", type="primary", use_container_width=True, key="settings_confirm_clear"):
                    clear_all_students_action()
                    st.toast("All student records cleared.", icon="🗑️")
                    st.rerun()
        st.markdown("</div>", unsafe_allow_html=True)


# ---------------------------------------------------------------------------
# Application Entrypoint
# ---------------------------------------------------------------------------

def main() -> None:
    inject_custom_css()
    init_session_state()
    render_sidebar()
    render_main_header()

    page = st.session_state.current_page
    if page == "Dashboard":
        page_dashboard()
    elif page == "Add Student":
        page_add_student()
    elif page == "All Students":
        page_all_students()
    elif page == "Rankings":
        page_rankings()
    elif page == "Analytics":
        page_analytics()
    elif page == "Student Reports":
        page_student_reports()
    elif page == "Import / Export":
        page_import_export()
    elif page == "Settings":
        page_settings()
    else:
        page_dashboard()


if __name__ == "__main__":
    main()
