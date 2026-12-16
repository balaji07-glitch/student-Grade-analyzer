"""
analyzer.py - Core Academic Calculation & Data Processing Engine
================================================================
Project: Student Grade Analyzer
Tagline: Smart Academic Performance & Analytics Platform

This module is completely independent of Streamlit (the UI framework).
It contains all business logic, validation, grading calculations, rankings,
statistics, CSV import/export helpers, and PDF/Text report generation.

Fundamental Python Concepts Demonstrated:
- Variables & Data Types (int, float, str, bool)
- Conditional Statements (if, elif, else)
- Loops (for and while loops)
- Reusable Functions
- Lists (collections of student records)
- Dictionaries (individual student records & subject statistics)
- Exception Handling (try, except, finally)
- File Handling (reading and writing CSV and text report files)
"""

from __future__ import annotations

import csv
import io
import math
import os
from datetime import datetime
from typing import Any

import pandas as pd
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

# ---------------------------------------------------------------------------
# Application Constants (str, float, int, list, dict)
# ---------------------------------------------------------------------------

APP_NAME: str = "Student Grade Analyzer"
APP_TAGLINE: str = "Smart Academic Performance & Analytics Platform"
APP_VERSION: str = "1.0.0"

SUBJECTS: list[str] = [
    "Maths",
    "Physics",
    "Chemistry",
    "English",
    "Computer Science",
]

DEPARTMENTS: list[str] = [
    "Computer Science",
    "Information Technology",
    "Electronics & Communication",
    "Mechanical Engineering",
    "Civil Engineering",
    "Data Science & AI",
]

SEMESTERS: list[str] = [
    "Semester 1",
    "Semester 2",
    "Semester 3",
    "Semester 4",
    "Semester 5",
    "Semester 6",
    "Semester 7",
    "Semester 8",
]

PASS_MARK: float = 35.0
MIN_MARKS: float = 0.0
MAX_MARKS: float = 100.0
TOTAL_MAX_MARKS: float = MAX_MARKS * len(SUBJECTS)

GRADE_ORDER: list[str] = ["A+", "A", "B", "C", "D", "E", "F"]

GRADE_RULES: list[dict[str, str]] = [
    {"Grade": "A+", "Range": "90.00 - 100.00", "Description": "Outstanding"},
    {"Grade": "A", "Range": "80.00 - 89.99", "Description": "Excellent"},
    {"Grade": "B", "Range": "70.00 - 79.99", "Description": "Very Good"},
    {"Grade": "C", "Range": "60.00 - 69.99", "Description": "Good"},
    {"Grade": "D", "Range": "50.00 - 59.99", "Description": "Satisfactory"},
    {"Grade": "E", "Range": "35.00 - 49.99", "Description": "Pass / Needs Improvement"},
    {"Grade": "F", "Range": "Below 35.00", "Description": "Fail"},
]

CSV_COLUMNS: list[str] = [
    "Student ID",
    "Student Name",
    "Department",
    "Semester",
    "Maths",
    "Physics",
    "Chemistry",
    "English",
    "Computer Science",
    "Total Marks",
    "Average",
    "Grade",
    "Result",
    "Failed Subjects",
    "Is Sample",
]


# ---------------------------------------------------------------------------
# Input Validation Functions
# ---------------------------------------------------------------------------

def validate_student(
    student_id: str,
    name: str,
    department: str,
    semester: str,
    existing_students: list[dict[str, Any]] | None = None,
) -> tuple[bool, list[str]]:
    """
    Validate student metadata fields and prevent duplicate student IDs.

    Returns:
        (is_valid, error_messages)
    """
    errors: list[str] = []

    clean_id: str = str(student_id).strip() if student_id is not None else ""
    clean_name: str = str(name).strip() if name is not None else ""
    clean_dept: str = str(department).strip() if department is not None else ""
    clean_sem: str = str(semester).strip() if semester is not None else ""

    # Validate Student ID
    if not clean_id:
        errors.append("Student ID is required and cannot be empty.")
    elif len(clean_id) < 2:
        errors.append("Student ID must be at least 2 characters long.")
    else:
        allowed_id_chars = set("abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_")
        for ch in clean_id:
            if ch not in allowed_id_chars:
                errors.append("Student ID may only contain letters, numbers, hyphens (-), and underscores (_).")
                break

    # Validate Student Name
    if not clean_name:
        errors.append("Student Name is required and cannot be empty.")
    elif len(clean_name) < 2:
        errors.append("Student Name must be at least 2 characters long.")
    else:
        has_letter: bool = False
        invalid_char_found: bool = False
        for ch in clean_name:
            if ch.isalpha():
                has_letter = True
            elif ch not in (" ", ".", "-", "'"):
                invalid_char_found = True
                break

        if invalid_char_found or not has_letter:
            errors.append("Student Name must contain valid alphabetic characters (no numbers or special symbols).")

    # Validate Department and Semester
    if not clean_dept:
        errors.append("Department is required.")
    if not clean_sem:
        errors.append("Year / Semester is required.")

    # Prevent duplicate Student IDs (case-insensitive check using a loop)
    if clean_id and existing_students:
        normalized_new_id = clean_id.lower()
        for existing in existing_students:
            existing_id = str(existing.get("student_id", "")).strip().lower()
            if existing_id == normalized_new_id:
                errors.append(f"Duplicate Student ID '{clean_id}' already exists in records.")
                break

    is_valid: bool = len(errors) == 0
    return is_valid, errors


