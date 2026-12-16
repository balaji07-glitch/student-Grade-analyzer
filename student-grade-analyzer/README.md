# 🎓 Student Grade Analyzer

**Smart Academic Performance & Analytics Platform**

Student Grade Analyzer is a Python-based academic analytics SaaS dashboard built with **Streamlit**, **Plotly**, **Pandas**, and **ReportLab**. It empowers teachers, students, educational institutions, and academic administrators to manage student marks, automate grade and pass/fail evaluations, rank students fairly, explore visual class analytics, and generate downloadable PDF and text report cards.

---

## ✨ Key Features

- **Dark Futuristic SaaS Dashboard:** Deep navy and midnight-purple theme with glassmorphism KPI cards, purple-to-indigo gradient navigation, and cyan highlights.
- **Interactive Plotly Visuals:** Student performance comparison, subject-wise performance (with pass threshold line), grade distribution donut chart, pass vs. fail donut chart, and class-average benchmark chart.
- **Student Registration & Marks Entry:** Strict input validation, duplicate Student ID prevention, automatic calculation of total, average, grade, pass/fail, failed subjects, and celebratory balloons for `90%+` averages.
- **Searchable Student Directory:** Filter by department, grade, or pass/fail status, search by name or ID, sort dynamically, and inspect or remove individual student records.
- **Podium Leaderboard:** Gold, Silver, and Bronze podium cards with progress bars and fair competition-style tie handling.
- **Detailed Academic Analytics:** Subject-wise average/highest/lowest statistics, score spread box plots, and multi-student subject comparison charts.
- **Report Cards (PDF & TXT):** Official dark-styled on-screen report card with subject progress bars and one-click PDF (ReportLab) and plain-text downloads.
- **CSV Import / Export & Demo Mode:** Validate and bulk-import CSV rosters, export full marksheets or class summaries, and optionally load 12 synthetic demonstration students on explicit click.

---

## 🛠️ Technologies Used

- **Python 3** — Core language for all application logic
- **Streamlit** — Interactive web UI and session state management
- **Plotly** — Interactive dark-themed charts and tooltips
- **Pandas** — DataFrames and CSV import/export processing
- **ReportLab** — Free PDF report card generation

---

## 📁 Project Structure

```text
student-grade-analyzer/
│
├── app.py                  # Streamlit UI, navigation, styling, and charts
├── analyzer.py             # Pure Python calculation, validation, and PDF/CSV engine
├── requirements.txt        # Python package dependencies
├── README.md               # Project documentation
│
├── data/
│   └── students.csv        # Local CSV persistence file
│
├── reports/                # Saved plain-text report cards
│
└── .streamlit/
    └── config.toml         # Dark theme configuration
```

---

## 🧠 Fundamental Python Concepts Used

- **Variables & Data Types:** `int`, `float`, `str`, `bool` across scores, percentages, metadata, and validation flags.
- **Conditionals (`if` / `elif` / `else`):** Grading scale (`A+` through `F`), strict pass/fail checks, and validation rules.
- **Loops (`for` & `while`):** Iterating over subjects and student records (`for`), and assigning tie-aware rankings (`while`).
- **Modular Functions:** Clean separation between UI (`app.py`) and calculation engine (`analyzer.py`).
- **Lists & Dictionaries:** `list[dict]` for the class roster and `dict` for each student's profile, marks, and subject stats.
- **Exception Handling (`try` / `except` / `finally`):** Safe numeric parsing, CSV I/O, and file/buffer cleanup.
- **File Handling:** Reading and writing `data/students.csv` and saving reports into `reports/`.

---

## 💻 Installation & Running Locally (Windows 11 / VS Code)

1. **Clone or open the project folder in VS Code:**
   ```bash
   git clone https://github.com/YOUR_USERNAME/student-grade-analyzer.git
   cd student-grade-analyzer
   ```

2. **Create and activate a virtual environment (recommended):**
   ```bash
   python -m venv .venv
   .venv\Scripts\activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run the application:**
   ```bash
   streamlit run app.py
   ```

---

## 📸 Screenshots

> _Add screenshots of your Dashboard, Rankings Podium, Analytics, and Report Card views here after running locally or deploying._

- **Dashboard Overview:** `![Dashboard Screenshot](assets/dashboard.png)`
- **Rankings Leaderboard:** `![Rankings Screenshot](assets/rankings.png)`
- **Student Report Card:** `![Report Card Screenshot](assets/report_card.png)`

---

## 🔗 Links

- **GitHub Repository:** `https://github.com/YOUR_USERNAME/student-grade-analyzer`
- **Live Demo (Streamlit Community Cloud):** `https://YOUR_APP_URL.streamlit.app`