def validate_marks(marks: dict[str, Any]) -> tuple[bool, list[str], dict[str, float]]:
    """
    Validate marks for all 5 subjects.
    Every subject mark must be numeric and between 0 and 100 inclusive.

    Returns:
        (is_valid, error_messages, cleaned_marks_dict)
    """
    errors: list[str] = []
    cleaned_marks: dict[str, float] = {}

    if not isinstance(marks, dict):
        return False, ["Marks data must be provided as a dictionary."], {}

    for subject in SUBJECTS:
        if subject not in marks or marks[subject] is None or str(marks[subject]).strip() == "":
            errors.append(f"Marks for {subject} are required.")
            continue

        raw_value = marks[subject]
        try:
            numeric_value: float = float(raw_value)
            if math.isnan(numeric_value) or math.isinf(numeric_value):
                errors.append(f"{subject} marks must be a valid finite number.")
            elif numeric_value < MIN_MARKS or numeric_value > MAX_MARKS:
                errors.append(f"{subject} marks must be between {int(MIN_MARKS)} and {int(MAX_MARKS)} (got {numeric_value}).")
            else:
                cleaned_marks[subject] = round(numeric_value, 2)
        except (ValueError, TypeError):
            errors.append(f"{subject} marks must be a valid number (got '{raw_value}').")

    is_valid: bool = len(errors) == 0
    return is_valid, errors, cleaned_marks


# ---------------------------------------------------------------------------
# Core Academic Calculation Functions
# ---------------------------------------------------------------------------

def calculate_total(marks: dict[str, float]) -> float:
    """Calculate the sum of marks across all subjects using a for loop."""
    total: float = 0.0
    for subject in SUBJECTS:
        total += float(marks.get(subject, 0.0))
    return round(total, 2)


def calculate_average(total_marks: float, subject_count: int = len(SUBJECTS)) -> float:
    """Calculate average percentage marks from total marks."""
    if subject_count <= 0:
        return 0.0
    average: float = float(total_marks) / float(subject_count)
    return round(average, 2)


def calculate_grade(average: float) -> str:
    """
    Determine academic letter grade strictly from average marks using if/elif/else.

    Grading Scale:
        A+ : 90 - 100
        A  : 80 - 89.99
        B  : 70 - 79.99
        C  : 60 - 69.99
        D  : 50 - 59.99
        E  : 35 - 49.99
        F  : Below 35
    """
    avg: float = float(average)
    if avg >= 90.0:
        return "A+"
    elif avg >= 80.0:
        return "A"
    elif avg >= 70.0:
        return "B"
    elif avg >= 60.0:
        return "C"
    elif avg >= 50.0:
        return "D"
    elif avg >= 35.0:
        return "E"
    else:
        return "F"


def get_failed_subjects(marks: dict[str, float]) -> list[str]:
    """Return a list of subjects where marks are strictly below PASS_MARK (35)."""
    failed: list[str] = []
    for subject in SUBJECTS:
        score = float(marks.get(subject, 0.0))
        if score < PASS_MARK:
            failed.append(subject)
    return failed


def calculate_result(marks: dict[str, float]) -> str:
    """
    Separate pass/fail calculation function.
    A student passes ONLY if every subject has at least 35 marks.
    """
    for subject in SUBJECTS:
        score = float(marks.get(subject, 0.0))
        if score < PASS_MARK:
            return "Fail"
    return "Pass"


def build_student_record(
    student_id: str,
    name: str,
    department: str,
    semester: str,
    marks: dict[str, float],
    is_sample: bool = False,
) -> dict[str, Any]:
    """
    Assemble a complete student dictionary with all calculated academic metrics.
    """
    total: float = calculate_total(marks)
    average: float = calculate_average(total, len(SUBJECTS))
    grade: str = calculate_grade(average)
    result: str = calculate_result(marks)
    failed_subjects: list[str] = get_failed_subjects(marks)

    record: dict[str, Any] = {
        "student_id": str(student_id).strip(),
        "name": str(name).strip(),
        "department": str(department).strip(),
        "semester": str(semester).strip(),
        "marks": {subject: round(float(marks[subject]), 2) for subject in SUBJECTS},
        "total": total,
        "average": average,
        "grade": grade,
        "result": result,
        "failed_subjects": failed_subjects,
        "is_sample": bool(is_sample),
    }
    return record


# ---------------------------------------------------------------------------
# Ranking & Class Analytics Functions
# ---------------------------------------------------------------------------

def calculate_rankings(students: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """
    Rank students in descending order of average marks.
    Handles ties fairly by assigning equal rank to students with equal averages
    (standard competition ranking: 1, 2, 2, 4).

    Demonstrates a while loop for ranking assignment.
    """
    if not students:
        return []

    sorted_students: list[dict[str, Any]] = sorted(
        students,
        key=lambda s: (-float(s.get("average", 0.0)), -float(s.get("total", 0.0)), str(s.get("name", "")).lower()),
    )

    ranked_list: list[dict[str, Any]] = []
    index: int = 0
    total_count: int = len(sorted_students)
    current_rank: int = 1
    previous_average: float | None = None

    while index < total_count:
        student_copy: dict[str, Any] = dict(sorted_students[index])
        avg = float(student_copy.get("average", 0.0))

        if previous_average is not None and abs(avg - previous_average) > 1e-9:
            current_rank = index + 1

        student_copy["rank"] = current_rank
        ranked_list.append(student_copy)

        previous_average = avg
        index += 1

    return ranked_list


def calculate_class_average(students: list[dict[str, Any]]) -> float:
    """Calculate the overall class average across all registered students."""
    if not students:
        return 0.0

    total_avg: float = 0.0
    for student in students:
        total_avg += float(student.get("average", 0.0))

    return round(total_avg / len(students), 2)


def calculate_pass_summary(students: list[dict[str, Any]]) -> dict[str, Any]:
    """Calculate pass count, fail count, pass percentage, and fail percentage."""
    total_students: int = len(students)
    if total_students == 0:
        return {
            "total_students": 0,
            "passed_count": 0,
            "failed_count": 0,
            "pass_percentage": 0.0,
            "fail_percentage": 0.0,
        }

    passed_count: int = 0
    failed_count: int = 0

    for student in students:
        if student.get("result") == "Pass":
            passed_count += 1
        else:
            failed_count += 1

    pass_pct: float = round((passed_count / total_students) * 100.0, 2)
    fail_pct: float = round((failed_count / total_students) * 100.0, 2)

    return {
        "total_students": total_students,
        "passed_count": passed_count,
        "failed_count": failed_count,
        "pass_percentage": pass_pct,
        "fail_percentage": fail_pct,
    }


def calculate_subject_statistics(students: list[dict[str, Any]]) -> dict[str, dict[str, Any]]:
    """
    Compute average, highest, lowest, pass count, and fail count for each subject.
    """
    stats: dict[str, dict[str, Any]] = {}
    if not students:
        return stats

    for subject in SUBJECTS:
        scores: list[tuple[float, str]] = []
        for student in students:
            marks_dict = student.get("marks", {})
            score = float(marks_dict.get(subject, 0.0))
            scores.append((score, str(student.get("name", "Unknown"))))

        total_score: float = 0.0
        highest_score: float = -1.0
        highest_student: str = ""
        lowest_score: float = 101.0
        lowest_student: str = ""
        pass_count: int = 0
        fail_count: int = 0

        for score, student_name in scores:
            total_score += score
            if score > highest_score:
                highest_score = score
                highest_student = student_name
            if score < lowest_score:
                lowest_score = score
                lowest_student = student_name

            if score >= PASS_MARK:
                pass_count += 1
            else:
                fail_count += 1

        count = len(scores)
        stats[subject] = {
            "average": round(total_score / count, 2),
            "highest": round(highest_score, 2),
            "highest_student": highest_student,
            "lowest": round(lowest_score, 2),
            "lowest_student": lowest_student,
            "pass_count": pass_count,
            "fail_count": fail_count,
            "pass_rate": round((pass_count / count) * 100.0, 2),
        }

    return stats


def calculate_grade_distribution(students: list[dict[str, Any]]) -> dict[str, int]:
    """Count how many students fall into each grade category (A+ to F)."""
    distribution: dict[str, int] = {grade: 0 for grade in GRADE_ORDER}
    for student in students:
        grade = str(student.get("grade", "F"))
        if grade in distribution:
            distribution[grade] += 1
        else:
            distribution["F"] += 1
    return distribution


def get_topper(students: list[dict[str, Any]]) -> dict[str, Any] | None:
    """Return the rank-1 student record, or None if no students exist."""
    ranked = calculate_rankings(students)
    if not ranked:
        return None
    return ranked[0]


# ---------------------------------------------------------------------------
# Report Generation Functions (Plain Text & PDF)
# ---------------------------------------------------------------------------

def generate_student_report(student: dict[str, Any], rank: int, total_students: int) -> str:
    """
    Generate a clean, structured plain-text report card for an individual student.
    """
    failed_subjects = student.get("failed_subjects", [])
    failed_text = ", ".join(failed_subjects) if failed_subjects else "None"
    generated_on = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    lines: list[str] = [
        "=" * 64,
        f"{APP_NAME.upper()}",
        f"{APP_TAGLINE}",
        "OFFICIAL STUDENT ACADEMIC REPORT CARD",
        "=" * 64,
        f"Generated On   : {generated_on}",
        f"Student ID     : {student.get('student_id', '')}",
        f"Student Name   : {student.get('name', '')}",
        f"Department     : {student.get('department', '')}",
        f"Year/Semester  : {student.get('semester', '')}",
        f"Class Rank     : #{rank} out of {total_students}",
        "-" * 64,
        f"{'SUBJECT':<26} {'MARKS':>10} {'MAX':>8} {'STATUS':>14}",
        "-" * 64,
    ]

    marks = student.get("marks", {})
    for subject in SUBJECTS:
        score = float(marks.get(subject, 0.0))
        sub_status = "PASS" if score >= PASS_MARK else "FAIL (<35)"
        lines.append(f"{subject:<26} {score:>10.2f} {MAX_MARKS:>8.0f} {sub_status:>14}")

    lines.extend(
        [
            "-" * 64,
            f"Total Marks    : {float(student.get('total', 0.0)):.2f} / {TOTAL_MAX_MARKS:.0f}",
            f"Average Marks  : {float(student.get('average', 0.0)):.2f}%",
            f"Grade          : {student.get('grade', 'F')}",
            f"Final Result   : {student.get('result', 'Fail').upper()}",
            f"Failed Subjects: {failed_text}",
            "=" * 64,
        ]
    )
    return "\n".join(lines)


def save_report_to_file(report_text: str, student_id: str, reports_dir: str = "reports") -> str:
    """
    Save a plain-text report card to disk using safe file handling (try/except/finally).
    Returns the saved file path.
    """
    os.makedirs(reports_dir, exist_ok=True)
    safe_id = "".join(ch if ch.isalnum() or ch in ("-", "_") else "_" for ch in str(student_id))
    file_path = os.path.join(reports_dir, f"report_{safe_id}.txt")

    file_handle = None
    try:
        file_handle = open(file_path, "w", encoding="utf-8")
        file_handle.write(report_text)
    except OSError as exc:
        raise IOError(f"Unable to save report file '{file_path}': {exc}") from exc
    finally:
        if file_handle is not None:
            file_handle.close()

    return file_path


def generate_student_report_pdf(student: dict[str, Any], rank: int, total_students: int) -> bytes:
    """
    Generate a styled, publication-ready PDF report card in memory using ReportLab.
    Returns raw PDF bytes suitable for Streamlit's download_button.
    """
    buffer = io.BytesIO()
    try:
        doc = SimpleDocTemplate(
            buffer,
            pagesize=A4,
            rightMargin=42,
            leftMargin=42,
            topMargin=42,
            bottomMargin=42,
            title=f"Academic Report - {student.get('name', 'Student')}",
        )

        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            "ReportTitle",
            parent=styles["Heading1"],
            fontSize=20,
            leading=24,
            textColor=colors.HexColor("#F8FAFC"),
            fontName="Helvetica-Bold",
        )
        subtitle_style = ParagraphStyle(
            "ReportSubtitle",
            parent=styles["Normal"],
            fontSize=10,
            leading=14,
            textColor=colors.HexColor("#C4B5FD"),
            fontName="Helvetica",
        )
        section_style = ParagraphStyle(
            "SectionHeader",
            parent=styles["Heading2"],
            fontSize=12,
            leading=16,
            textColor=colors.HexColor("#312E81"),
            fontName="Helvetica-Bold",
            spaceBefore=12,
            spaceAfter=6,
        )
        normal_style = ParagraphStyle(
            "BodyTextCustom",
            parent=styles["Normal"],
            fontSize=10,
            leading=14,
            textColor=colors.HexColor("#1E293B"),
        )

        elements: list[Any] = []

        # Top Header Banner
        header_data = [
            [
                Paragraph(APP_NAME.upper(), title_style),
            ],
            [
                Paragraph(f"{APP_TAGLINE} | Official Student Report Card", subtitle_style),
            ],
        ]
        header_table = Table(header_data, colWidths=[7.1 * inch])
        header_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#11182B")),
                    ("LEFTPADDING", (0, 0), (-1, -1), 16),
                    ("RIGHTPADDING", (0, 0), (-1, -1), 16),
                    ("TOPPADDING", (0, 0), (0, 0), 14),
                    ("BOTTOMPADDING", (0, 1), (0, 1), 14),
                    ("BOX", (0, 0), (-1, -1), 1.5, colors.HexColor("#8B5CF6")),
                ]
            )
        )
        elements.append(header_table)
        elements.append(Spacer(1, 14))

        # Student Profile Table
        elements.append(Paragraph("Student Profile & Academic Standing", section_style))
        profile_data = [
            ["Student Name", str(student.get("name", "")), "Student ID", str(student.get("student_id", ""))],
            ["Department", str(student.get("department", "")), "Year / Semester", str(student.get("semester", ""))],
            ["Class Rank", f"#{rank} of {total_students}", "Generated Date", datetime.now().strftime("%d %b %Y")],
        ]
        profile_table = Table(profile_data, colWidths=[1.35 * inch, 2.2 * inch, 1.35 * inch, 2.2 * inch])
        profile_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#EEF2FF")),
                    ("BACKGROUND", (2, 0), (2, -1), colors.HexColor("#EEF2FF")),
                    ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#0F172A")),
                    ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                    ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
                    ("FONTSIZE", (0, 0), (-1, -1), 9.5),
                    ("GRID", (0, 0), (-1, -1), 0.6, colors.HexColor("#CBD5E1")),
                    ("TOPPADDING", (0, 0), (-1, -1), 7),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                    ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ]
            )
        )
        elements.append(profile_table)
        elements.append(Spacer(1, 14))

        # Subject Marks Table
        elements.append(Paragraph("Subject-Wise Performance Breakdown", section_style))
        marks_rows: list[list[str]] = [["Subject", "Marks Obtained", "Max Marks", "Pass Mark", "Subject Status"]]
        marks = student.get("marks", {})
        for subject in SUBJECTS:
            score = float(marks.get(subject, 0.0))
            status = "PASS" if score >= PASS_MARK else "FAIL"
            marks_rows.append([subject, f"{score:.2f}", f"{MAX_MARKS:.0f}", f"{PASS_MARK:.0f}", status])

        marks_table = Table(marks_rows, colWidths=[2.3 * inch, 1.2 * inch, 1.1 * inch, 1.1 * inch, 1.4 * inch])
        marks_style_cmds: list[Any] = [
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1E1B4B")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.HexColor("#F8FAFC")),
            ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
            ("FONTSIZE", (0, 0), (-1, -1), 9.5),
            ("ALIGN", (1, 0), (-1, -1), "CENTER"),
            ("GRID", (0, 0), (-1, -1), 0.6, colors.HexColor("#CBD5E1")),
            ("TOPPADDING", (0, 0), (-1, -1), 7),
            ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
            ("LEFTPADDING", (0, 0), (0, -1), 10),
        ]

        for row_idx, subject in enumerate(SUBJECTS, start=1):
            score = float(marks.get(subject, 0.0))
            bg_row = colors.HexColor("#F8FAFC") if row_idx % 2 == 1 else colors.HexColor("#F1F5F9")
            marks_style_cmds.append(("BACKGROUND", (0, row_idx), (-2, row_idx), bg_row))
            if score >= PASS_MARK:
                marks_style_cmds.append(("TEXTCOLOR", (4, row_idx), (4, row_idx), colors.HexColor("#15803D")))
                marks_style_cmds.append(("FONTNAME", (4, row_idx), (4, row_idx), "Helvetica-Bold"))
            else:
                marks_style_cmds.append(("TEXTCOLOR", (4, row_idx), (4, row_idx), colors.HexColor("#B91C1C")))
                marks_style_cmds.append(("FONTNAME", (4, row_idx), (4, row_idx), "Helvetica-Bold"))
                marks_style_cmds.append(("BACKGROUND", (4, row_idx), (4, row_idx), colors.HexColor("#FEE2E2")))

        marks_table.setStyle(TableStyle(marks_style_cmds))
        elements.append(marks_table)
        elements.append(Spacer(1, 14))

        # Result Summary Table
        elements.append(Paragraph("Overall Evaluation Summary", section_style))
        failed_subjects = student.get("failed_subjects", [])
        failed_str = ", ".join(failed_subjects) if failed_subjects else "None"
        result_val = str(student.get("result", "Fail")).upper()
        result_color = colors.HexColor("#15803D") if result_val == "PASS" else colors.HexColor("#B91C1C")

        summary_data = [
            ["Total Marks", f"{float(student.get('total', 0.0)):.2f} / {TOTAL_MAX_MARKS:.0f}", "Average Percentage", f"{float(student.get('average', 0.0)):.2f}%"],
            ["Assigned Grade", str(student.get("grade", "F")), "Final Result", result_val],
            ["Failed Subjects", failed_str, "Pass Requirement", f"Min {int(PASS_MARK)} marks in every subject"],
        ]
        summary_table = Table(summary_data, colWidths=[1.35 * inch, 2.2 * inch, 1.35 * inch, 2.2 * inch])
        summary_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#EEF2FF")),
                    ("BACKGROUND", (2, 0), (2, -1), colors.HexColor("#EEF2FF")),
                    ("FONTNAME", (0, 0), (0, -1), "Helvetica-Bold"),
                    ("FONTNAME", (2, 0), (2, -1), "Helvetica-Bold"),
                    ("FONTNAME", (3, 1), (3, 1), "Helvetica-Bold"),
                    ("TEXTCOLOR", (3, 1), (3, 1), result_color),
                    ("FONTSIZE", (0, 0), (-1, -1), 9.5),
                    ("GRID", (0, 0), (-1, -1), 0.6, colors.HexColor("#CBD5E1")),
                    ("TOPPADDING", (0, 0), (-1, -1), 7),
                    ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
                    ("LEFTPADDING", (0, 0), (-1, -1), 8),
                ]
            )
        )
        elements.append(summary_table)
        elements.append(Spacer(1, 18))

        elements.append(
            Paragraph(
                f"<i>Generated automatically by {APP_NAME} v{APP_VERSION}. Pass requires at least {int(PASS_MARK)} marks in each subject.</i>",
                normal_style,
            )
        )

        doc.build(elements)
        pdf_bytes = buffer.getvalue()
        return pdf_bytes
    finally:
        buffer.close()


# ---------------------------------------------------------------------------
# CSV Persistence & Import / Export Functions
# ---------------------------------------------------------------------------

def students_to_dataframe(students: list[dict[str, Any]]) -> pd.DataFrame:
    """Convert internal list of student dictionaries into a clean Pandas DataFrame."""
    rows: list[dict[str, Any]] = []
    for student in students:
        marks = student.get("marks", {})
        row: dict[str, Any] = {
            "Student ID": student.get("student_id", ""),
            "Student Name": student.get("name", ""),
            "Department": student.get("department", ""),
            "Semester": student.get("semester", ""),
        }
        for subject in SUBJECTS:
            row[subject] = float(marks.get(subject, 0.0))

        row["Total Marks"] = float(student.get("total", 0.0))
        row["Average"] = float(student.get("average", 0.0))
        row["Grade"] = student.get("grade", "F")
        row["Result"] = student.get("result", "Fail")
        row["Failed Subjects"] = ", ".join(student.get("failed_subjects", []))
        row["Is Sample"] = bool(student.get("is_sample", False))
        rows.append(row)

    if not rows:
        return pd.DataFrame(columns=CSV_COLUMNS)
    return pd.DataFrame(rows, columns=CSV_COLUMNS)


def save_students_to_csv(students: list[dict[str, Any]], csv_path: str = "data/students.csv") -> bool:
    """
    Persist student records to a local CSV file using file handling and exception handling.
    """
    parent_dir = os.path.dirname(csv_path)
    if parent_dir:
        os.makedirs(parent_dir, exist_ok=True)

    df = students_to_dataframe(students)
    file_handle = None
    try:
        file_handle = open(csv_path, "w", encoding="utf-8", newline="")
        df.to_csv(file_handle, index=False)
        return True
    except OSError:
        return False
    finally:
        if file_handle is not None:
            file_handle.close()


def load_students_from_csv(csv_path: str = "data/students.csv") -> list[dict[str, Any]]:
    """
    Load persisted student records from local CSV storage.
    Returns an empty list safely if the file does not exist or has no rows.
    """
    if not os.path.exists(csv_path):
        return []

    file_handle = None
    try:
        file_handle = open(csv_path, "r", encoding="utf-8", newline="")
        reader = csv.DictReader(file_handle)
        if reader.fieldnames is None:
            return []

        loaded_students: list[dict[str, Any]] = []
        for row in reader:
            sid = str(row.get("Student ID", "")).strip()
            name = str(row.get("Student Name", "")).strip()
            dept = str(row.get("Department", "")).strip()
            sem = str(row.get("Semester", "")).strip()

            raw_marks = {subject: row.get(subject, "") for subject in SUBJECTS}
            valid_student, _ = validate_student(sid, name, dept, sem, loaded_students)
            valid_marks, _, cleaned_marks = validate_marks(raw_marks)

            if valid_student and valid_marks:
                is_sample_raw = str(row.get("Is Sample", "False")).strip().lower()
                is_sample = is_sample_raw in ("true", "1", "yes")
                loaded_students.append(
                    build_student_record(
                        student_id=sid,
                        name=name,
                        department=dept,
                        semester=sem,
                        marks=cleaned_marks,
                        is_sample=is_sample,
                    )
                )
        return loaded_students
    except (OSError, csv.Error, ValueError):
        return []
    finally:
        if file_handle is not None:
            file_handle.close()


def parse_uploaded_csv(
    df: pd.DataFrame,
    existing_students: list[dict[str, Any]],
) -> tuple[list[dict[str, Any]], list[str]]:
    """
    Validate an uploaded Pandas DataFrame for bulk student CSV import.

    Checks:
    - Required columns exist
    - Non-empty Student ID, Name, Department, Semester
    - Valid numeric marks (0-100) for all 5 subjects
    - Duplicate Student IDs (against both existing records and earlier rows in the CSV)

    Returns:
        (valid_new_students, error_messages)
    """
    required_cols: list[str] = [
        "Student ID",
        "Student Name",
        "Department",
        "Semester",
    ] + SUBJECTS

    if df is None or df.empty:
        return [], ["Uploaded CSV file is empty or contains no data rows."]

    # Normalize column names cleanly
    col_map: dict[str, str] = {}
    for col in df.columns:
        normalized = str(col).strip().lower()
        col_map[normalized] = str(col)

    missing_columns: list[str] = []
    resolved_cols: dict[str, str] = {}
    for req in required_cols:
        key = req.lower()
        if key not in col_map:
            missing_columns.append(req)
        else:
            resolved_cols[req] = col_map[key]

    if missing_columns:
        return [], [f"Missing required CSV column(s): {', '.join(missing_columns)}"]

    valid_records: list[dict[str, Any]] = []
    errors: list[str] = []
    combined_existing: list[dict[str, Any]] = list(existing_students)

    for row_idx, row in df.iterrows():
        csv_line_num = int(row_idx) + 2  # +2 accounts for 0-index and header row

        raw_id = "" if pd.isna(row[resolved_cols["Student ID"]]) else str(row[resolved_cols["Student ID"]]).strip()
        raw_name = "" if pd.isna(row[resolved_cols["Student Name"]]) else str(row[resolved_cols["Student Name"]]).strip()
        raw_dept = "" if pd.isna(row[resolved_cols["Department"]]) else str(row[resolved_cols["Department"]]).strip()
        raw_sem = "" if pd.isna(row[resolved_cols["Semester"]]) else str(row[resolved_cols["Semester"]]).strip()

        raw_marks: dict[str, Any] = {}
        for subject in SUBJECTS:
            val = row[resolved_cols[subject]]
            raw_marks[subject] = "" if pd.isna(val) else val

        ok_student, student_errs = validate_student(raw_id, raw_name, raw_dept, raw_sem, combined_existing)
        ok_marks, marks_errs, cleaned_marks = validate_marks(raw_marks)

        if not ok_student or not ok_marks:
            row_errors = student_errs + marks_errs
            errors.append(f"Row {csv_line_num} (ID: '{raw_id or 'N/A'}'): " + " | ".join(row_errors))
            continue

        new_record = build_student_record(
            student_id=raw_id,
            name=raw_name,
            department=raw_dept,
            semester=raw_sem,
            marks=cleaned_marks,
            is_sample=False,
        )
        valid_records.append(new_record)
        combined_existing.append(new_record)

    return valid_records, errors


def generate_csv_template() -> str:
    """Return a clean sample CSV template string for user download."""
    sample_rows = [
        {
            "Student ID": "STU2026-001",
            "Student Name": "Aarav Sharma",
            "Department": "Computer Science",
            "Semester": "Semester 4",
            "Maths": 92,
            "Physics": 88,
            "Chemistry": 84,
            "English": 90,
            "Computer Science": 96,
        },
        {
            "Student ID": "STU2026-002",
            "Student Name": "Priya Nair",
            "Department": "Information Technology",
            "Semester": "Semester 4",
            "Maths": 78,
            "Physics": 74,
            "Chemistry": 69,
            "English": 82,
            "Computer Science": 85,
        },
    ]
    df = pd.DataFrame(sample_rows)
    return df.to_csv(index=False)


def generate_class_summary_csv(students: list[dict[str, Any]]) -> str:
    """Generate a downloadable CSV summary of overall class and subject statistics."""
    if not students:
        return "Metric,Value\nStatus,No student records available\n"

    pass_summary = calculate_pass_summary(students)
    class_avg = calculate_class_average(students)
    topper = get_topper(students)
    subject_stats = calculate_subject_statistics(students)
    grade_dist = calculate_grade_distribution(students)

    rows: list[dict[str, Any]] = [
        {"Category": "Class Overview", "Metric": "Total Students", "Value": pass_summary["total_students"]},
        {"Category": "Class Overview", "Metric": "Class Average (%)", "Value": class_avg},
        {"Category": "Class Overview", "Metric": "Passed Students", "Value": pass_summary["passed_count"]},
        {"Category": "Class Overview", "Metric": "Failed Students", "Value": pass_summary["failed_count"]},
        {"Category": "Class Overview", "Metric": "Pass Percentage (%)", "Value": pass_summary["pass_percentage"]},
        {"Category": "Class Overview", "Metric": "Fail Percentage (%)", "Value": pass_summary["fail_percentage"]},
        {
            "Category": "Class Overview",
            "Metric": "Topper",
            "Value": f"{topper['name']} ({topper['student_id']}) - {topper['average']}%" if topper else "N/A",
        },
    ]

    for subject, stat in subject_stats.items():
        rows.append({"Category": f"Subject: {subject}", "Metric": "Average Marks", "Value": stat["average"]})
        rows.append(
            {
                "Category": f"Subject: {subject}",
                "Metric": "Highest Marks",
                "Value": f"{stat['highest']} ({stat['highest_student']})",
            }
        )
        rows.append(
            {
                "Category": f"Subject: {subject}",
                "Metric": "Lowest Marks",
                "Value": f"{stat['lowest']} ({stat['lowest_student']})",
            }
        )
        rows.append({"Category": f"Subject: {subject}", "Metric": "Pass Rate (%)", "Value": stat["pass_rate"]})

    for grade, count in grade_dist.items():
        rows.append({"Category": "Grade Distribution", "Metric": f"Grade {grade} Count", "Value": count})

    return pd.DataFrame(rows).to_csv(index=False)


# ---------------------------------------------------------------------------
# Demonstration Sample Data Generator
# ---------------------------------------------------------------------------

def get_sample_students() -> list[dict[str, Any]]:
    """
    Create 12 realistic demonstration students covering:
    - Multiple departments & semesters
    - Every grade band (A+, A, B, C, D, E, F)
    - Pass and Fail cases (including single-subject failure and multi-subject failure)
    - Exact average tie to demonstrate fair tie-handling in rankings
    """
    raw_samples: list[dict[str, Any]] = [
        {
            "student_id": "SGA-101",
            "name": "Ananya Verma",
            "department": "Computer Science",
            "semester": "Semester 6",
            "marks": {"Maths": 96, "Physics": 94, "Chemistry": 91, "English": 92, "Computer Science": 99},
        },
        {
            "student_id": "SGA-102",
            "name": "Rohan Kulkarni",
            "department": "Data Science & AI",
            "semester": "Semester 6",
            "marks": {"Maths": 92, "Physics": 89, "Chemistry": 86, "English": 88, "Computer Science": 95},
        },
        {
            "student_id": "SGA-103",
            "name": "Meera Iyer",
            "department": "Information Technology",
            "semester": "Semester 4",
            "marks": {"Maths": 85, "Physics": 82, "Chemistry": 80, "English": 89, "Computer Science": 89},
        },
        {
            "student_id": "SGA-104",
            "name": "Kabir Malhotra",
            "department": "Electronics & Communication",
            "semester": "Semester 6",
            "marks": {"Maths": 88, "Physics": 86, "Chemistry": 81, "English": 84, "Computer Science": 86},
        },
        {
            "student_id": "SGA-105",
            "name": "Sneha Deshmukh",
            "department": "Computer Science",
            "semester": "Semester 4",
            "marks": {"Maths": 76, "Physics": 72, "Chemistry": 75, "English": 81, "Computer Science": 79},
        },
        {
            "student_id": "SGA-106",
            "name": "Vikramaditya Rao",
            "department": "Mechanical Engineering",
            "semester": "Semester 4",
            "marks": {"Maths": 68, "Physics": 71, "Chemistry": 64, "English": 66, "Computer Science": 61},
        },
        {
            "student_id": "SGA-107",
            "name": "Ishita Chatterjee",
            "department": "Civil Engineering",
            "semester": "Semester 2",
            "marks": {"Maths": 58, "Physics": 54, "Chemistry": 52, "English": 63, "Computer Science": 55},
        },
        {
            "student_id": "SGA-108",
            "name": "Arjun Menon",
            "department": "Information Technology",
            "semester": "Semester 2",
            "marks": {"Maths": 44, "Physics": 41, "Chemistry": 39, "English": 51, "Computer Science": 45},
        },
        {
            "student_id": "SGA-109",
            "name": "Neha Kapoor",
            "department": "Data Science & AI",
            "semester": "Semester 4",
            "marks": {"Maths": 91, "Physics": 87, "Chemistry": 88, "English": 90, "Computer Science": 94},
        },
        {
            "student_id": "SGA-110",
            "name": "Devansh Joshi",
            "department": "Electronics & Communication",
            "semester": "Semester 2",
            "marks": {"Maths": 72, "Physics": 28, "Chemistry": 66, "English": 74, "Computer Science": 70},
        },
        {
            "student_id": "SGA-111",
            "name": "Tanvi Bansal",
            "department": "Mechanical Engineering",
            "semester": "Semester 6",
            "marks": {"Maths": 31, "Physics": 38, "Chemistry": 29, "English": 48, "Computer Science": 42},
        },
        {
            "student_id": "SGA-112",
            "name": "Siddharth Roy",
            "department": "Civil Engineering",
            "semester": "Semester 2",
            "marks": {"Maths": 24, "Physics": 26, "Chemistry": 22, "English": 33, "Computer Science": 30},
        },
    ]

    sample_records: list[dict[str, Any]] = []
    for item in raw_samples:
        sample_records.append(
            build_student_record(
                student_id=item["student_id"],
                name=item["name"],
                department=item["department"],
                semester=item["semester"],
                marks=item["marks"],
                is_sample=True,
            )
        )
    return sample_records
