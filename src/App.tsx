import React, { useEffect, useMemo, useRef, useState } from 'react';
import {
  Award,
  BarChart3,
  BookOpen,
  CheckCircle2,
  Download,
  FileSpreadsheet,
  FileText,
  GraduationCap,
  Medal,
  PlusCircle,
  Search,
  Trash2,
  Trophy,
  Upload,
  Users,
  X,
} from 'lucide-react';
import {
  GradeDistributionDonut,
  PassFailDonut,
  PerformanceVsAverageChart,
  StudentComparisonLineChart,
  StudentPerformanceChart,
  SubjectPerformanceChart,
} from './components/Charts';
import { GradeLetter, RankedStudent, StudentRecord, SubjectName } from './types';
import {
  APP_NAME,
  APP_TAGLINE,
  APP_VERSION,
  DEPARTMENTS,
  GRADE_COLORS,
  GRADE_ORDER,
  GRADE_RULES,
  MAX_MARKS,
  MIN_MARKS,
  PASS_MARK,
  SEMESTERS,
  SUBJECTS,
  TOTAL_MAX_MARKS,
  buildStudentRecord,
  calculateClassAverage,
  calculateGrade,
  calculateGradeDistribution,
  calculatePassSummary,
  calculateRankings,
  calculateSubjectStatistics,
  exportClassSummaryCsv,
  exportStudentsToCsv,
  generateCsvTemplate,
  generateStudentReportPdfBlob,
  generateStudentReportText,
  getSampleStudents,
  parseCsvText,
  validateMarks,
  validateStudent,
} from './utils/analyzer';

const STORAGE_KEY = 'sga_students_v1';

const SECTION_LINKS = [
  { href: '#overview', label: 'Overview' },
  { href: '#register', label: 'Add Student' },
  { href: '#directory', label: 'Directory' },
  { href: '#analytics', label: 'Analytics' },
  { href: '#reports', label: 'Reports' },
];

function downloadBlob(blob: Blob, filename: string): void {
  const url = URL.createObjectURL(blob);
  const anchor = document.createElement('a');
  anchor.href = url;
  anchor.download = filename;
  document.body.appendChild(anchor);
  anchor.click();
  document.body.removeChild(anchor);
  URL.revokeObjectURL(url);
}

function downloadText(content: string, filename: string, mimeType: string): void {
  downloadBlob(new Blob([content], { type: mimeType }), filename);
}

const GradeBadge: React.FC<{ grade: GradeLetter }> = ({ grade }) => {
  const color = GRADE_COLORS[grade];
  return (
    <span
      className="inline-flex items-center rounded-md px-2 py-0.5 text-xs font-semibold font-mono-num"
      style={{
        backgroundColor: `${color}22`,
        color,
        border: `1px solid ${color}55`,
      }}
    >
      {grade}
    </span>
  );
};

const ResultLabel: React.FC<{ result: 'Pass' | 'Fail' }> = ({ result }) => {
  if (result === 'Pass') {
    return (
      <span className="inline-flex items-center gap-1 rounded-md border border-emerald-500/40 bg-emerald-500/15 px-2 py-0.5 text-xs font-semibold text-emerald-300">
        Pass
      </span>
    );
  }
  return (
    <span className="inline-flex items-center gap-1 rounded-md border border-rose-500/40 bg-rose-500/15 px-2 py-0.5 text-xs font-semibold text-rose-300">
      Fail
    </span>
  );
};

export default function App() {
  const [students, setStudents] = useState<StudentRecord[]>(() => {
    try {
      const saved = localStorage.getItem(STORAGE_KEY);
      if (!saved) return [];
      const parsed = JSON.parse(saved);
      return Array.isArray(parsed) ? parsed : [];
    } catch {
      return [];
    }
  });

  const [toastMessage, setToastMessage] = useState<string | null>(null);
  const [showCelebration, setShowCelebration] = useState(false);

  // Registration & marks entry form state
  const [formName, setFormName] = useState('');
  const [formId, setFormId] = useState('');
  const [formDept, setFormDept] = useState(DEPARTMENTS[0]);
  const [formSem, setFormSem] = useState(SEMESTERS[3]);
  const [formMarks, setFormMarks] = useState<Record<SubjectName, string>>({
    Maths: '0',
    Physics: '0',
    Chemistry: '0',
    English: '0',
    'Computer Science': '0',
  });
  const [formErrors, setFormErrors] = useState<string[]>([]);
  const [lastAddedStudent, setLastAddedStudent] = useState<StudentRecord | null>(null);

  // Directory filters
  const [searchQuery, setSearchQuery] = useState('');
  const [filterDept, setFilterDept] = useState('All');
  const [filterGrade, setFilterGrade] = useState('All');
  const [filterResult, setFilterResult] = useState('All');
  const [sortBy, setSortBy] = useState<'avg_desc' | 'avg_asc' | 'total_desc' | 'total_asc'>('avg_desc');
  const [inspectedId, setInspectedId] = useState<string>('');

  // Analytics filters
  const [analyticsDept, setAnalyticsDept] = useState('All Departments');
  const [analyticsResult, setAnalyticsResult] = useState('All Results');
  const [compareIds, setCompareIds] = useState<string[]>([]);

  // Reports
  const [selectedReportId, setSelectedReportId] = useState<string>('');

  // Import/Export & Clear confirmation
  const [confirmClearAll, setConfirmClearAll] = useState(false);
  const [csvImportSummary, setCsvImportSummary] = useState<{ added: number; errors: string[] } | null>(null);
  const fileInputRef = useRef<HTMLInputElement | null>(null);

  useEffect(() => {
    try {
      localStorage.setItem(STORAGE_KEY, JSON.stringify(students));
    } catch {
      // Ignore storage quota errors
    }
  }, [students]);

  useEffect(() => {
    if (!toastMessage) return;
    const timer = window.setTimeout(() => setToastMessage(null), 3500);
    return () => window.clearTimeout(timer);
  }, [toastMessage]);

  useEffect(() => {
    if (!showCelebration) return;
    const timer = window.setTimeout(() => setShowCelebration(false), 2800);
    return () => window.clearTimeout(timer);
  }, [showCelebration]);

  const rankedStudents = useMemo(() => calculateRankings(students), [students]);
  const classAverage = useMemo(() => calculateClassAverage(students), [students]);
  const passSummary = useMemo(() => calculatePassSummary(students), [students]);
  const subjectStats = useMemo(() => calculateSubjectStatistics(students), [students]);
  const gradeDistribution = useMemo(() => calculateGradeDistribution(students), [students]);
  const topper = rankedStudents[0] ?? null;
  const sampleCount = useMemo(() => students.filter((s) => s.isSample).length, [students]);

  const formattedDate = useMemo(
    () =>
      new Intl.DateTimeFormat('en-US', {
        weekday: 'short',
        day: '2-digit',
        month: 'short',
        year: 'numeric',
      }).format(new Date()),
    [],
  );

  const handleLoadSampleData = () => {
    const sample = getSampleStudents();
    const existingIds = new Set(students.map((s) => s.studentId.trim().toLowerCase()));
    const toAdd = sample.filter((s) => !existingIds.has(s.studentId.trim().toLowerCase()));
    if (toAdd.length > 0) {
      setStudents((prev) => [...prev, ...toAdd]);
      setToastMessage(`Loaded ${toAdd.length} demonstration student records.`);
    } else {
      setToastMessage('All 12 demonstration student records are already loaded.');
    }
  };

  const handleClearAll = () => {
    setStudents([]);
    setLastAddedStudent(null);
    setConfirmClearAll(false);
    setCsvImportSummary(null);
    setInspectedId('');
    setSelectedReportId('');
    setToastMessage('All student records cleared.');
  };

  const handleAddStudentSubmit = (e: React.FormEvent) => {
    e.preventDefault();
    const stuValidation = validateStudent(formId, formName, formDept, formSem, students);
    const marksValidation = validateMarks(formMarks);
    const combinedErrors = [...stuValidation.errors, ...marksValidation.errors];

    if (combinedErrors.length > 0) {
      setFormErrors(combinedErrors);
      return;
    }

    const newRecord = buildStudentRecord(
      formId,
      formName,
      formDept,
      formSem,
      marksValidation.cleanedMarks,
      false,
    );

    setStudents((prev) => [...prev, newRecord]);
    setFormErrors([]);
    setLastAddedStudent(newRecord);
    setInspectedId(newRecord.studentId);
    setSelectedReportId(newRecord.studentId);
    setFormName('');
    setFormId('');
    setFormMarks({
      Maths: '0',
      Physics: '0',
      Chemistry: '0',
      English: '0',
      'Computer Science': '0',
    });

    if (newRecord.average >= 90) {
      setShowCelebration(true);
      setToastMessage(`Outstanding! ${newRecord.name} scored ${newRecord.average.toFixed(2)}% (Grade A+).`);
    } else {
      setToastMessage(`Registered ${newRecord.name} (${newRecord.studentId}).`);
    }
  };

  const handleDeleteStudent = (studentId: string) => {
    const target = students.find((s) => s.studentId === studentId);
    setStudents((prev) => prev.filter((s) => s.studentId !== studentId));
    if (inspectedId === studentId) setInspectedId('');
    if (selectedReportId === studentId) setSelectedReportId('');
    if (target) setToastMessage(`Deleted ${target.name} (${target.studentId}).`);
  };

  const handleCsvUpload = (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      const text = typeof reader.result === 'string' ? reader.result : '';
      const { validRecords, errors } = parseCsvText(text, students);
      if (validRecords.length > 0) {
        setStudents((prev) => [...prev, ...validRecords]);
      }
      setCsvImportSummary({ added: validRecords.length, errors });
      setToastMessage(
        validRecords.length > 0
          ? `Imported ${validRecords.length} valid student record(s).`
          : 'No valid records imported from CSV.',
      );
    };
    reader.readAsText(file);
    e.target.value = '';
  };

  // Filtered directory list
  const filteredDirectory = useMemo(() => {
    const q = searchQuery.trim().toLowerCase();
    const list = rankedStudents.filter((s) => {
      if (q && !s.name.toLowerCase().includes(q) && !s.studentId.toLowerCase().includes(q)) return false;
      if (filterDept !== 'All' && s.department !== filterDept) return false;
      if (filterGrade !== 'All' && s.grade !== filterGrade) return false;
      if (filterResult !== 'All' && s.result !== filterResult) return false;
      return true;
    });
    list.sort((a, b) => {
      if (sortBy === 'avg_desc') return b.average - a.average || a.rank - b.rank;
      if (sortBy === 'avg_asc') return a.average - b.average || b.rank - a.rank;
      if (sortBy === 'total_desc') return b.total - a.total || a.rank - b.rank;
      return a.total - b.total || b.rank - a.rank;
    });
    return list;
  }, [rankedStudents, searchQuery, filterDept, filterGrade, filterResult, sortBy]);

  const inspectedStudent: RankedStudent | null = useMemo(() => {
    if (filteredDirectory.length === 0) return null;
    return filteredDirectory.find((s) => s.studentId === inspectedId) ?? filteredDirectory[0];
  }, [filteredDirectory, inspectedId]);

  const reportStudent: RankedStudent | null = useMemo(() => {
    if (rankedStudents.length === 0) return null;
    return rankedStudents.find((s) => s.studentId === selectedReportId) ?? rankedStudents[0];
  }, [rankedStudents, selectedReportId]);

  // Analytics filtered set
  const analyticsStudents = useMemo(
    () =>
      rankedStudents.filter((s) => {
        if (analyticsDept !== 'All Departments' && s.department !== analyticsDept) return false;
        if (analyticsResult === 'Pass Only' && s.result !== 'Pass') return false;
        if (analyticsResult === 'Fail Only' && s.result !== 'Fail') return false;
        return true;
      }),
    [rankedStudents, analyticsDept, analyticsResult],
  );

  const analyticsAvg = useMemo(() => calculateClassAverage(analyticsStudents), [analyticsStudents]);
  const analyticsPass = useMemo(() => calculatePassSummary(analyticsStudents), [analyticsStudents]);
  const analyticsSubStats = useMemo(() => calculateSubjectStatistics(analyticsStudents), [analyticsStudents]);
  const analyticsGrades = useMemo(() => calculateGradeDistribution(analyticsStudents), [analyticsStudents]);
  const analyticsTopper = analyticsStudents[0] ?? null;

  const effectiveCompareIds = useMemo(() => {
    const validSet = new Set(analyticsStudents.map((s) => s.studentId));
    const kept = compareIds.filter((id) => validSet.has(id));
    if (kept.length > 0) return kept;
    return analyticsStudents.slice(0, 4).map((s) => s.studentId);
  }, [analyticsStudents, compareIds]);

  const comparedStudents = useMemo(
    () => analyticsStudents.filter((s) => effectiveCompareIds.includes(s.studentId)),
    [analyticsStudents, effectiveCompareIds],
  );

  const bestAnalyticsSubject = useMemo(
    () => [...analyticsSubStats].sort((a, b) => b.average - a.average)[0],
    [analyticsSubStats],
  );
  const lowestAnalyticsSubject = useMemo(
    () => [...analyticsSubStats].sort((a, b) => a.average - b.average)[0],
    [analyticsSubStats],
  );

  return (
    <div className="glass-canvas relative min-h-screen text-slate-50 overflow-x-hidden">
      {/* Ambient glowing mesh orbs for frosted-glass refraction */}
      <div className="pointer-events-none fixed inset-0 overflow-hidden">
        <div className="absolute -top-24 -left-20 h-96 w-96 rounded-full bg-violet-600/25 blur-[110px]" />
        <div className="absolute top-1/4 right-0 h-[28rem] w-[28rem] rounded-full bg-cyan-500/18 blur-[120px]" />
        <div className="absolute -bottom-24 left-1/3 h-96 w-96 rounded-full bg-indigo-500/20 blur-[120px]" />
      </div>

      {/* Confetti overlay for >= 90% student registration */}
      {showCelebration &&
        Array.from({ length: 28 }).map((_, i) => (
          <div
            key={i}
            className="confetti-piece"
            style={{
              left: `${(i * 3.6) % 100}%`,
              backgroundColor: ['#8B5CF6', '#06B6D4', '#22C55E', '#F59E0B', '#EC4899'][i % 5],
              animationDelay: `${(i % 7) * 0.08}s`,
            }}
          />
        ))}

      {/* Toast Notification */}
      {toastMessage && (
        <div className="glass-surface fixed bottom-5 right-5 z-50 flex items-center gap-2.5 rounded-2xl px-4 py-3 text-sm font-medium text-slate-100">
          <CheckCircle2 className="h-4 w-4 text-cyan-300 shrink-0" />
          <span>{toastMessage}</span>
          <button
            type="button"
            onClick={() => setToastMessage(null)}
            className="ml-2 text-slate-400 hover:text-white cursor-pointer"
            aria-label="Close notification"
          >
            <X className="h-4 w-4" />
          </button>
        </div>
      )}

      {/* Single-Row Top Bar (Section Jump Navigation) */}
      <header className="glass-sidebar sticky top-0 z-30 border-b border-white/15 border-r-0">
        <div className="mx-auto flex max-w-[1400px] items-center justify-between gap-8 px-4 py-3 sm:px-6 lg:px-8">
          <a
            href="#overview"
            className="flex items-center gap-2.5 font-display text-base font-bold tracking-tight text-slate-50 whitespace-nowrap shrink-0"
          >
            <span className="glass-cta flex h-8 w-8 items-center justify-center rounded-lg text-white">
              <GraduationCap className="h-4 w-4" />
            </span>
            <span>{APP_NAME}</span>
          </a>

          <nav className="hidden lg:flex items-center gap-6 text-sm font-medium text-slate-300">
            {SECTION_LINKS.map((item) => (
              <a
                key={item.href}
                href={item.href}
                className="hover:text-white hover:underline underline-offset-4 transition-colors whitespace-nowrap shrink-0"
              >
                {item.label}
              </a>
            ))}
          </nav>

          <a
            href="#register"
            className="glass-cta inline-flex items-center gap-2 rounded-xl px-4 py-2 text-xs sm:text-sm font-semibold text-white hover:opacity-95 whitespace-nowrap shrink-0"
          >
            <PlusCircle className="h-4 w-4" />
            Add Student
          </a>
        </div>
      </header>

      {/* Unified Single-Page Workspace */}
      <main className="relative z-10 mx-auto w-full max-w-[1400px] px-4 py-6 sm:px-6 lg:px-8 space-y-10">
        {/* SECTION 1: HERO HEADER & KPI OVERVIEW */}
        <section id="overview" className="scroll-mt-20 space-y-6">
          <div className="glass-surface rounded-2xl px-6 py-5 flex flex-wrap items-center justify-between gap-4">
            <div>
              <h1 className="font-display text-2xl sm:text-3xl font-extrabold tracking-tight text-slate-50">
                STUDENT GRADE ANALYZER
              </h1>
              <p className="mt-1 text-sm text-slate-300/85">{APP_TAGLINE}</p>
              <p className="mt-2 text-xs text-cyan-200/90">
                Welcome back, Academic Administrator · {formattedDate} ·{' '}
                <span className="font-mono-num text-cyan-300">{students.length} Students</span>
                {sampleCount > 0 ? ` · ${sampleCount} Demo Records Active` : ''} ·{' '}
                <span className="font-mono-num text-emerald-300">
                  {passSummary.passPercentage.toFixed(1)}% Pass Rate
                </span>
              </p>
            </div>

            <div className="flex flex-wrap items-center gap-3">
              <button
                type="button"
                onClick={handleLoadSampleData}
                className="glass-control inline-flex items-center gap-2 rounded-xl px-4 py-2 text-xs sm:text-sm font-semibold text-slate-100 hover:bg-white/12 whitespace-nowrap cursor-pointer"
              >
                Load 12 Demo Students
              </button>

              {!confirmClearAll ? (
                <button
                  type="button"
                  disabled={students.length === 0}
                  onClick={() => setConfirmClearAll(true)}
                  className="inline-flex items-center gap-1.5 rounded-xl border border-rose-400/35 bg-rose-500/15 px-4 py-2 text-xs sm:text-sm font-semibold text-rose-200 disabled:opacity-40 whitespace-nowrap cursor-pointer"
                >
                  <Trash2 className="h-3.5 w-3.5" />
                  Clear Data
                </button>
              ) : (
                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    onClick={handleClearAll}
                    className="rounded-xl bg-rose-600 px-3.5 py-2 text-xs font-semibold text-white whitespace-nowrap cursor-pointer"
                  >
                    Confirm Clear
                  </button>
                  <button
                    type="button"
                    onClick={() => setConfirmClearAll(false)}
                    className="glass-control rounded-xl px-3.5 py-2 text-xs text-slate-200 whitespace-nowrap cursor-pointer"
                  >
                    Cancel
                  </button>
                </div>
              )}
            </div>
          </div>

          {/* Empty Banner (shown when 0 students without hiding the rest of the workspace) */}
          {students.length === 0 && (
            <div className="glass-surface rounded-2xl border-dashed border-white/25 px-6 py-7 flex flex-wrap items-center justify-between gap-4">
              <div className="flex items-start gap-4">
                <div className="glass-control flex h-12 w-12 shrink-0 items-center justify-center rounded-xl text-cyan-300">
                  <BarChart3 className="h-6 w-6" />
                </div>
                <div>
                  <h2 className="font-display text-lg font-bold text-slate-50">No Academic Records Yet</h2>
                  <p className="mt-1 max-w-2xl text-xs sm:text-sm text-slate-300">
                    Register a student in the form right below, upload a CSV roster, or load the 12-student demonstration dataset to populate all charts, rankings, analytics, and report cards.
                  </p>
                </div>
              </div>
              <button
                type="button"
                onClick={handleLoadSampleData}
                className="glass-cta inline-flex items-center gap-2 rounded-xl px-5 py-2.5 text-sm font-semibold text-white whitespace-nowrap cursor-pointer"
              >
                Load Sample Data (12 Demo Students)
              </button>
            </div>
          )}

          {/* 5 KPI Cards */}
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-5">
            <div className="glass-surface glass-surface-hover rounded-2xl p-4">
              <div className="flex items-center justify-between text-xs font-semibold uppercase tracking-wider text-slate-300">
                <span>Total Students</span>
                <Users className="h-4 w-4 text-violet-300" />
              </div>
              <div className="mt-2 font-mono-num text-3xl font-extrabold text-slate-50">
                {passSummary.totalStudents}
              </div>
              <div className="mt-1 text-xs text-slate-300/80">Active registered profiles</div>
            </div>

            <div className="glass-surface glass-surface-hover rounded-2xl p-4">
              <div className="flex items-center justify-between text-xs font-semibold uppercase tracking-wider text-slate-300">
                <span>Class Average</span>
                <BarChart3 className="h-4 w-4 text-cyan-300" />
              </div>
              <div className="mt-2 font-mono-num text-3xl font-extrabold text-cyan-300">
                {classAverage.toFixed(2)}%
              </div>
              <div className="mt-1 text-xs text-slate-300/80">
                {students.length > 0 ? `Grade ${calculateGrade(classAverage)} overall pace` : 'Awaiting marks'}
              </div>
            </div>

            <div className="glass-surface glass-surface-hover rounded-2xl p-4">
              <div className="flex items-center justify-between text-xs font-semibold uppercase tracking-wider text-slate-300">
                <span>Pass Percentage</span>
                <CheckCircle2 className="h-4 w-4 text-emerald-300" />
              </div>
              <div className="mt-2 font-mono-num text-3xl font-extrabold text-emerald-300">
                {passSummary.passPercentage.toFixed(1)}%
              </div>
              <div className="mt-1 text-xs text-slate-300/80">{passSummary.passedCount} passed all subjects</div>
            </div>

            <div className="glass-surface glass-surface-hover rounded-2xl p-4">
              <div className="flex items-center justify-between text-xs font-semibold uppercase tracking-wider text-slate-300">
                <span>Failed Students</span>
                <Award className="h-4 w-4 text-rose-300" />
              </div>
              <div className="mt-2 font-mono-num text-3xl font-extrabold text-rose-300">
                {passSummary.failedCount}
              </div>
              <div className="mt-1 text-xs text-slate-300/80">
                {passSummary.failPercentage.toFixed(1)}% below 35 in ≥1 subject
              </div>
            </div>

            <div className="glass-surface glass-surface-hover rounded-2xl border-amber-300/35 p-4">
              <div className="flex items-center justify-between text-xs font-semibold uppercase tracking-wider text-slate-300">
                <span>Topper</span>
                <Trophy className="h-4 w-4 text-amber-300" />
              </div>
              <div className="mt-2 font-display text-lg font-bold text-amber-200 truncate">
                {topper ? topper.name : '—'}
              </div>
              <div className="mt-1 font-mono-num text-xs text-slate-200">
                {topper ? `${topper.average.toFixed(2)}% · Grade ${topper.grade}` : 'No records yet'}
              </div>
            </div>
          </div>
        </section>

        {/* SECTION 2: STUDENT REGISTRATION & MARKS ENTRY */}
        <section id="register" className="scroll-mt-20 space-y-5">
          <form onSubmit={handleAddStudentSubmit} className="glass-surface rounded-2xl p-6 space-y-5">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <div>
                <h2 className="font-display text-lg font-bold text-slate-50">
                  Student Registration & Marks Entry
                </h2>
                <p className="text-xs text-slate-300/80 mt-0.5">
                  All marks must be between 0 and 100. Minimum {PASS_MARK} marks required in every subject to pass. Students scoring 90%+ average trigger celebration confetti.
                </p>
              </div>
            </div>

            {formErrors.length > 0 && (
              <div className="rounded-xl border border-rose-500/40 bg-rose-500/10 p-4 text-xs text-rose-200 space-y-1">
                {formErrors.map((err, i) => (
                  <div key={i}>• {err}</div>
                ))}
              </div>
            )}

            <div className="grid grid-cols-1 gap-4 md:grid-cols-4">
              <div>
                <label className="block text-xs font-semibold text-slate-300 mb-1.5">Student Name *</label>
                <input
                  type="text"
                  value={formName}
                  onChange={(e) => setFormName(e.target.value)}
                  placeholder="e.g., Aarav Sharma"
                  className="glass-control w-full rounded-xl px-3.5 py-2.5 text-sm text-slate-100 placeholder-slate-400"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-300 mb-1.5">Student ID *</label>
                <input
                  type="text"
                  value={formId}
                  onChange={(e) => setFormId(e.target.value)}
                  placeholder="e.g., SGA-201"
                  className="glass-control w-full rounded-xl px-3.5 py-2.5 text-sm text-slate-100 placeholder-slate-400"
                />
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-300 mb-1.5">Department *</label>
                <select
                  value={formDept}
                  onChange={(e) => setFormDept(e.target.value)}
                  className="glass-control w-full rounded-xl px-3.5 py-2.5 text-sm text-slate-100 [&>option]:bg-[#0f172a] [&>option]:text-slate-100"
                >
                  {DEPARTMENTS.map((d) => (
                    <option key={d} value={d}>
                      {d}
                    </option>
                  ))}
                </select>
              </div>
              <div>
                <label className="block text-xs font-semibold text-slate-300 mb-1.5">Year / Semester *</label>
                <select
                  value={formSem}
                  onChange={(e) => setFormSem(e.target.value)}
                  className="glass-control w-full rounded-xl px-3.5 py-2.5 text-sm text-slate-100 [&>option]:bg-[#0f172a] [&>option]:text-slate-100"
                >
                  {SEMESTERS.map((sem) => (
                    <option key={sem} value={sem}>
                      {sem}
                    </option>
                  ))}
                </select>
              </div>
            </div>

            <div className="border-t border-white/10 pt-4">
              <div className="mb-3 text-xs font-semibold text-slate-300">Subject Marks (0–100)</div>
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-5">
                {SUBJECTS.map((sub) => (
                  <div key={sub}>
                    <label className="block text-xs font-medium text-slate-300/85 mb-1.5">{sub} *</label>
                    <input
                      type="number"
                      min={0}
                      max={100}
                      step="0.5"
                      value={formMarks[sub]}
                      onChange={(e) => setFormMarks((prev) => ({ ...prev, [sub]: e.target.value }))}
                      className="glass-control w-full rounded-xl px-3 py-2 text-sm font-mono-num text-slate-100"
                    />
                  </div>
                ))}
              </div>
            </div>

            <div className="flex justify-end">
              <button
                type="submit"
                className="glass-cta inline-flex items-center gap-2 rounded-xl px-6 py-2.5 text-sm font-semibold text-white hover:opacity-95 whitespace-nowrap cursor-pointer"
              >
                <CheckCircle2 className="h-4 w-4" />
                Register Student & Calculate Results
              </button>
            </div>
          </form>

          {lastAddedStudent && (
            <div className="glass-surface rounded-2xl border-emerald-400/35 p-5">
              <div className="flex flex-wrap items-center justify-between gap-2 mb-4">
                <div>
                  <h3 className="font-display text-base font-bold text-slate-50">
                    Instant Calculation Summary · {lastAddedStudent.name} ({lastAddedStudent.studentId})
                  </h3>
                  <p className="text-xs text-slate-300/80">
                    {lastAddedStudent.department} · {lastAddedStudent.semester}
                  </p>
                </div>
                <button
                  type="button"
                  onClick={() => setLastAddedStudent(null)}
                  className="text-xs text-slate-300 hover:text-white cursor-pointer"
                >
                  Dismiss
                </button>
              </div>
              <div className="grid grid-cols-2 gap-4 sm:grid-cols-5">
                <div>
                  <div className="text-xs text-slate-300/80">Total Marks</div>
                  <div className="mt-1 font-mono-num text-lg font-bold text-slate-100">
                    {lastAddedStudent.total.toFixed(2)} / {TOTAL_MAX_MARKS}
                  </div>
                </div>
                <div>
                  <div className="text-xs text-slate-300/80">Average</div>
                  <div className="mt-1 font-mono-num text-lg font-bold text-cyan-300">
                    {lastAddedStudent.average.toFixed(2)}%
                  </div>
                </div>
                <div>
                  <div className="text-xs text-slate-300/80">Grade</div>
                  <div className="mt-1.5">
                    <GradeBadge grade={lastAddedStudent.grade} />
                  </div>
                </div>
                <div>
                  <div className="text-xs text-slate-300/80">Result</div>
                  <div className="mt-1.5">
                    <ResultLabel result={lastAddedStudent.result} />
                  </div>
                </div>
                <div>
                  <div className="text-xs text-slate-300/80">Failed Subjects</div>
                  <div className="mt-1 text-sm font-semibold text-rose-300">
                    {lastAddedStudent.failedSubjects.length > 0
                      ? lastAddedStudent.failedSubjects.join(', ')
                      : 'None'}
                  </div>
                </div>
              </div>
            </div>
          )}
        </section>

        {/* SECTION 3: VISUAL PERFORMANCE CHARTS */}
        <section id="charts" className="scroll-mt-20 space-y-5">
          <div>
            <h2 className="font-display text-lg font-bold text-slate-50">Performance Charts</h2>
            <p className="text-xs text-slate-300/80">
              Interactive visual breakdown of student averages, subject scores, grade distribution, and pass vs fail split
            </p>
          </div>

          {students.length === 0 ? (
            <div className="glass-surface rounded-2xl p-8 text-center text-sm text-slate-300">
              Charts will appear automatically as soon as you add a student or load the 12 demo students.
            </div>
          ) : (
            <>
              <div className="grid grid-cols-1 gap-5 xl:grid-cols-2">
                <div className="glass-surface rounded-2xl p-5">
                  <h3 className="font-display text-base font-bold text-slate-50">Student Performance Chart</h3>
                  <p className="mb-3 text-xs text-slate-300/80">
                    Average marks across registered students (violet = Pass, red = Fail)
                  </p>
                  <StudentPerformanceChart students={rankedStudents} />
                </div>

                <div className="glass-surface rounded-2xl p-5">
                  <h3 className="font-display text-base font-bold text-slate-50">Subject-Wise Performance</h3>
                  <p className="mb-3 text-xs text-slate-300/80">
                    Class average, highest, and lowest marks across all 5 subjects
                  </p>
                  <SubjectPerformanceChart stats={subjectStats} />
                </div>
              </div>

              <div className="grid grid-cols-1 gap-5 xl:grid-cols-2">
                <div className="glass-surface rounded-2xl p-5">
                  <h3 className="font-display text-base font-bold text-slate-50">Grade Distribution</h3>
                  <p className="mb-4 text-xs text-slate-300/80">
                    Proportion of students across A+ through F grades
                  </p>
                  <GradeDistributionDonut distribution={gradeDistribution} />
                </div>

                <div className="glass-surface rounded-2xl p-5">
                  <h3 className="font-display text-base font-bold text-slate-50">Pass vs Fail Analysis</h3>
                  <p className="mb-4 text-xs text-slate-300/80">
                    Strict evaluation (≥ {PASS_MARK} marks required in every subject)
                  </p>
                  <PassFailDonut passed={passSummary.passedCount} failed={passSummary.failedCount} />
                </div>
              </div>

              <div className="glass-surface rounded-2xl p-5">
                <h3 className="font-display text-base font-bold text-slate-50">
                  Performance Overview — Student Averages vs Class Average
                </h3>
                <p className="mb-3 text-xs text-slate-300/80">
                  Comparing every student against the class benchmark of {classAverage.toFixed(2)}%
                </p>
                <PerformanceVsAverageChart students={rankedStudents} classAverage={classAverage} />
              </div>
            </>
          )}
        </section>

        {/* SECTION 4: ACADEMIC LEADERBOARD & RANKINGS */}
        <section id="rankings" className="scroll-mt-20 space-y-5">
          <div>
            <h2 className="font-display text-lg font-bold text-slate-50">
              Academic Leaderboard & Rankings
            </h2>
            <p className="text-xs text-slate-300/80">
              Ranked by average marks descending. Equal averages share the exact same rank fairly.
            </p>
          </div>

          {students.length === 0 ? (
            <div className="glass-surface rounded-2xl p-8 text-center text-sm text-slate-300">
              Gold, Silver, and Bronze podium standings will appear here once student marks are added.
            </div>
          ) : (
            <>
              <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
                {[0, 1, 2].map((idx) => {
                  const stu = rankedStudents[idx];
                  const styles = [
                    { border: 'border-amber-400/60', accent: 'text-amber-300' },
                    { border: 'border-slate-300/50', accent: 'text-slate-200' },
                    { border: 'border-orange-500/55', accent: 'text-orange-300' },
                  ][idx];

                  if (!stu) {
                    return (
                      <div
                        key={idx}
                        className="glass-surface rounded-2xl border-dashed border-white/20 p-6 text-center text-sm text-slate-400"
                      >
                        Podium spot #{idx + 1} open
                      </div>
                    );
                  }

                  return (
                    <div
                      key={stu.studentId}
                      className={`glass-surface glass-surface-hover rounded-2xl ${styles.border} p-5 flex flex-col justify-between`}
                    >
                      <div>
                        <div className="flex items-center justify-between">
                          <span className={`text-xs font-bold uppercase tracking-wider ${styles.accent}`}>
                            Rank #{stu.rank}
                          </span>
                          <Medal className={`h-5 w-5 ${styles.accent}`} />
                        </div>
                        <h3 className="mt-2 font-display text-lg font-bold text-slate-50">{stu.name}</h3>
                        <p className="text-xs text-slate-300/80">
                          {stu.studentId} · {stu.department}
                        </p>
                      </div>

                      <div className="mt-5">
                        <div className="flex items-end justify-between">
                          <div>
                            <div className="text-[11px] uppercase text-slate-300/80">Average</div>
                            <div className="font-mono-num text-2xl font-extrabold text-cyan-300">
                              {stu.average.toFixed(2)}%
                            </div>
                          </div>
                          <div className="text-right">
                            <div className="text-[11px] uppercase text-slate-300/80">Total</div>
                            <div className="font-mono-num text-sm font-bold text-slate-100">
                              {stu.total.toFixed(0)} / {TOTAL_MAX_MARKS}
                            </div>
                          </div>
                          <GradeBadge grade={stu.grade} />
                        </div>
                        <div className="mt-3 h-2 w-full overflow-hidden rounded-full bg-white/10">
                          <div
                            className="h-full rounded-full bg-gradient-to-r from-[#8B5CF6] to-[#06B6D4]"
                            style={{ width: `${Math.min(100, stu.average)}%` }}
                          />
                        </div>
                      </div>
                    </div>
                  );
                })}
              </div>

              {rankedStudents.length > 3 && (
                <div className="glass-surface overflow-x-auto rounded-2xl">
                  <table className="w-full text-left text-sm">
                    <thead className="border-b border-white/12 bg-white/[0.06] text-xs uppercase tracking-wider text-slate-200">
                      <tr>
                        <th className="px-4 py-3">Rank</th>
                        <th className="px-4 py-3">Student ID</th>
                        <th className="px-4 py-3">Student Name</th>
                        <th className="px-4 py-3 text-right">Total</th>
                        <th className="px-4 py-3 text-right">Average</th>
                        <th className="px-4 py-3 text-center">Grade</th>
                        <th className="px-4 py-3">Progress</th>
                        <th className="px-4 py-3 text-center">Result</th>
                      </tr>
                    </thead>
                    <tbody className="divide-y divide-white/8">
                      {rankedStudents.slice(3).map((s) => (
                        <tr key={s.studentId} className="hover:bg-white/[0.07]">
                          <td className="px-4 py-3 font-mono-num font-bold">#{s.rank}</td>
                          <td className="px-4 py-3 font-mono-num text-xs text-indigo-300">{s.studentId}</td>
                          <td className="px-4 py-3 font-semibold text-slate-100">{s.name}</td>
                          <td className="px-4 py-3 text-right font-mono-num">
                            {s.total.toFixed(1)} / {TOTAL_MAX_MARKS}
                          </td>
                          <td className="px-4 py-3 text-right font-mono-num font-semibold text-cyan-300">
                            {s.average.toFixed(2)}%
                          </td>
                          <td className="px-4 py-3 text-center">
                            <GradeBadge grade={s.grade} />
                          </td>
                          <td className="px-4 py-3 min-w-[140px]">
                            <div className="h-2 w-full overflow-hidden rounded-full bg-white/10">
                              <div
                                className="h-full rounded-full bg-gradient-to-r from-[#8B5CF6] to-[#06B6D4]"
                                style={{ width: `${Math.min(100, s.average)}%` }}
                              />
                            </div>
                          </td>
                          <td className="px-4 py-3 text-center">
                            <ResultLabel result={s.result} />
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              )}
            </>
          )}
        </section>

        {/* SECTION 5: STUDENT DIRECTORY, SEARCH, FILTER & LIVE INSPECTOR */}
        <section id="directory" className="scroll-mt-20 space-y-4">
          <div className="flex flex-wrap items-center justify-between gap-2">
            <div>
              <h2 className="font-display text-lg font-bold text-slate-50">
                All Students Directory & Subject Inspector
              </h2>
              <p className="text-xs text-slate-300/80">
                Search, filter, sort, delete, or click any student row to inspect subject-by-subject scores
              </p>
            </div>
            <div className="text-xs text-slate-300/80">
              Showing <strong className="font-mono-num text-slate-100">{filteredDirectory.length}</strong> of{' '}
              <strong className="font-mono-num text-slate-100">{students.length}</strong> students
            </div>
          </div>

          {students.length === 0 ? (
            <div className="glass-surface rounded-2xl p-8 text-center text-sm text-slate-300">
              No student records yet. Add a student or import CSV data to populate the searchable directory.
            </div>
          ) : (
            <>
              <div className="glass-surface rounded-2xl p-4 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-5">
                <div className="relative lg:col-span-2">
                  <Search className="pointer-events-none absolute left-3 top-3 h-4 w-4 text-slate-300" />
                  <input
                    type="text"
                    value={searchQuery}
                    onChange={(e) => setSearchQuery(e.target.value)}
                    placeholder="Search by Student Name or ID..."
                    className="glass-control w-full rounded-xl pl-9 pr-3 py-2 text-sm text-slate-100 placeholder-slate-400"
                  />
                </div>
                <select
                  value={filterDept}
                  onChange={(e) => setFilterDept(e.target.value)}
                  className="glass-control rounded-xl px-3 py-2 text-sm text-slate-100 [&>option]:bg-[#0f172a] [&>option]:text-slate-100"
                >
                  <option value="All">All Departments</option>
                  {Array.from(new Set(students.map((s) => s.department))).map((d) => (
                    <option key={d} value={d}>
                      {d}
                    </option>
                  ))}
                </select>
                <select
                  value={filterGrade}
                  onChange={(e) => setFilterGrade(e.target.value)}
                  className="glass-control rounded-xl px-3 py-2 text-sm text-slate-100 [&>option]:bg-[#0f172a] [&>option]:text-slate-100"
                >
                  <option value="All">All Grades</option>
                  {GRADE_ORDER.map((g) => (
                    <option key={g} value={g}>
                      Grade {g}
                    </option>
                  ))}
                </select>
                <div className="flex gap-2">
                  <select
                    value={filterResult}
                    onChange={(e) => setFilterResult(e.target.value)}
                    className="glass-control w-1/2 rounded-xl px-2.5 py-2 text-sm text-slate-100 [&>option]:bg-[#0f172a] [&>option]:text-slate-100"
                  >
                    <option value="All">All Results</option>
                    <option value="Pass">Pass</option>
                    <option value="Fail">Fail</option>
                  </select>
                  <select
                    value={sortBy}
                    onChange={(e) => setSortBy(e.target.value as typeof sortBy)}
                    className="glass-control w-1/2 rounded-xl px-2.5 py-2 text-sm text-slate-100 [&>option]:bg-[#0f172a] [&>option]:text-slate-100"
                  >
                    <option value="avg_desc">Avg ↓</option>
                    <option value="avg_asc">Avg ↑</option>
                    <option value="total_desc">Total ↓</option>
                    <option value="total_asc">Total ↑</option>
                  </select>
                </div>
              </div>

              {filteredDirectory.length === 0 ? (
                <div className="glass-surface rounded-2xl p-8 text-center text-sm text-slate-300">
                  No students match the selected search or filter criteria.
                </div>
              ) : (
                <>
                  <div className="glass-surface overflow-x-auto rounded-2xl">
                    <table className="w-full text-left text-sm">
                      <thead className="border-b border-white/12 bg-white/[0.06] text-xs uppercase tracking-wider text-slate-200">
                        <tr>
                          <th className="px-4 py-3">Rank</th>
                          <th className="px-4 py-3">Student ID</th>
                          <th className="px-4 py-3">Student Name</th>
                          <th className="px-4 py-3">Department</th>
                          <th className="px-4 py-3 text-right">Total Marks</th>
                          <th className="px-4 py-3 text-right">Average</th>
                          <th className="px-4 py-3 text-center">Grade</th>
                          <th className="px-4 py-3 text-center">Result</th>
                          <th className="px-4 py-3 text-right">Action</th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-white/8">
                        {filteredDirectory.map((s) => (
                          <tr
                            key={s.studentId}
                            onClick={() => setInspectedId(s.studentId)}
                            className={`cursor-pointer transition-colors hover:bg-white/[0.07] ${
                              inspectedStudent?.studentId === s.studentId ? 'bg-white/[0.09]' : ''
                            }`}
                          >
                            <td className="px-4 py-3 font-mono-num font-bold text-slate-100">#{s.rank}</td>
                            <td className="px-4 py-3 font-mono-num text-xs text-indigo-300">{s.studentId}</td>
                            <td className="px-4 py-3 font-semibold text-slate-100">
                              {s.name}
                              {s.isSample && (
                                <span className="ml-2 text-[11px] font-normal text-amber-300">· Demo</span>
                              )}
                            </td>
                            <td className="px-4 py-3 text-slate-300">{s.department}</td>
                            <td className="px-4 py-3 text-right font-mono-num text-slate-200">
                              {s.total.toFixed(1)} / {TOTAL_MAX_MARKS}
                            </td>
                            <td className="px-4 py-3 text-right font-mono-num font-semibold text-cyan-300">
                              {s.average.toFixed(2)}%
                            </td>
                            <td className="px-4 py-3 text-center">
                              <GradeBadge grade={s.grade} />
                            </td>
                            <td className="px-4 py-3 text-center">
                              <ResultLabel result={s.result} />
                            </td>
                            <td className="px-4 py-3 text-right">
                              <button
                                type="button"
                                onClick={(e) => {
                                  e.stopPropagation();
                                  handleDeleteStudent(s.studentId);
                                }}
                                className="inline-flex items-center gap-1 rounded-lg border border-rose-400/35 bg-rose-500/15 px-2.5 py-1 text-xs text-rose-200 hover:bg-rose-500/25 cursor-pointer"
                              >
                                <Trash2 className="h-3.5 w-3.5" />
                                Delete
                              </button>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>

                  {inspectedStudent && (
                    <div className="glass-surface rounded-2xl p-5">
                      <div className="flex flex-wrap items-center justify-between gap-3 mb-4">
                        <div>
                          <h3 className="font-display text-base font-bold text-slate-50">
                            Student Details · {inspectedStudent.name} ({inspectedStudent.studentId})
                          </h3>
                          <p className="text-xs text-slate-300/80">
                            {inspectedStudent.department} · {inspectedStudent.semester} · Rank #
                            {inspectedStudent.rank} of {rankedStudents.length}
                          </p>
                        </div>
                        <a
                          href="#reports"
                          onClick={() => setSelectedReportId(inspectedStudent.studentId)}
                          className="glass-cta inline-flex items-center gap-2 rounded-xl px-4 py-2 text-xs font-semibold text-white whitespace-nowrap cursor-pointer"
                        >
                          <FileText className="h-3.5 w-3.5" />
                          Load in Report Card
                        </a>
                      </div>

                      <div className="grid grid-cols-2 gap-3 sm:grid-cols-5">
                        {SUBJECTS.map((sub) => {
                          const score = inspectedStudent.marks[sub];
                          const passedSub = score >= PASS_MARK;
                          return (
                            <div key={sub} className="glass-control rounded-xl p-3">
                              <div className="text-xs text-slate-300/80">{sub}</div>
                              <div className="mt-1 font-mono-num text-lg font-bold text-slate-100">
                                {score.toFixed(1)} / 100
                              </div>
                              <div
                                className={`mt-0.5 text-xs font-medium ${
                                  passedSub ? 'text-emerald-400' : 'text-rose-400'
                                }`}
                              >
                                {passedSub ? 'Pass' : `Fail (<${PASS_MARK})`}
                              </div>
                            </div>
                          );
                        })}
                      </div>

                      {inspectedStudent.failedSubjects.length > 0 && (
                        <div className="mt-3 rounded-xl border border-rose-500/35 bg-rose-500/10 px-3.5 py-2 text-xs text-rose-300">
                          Failed Subjects: {inspectedStudent.failedSubjects.join(', ')}
                        </div>
                      )}
                    </div>
                  )}
                </>
              )}
            </>
          )}
        </section>

        {/* SECTION 6: DETAILED ACADEMIC ANALYTICS & SUBJECT BREAKDOWN */}
        <section id="analytics" className="scroll-mt-20 space-y-5">
          <div className="glass-surface rounded-2xl p-4 flex flex-wrap items-center justify-between gap-4">
            <div>
              <h2 className="font-display text-lg font-bold text-slate-50">
                Detailed Academic Analytics & Comparison
              </h2>
              <p className="text-xs text-slate-300/80">
                Filter subject insights by department or result status and compare students head-to-head
              </p>
            </div>
            <div className="flex flex-wrap gap-3">
              <select
                value={analyticsDept}
                onChange={(e) => setAnalyticsDept(e.target.value)}
                className="glass-control rounded-xl px-3 py-2 text-sm text-slate-100 [&>option]:bg-[#0f172a] [&>option]:text-slate-100"
              >
                <option value="All Departments">All Departments</option>
                {Array.from(new Set(students.map((s) => s.department))).map((d) => (
                  <option key={d} value={d}>
                    {d}
                  </option>
                ))}
              </select>
              <select
                value={analyticsResult}
                onChange={(e) => setAnalyticsResult(e.target.value)}
                className="glass-control rounded-xl px-3 py-2 text-sm text-slate-100 [&>option]:bg-[#0f172a] [&>option]:text-slate-100"
              >
                <option value="All Results">All Results</option>
                <option value="Pass Only">Pass Only</option>
                <option value="Fail Only">Fail Only</option>
              </select>
            </div>
          </div>

          {students.length === 0 ? (
            <div className="glass-surface rounded-2xl p-8 text-center text-sm text-slate-300">
              Subject statistics and multi-student comparison tools will populate once records are added.
            </div>
          ) : analyticsStudents.length === 0 ? (
            <div className="glass-surface rounded-2xl border-amber-400/35 p-6 text-center text-sm text-amber-200">
              No students match the chosen analytics filters. Adjust filters to view statistics.
            </div>
          ) : (
            <>
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
                <div className="glass-surface glass-surface-hover rounded-2xl p-4">
                  <div className="text-xs text-slate-300/80">Filtered Average</div>
                  <div className="mt-1 font-mono-num text-2xl font-bold text-cyan-300">
                    {analyticsAvg.toFixed(2)}%
                  </div>
                  <div className="mt-1 text-xs text-slate-300/80">{analyticsStudents.length} students</div>
                </div>
                <div className="glass-surface glass-surface-hover rounded-2xl p-4">
                  <div className="text-xs text-slate-300/80">Pass / Fail Split</div>
                  <div className="mt-1 font-mono-num text-2xl font-bold text-emerald-300">
                    {analyticsPass.passPercentage.toFixed(1)}% Pass
                  </div>
                  <div className="mt-1 font-mono-num text-xs text-rose-300">
                    {analyticsPass.failPercentage.toFixed(1)}% Fail
                  </div>
                </div>
                <div className="glass-surface glass-surface-hover rounded-2xl p-4">
                  <div className="text-xs text-slate-300/80">Highest-Performing Subject</div>
                  <div className="mt-1 font-display text-lg font-bold text-slate-100">
                    {bestAnalyticsSubject?.subject ?? 'N/A'}
                  </div>
                  <div className="mt-1 font-mono-num text-xs text-cyan-300">
                    {bestAnalyticsSubject ? `${bestAnalyticsSubject.average.toFixed(2)} avg` : '—'}
                  </div>
                </div>
                <div className="glass-surface glass-surface-hover rounded-2xl p-4">
                  <div className="text-xs text-slate-300/80">Lowest-Performing Subject</div>
                  <div className="mt-1 font-display text-lg font-bold text-slate-100">
                    {lowestAnalyticsSubject?.subject ?? 'N/A'}
                  </div>
                  <div className="mt-1 font-mono-num text-xs text-amber-300">
                    {lowestAnalyticsSubject ? `${lowestAnalyticsSubject.average.toFixed(2)} avg` : '—'}
                  </div>
                </div>
              </div>

              {analyticsTopper && (
                <div className="glass-surface rounded-xl px-4 py-3 text-xs sm:text-sm text-slate-200">
                  Topper in current view: <strong>{analyticsTopper.name}</strong> ({analyticsTopper.studentId}) ·{' '}
                  {analyticsTopper.department} · Average{' '}
                  <strong className="font-mono-num text-cyan-300">
                    {analyticsTopper.average.toFixed(2)}%
                  </strong>{' '}
                  · Grade <strong>{analyticsTopper.grade}</strong>
                </div>
              )}

              <div className="glass-surface overflow-x-auto rounded-2xl">
                <table className="w-full text-left text-sm">
                  <thead className="border-b border-white/12 bg-white/[0.06] text-xs uppercase tracking-wider text-slate-200">
                    <tr>
                      <th className="px-4 py-3">Subject</th>
                      <th className="px-4 py-3 text-right">Average</th>
                      <th className="px-4 py-3">Highest Score</th>
                      <th className="px-4 py-3">Lowest Score</th>
                      <th className="px-4 py-3 text-right">Passed</th>
                      <th className="px-4 py-3 text-right">Failed</th>
                      <th className="px-4 py-3 text-right">Pass Rate</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-white/8">
                    {analyticsSubStats.map((st) => (
                      <tr key={st.subject} className="hover:bg-white/[0.07]">
                        <td className="px-4 py-3 font-semibold text-slate-100">{st.subject}</td>
                        <td className="px-4 py-3 text-right font-mono-num text-cyan-300">
                          {st.average.toFixed(2)}
                        </td>
                        <td className="px-4 py-3 font-mono-num text-xs text-emerald-300">
                          {st.highest.toFixed(1)} ({st.highestStudent})
                        </td>
                        <td className="px-4 py-3 font-mono-num text-xs text-amber-300">
                          {st.lowest.toFixed(1)} ({st.lowestStudent})
                        </td>
                        <td className="px-4 py-3 text-right font-mono-num">{st.passCount}</td>
                        <td className="px-4 py-3 text-right font-mono-num">{st.failCount}</td>
                        <td className="px-4 py-3 text-right font-mono-num font-semibold">
                          {st.passRate.toFixed(1)}%
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>

              <div className="grid grid-cols-1 gap-5 xl:grid-cols-2">
                <div className="glass-surface rounded-2xl p-5">
                  <h3 className="font-display text-base font-bold text-slate-50 mb-3">
                    Filtered Grade Distribution
                  </h3>
                  <GradeDistributionDonut distribution={analyticsGrades} />
                </div>

                <div className="glass-surface rounded-2xl p-5">
                  <h3 className="font-display text-base font-bold text-slate-50">
                    Student Subject Comparison
                  </h3>
                  <p className="text-xs text-slate-300/80 mb-3">
                    Toggle students below to compare marks across subjects
                  </p>
                  <div className="mb-3 flex flex-wrap gap-1.5">
                    {analyticsStudents.map((s) => {
                      const selected = effectiveCompareIds.includes(s.studentId);
                      return (
                        <button
                          key={s.studentId}
                          type="button"
                          onClick={() => {
                            setCompareIds((prev) => {
                              const base = prev.length > 0 ? prev : effectiveCompareIds;
                              return base.includes(s.studentId)
                                ? base.filter((id) => id !== s.studentId)
                                : [...base, s.studentId];
                            });
                          }}
                          className={`rounded-lg px-2.5 py-1 text-xs font-medium transition whitespace-nowrap cursor-pointer ${
                            selected
                              ? 'glass-cta text-white'
                              : 'glass-control text-slate-300 hover:text-white'
                          }`}
                        >
                          {s.name.split(' ')[0]}
                        </button>
                      );
                    })}
                  </div>
                  <StudentComparisonLineChart students={comparedStudents} />
                </div>
              </div>
            </>
          )}
        </section>

        {/* SECTION 7: OFFICIAL STUDENT REPORT CARD & DOWNLOADS */}
        <section id="reports" className="scroll-mt-20 space-y-5">
          <div>
            <h2 className="font-display text-lg font-bold text-slate-50">
              Individual Student Report Card & Export
            </h2>
            <p className="text-xs text-slate-300/80">
              Preview any student&apos;s official marksheet and download formatted PDF or plain-text report cards
            </p>
          </div>

          {students.length === 0 || !reportStudent ? (
            <div className="glass-surface rounded-2xl p-8 text-center text-sm text-slate-300">
              Add at least one student or load demo data to generate and download individual PDF and TXT report cards.
            </div>
          ) : (
            <>
              <div className="glass-surface rounded-2xl p-4 flex flex-wrap items-center justify-between gap-4">
                <div className="flex-1 min-w-[240px]">
                  <label className="block text-xs font-semibold text-slate-300/85 mb-1.5">
                    Select Student for Report Card
                  </label>
                  <select
                    value={reportStudent.studentId}
                    onChange={(e) => setSelectedReportId(e.target.value)}
                    className="glass-control w-full max-w-md rounded-xl px-3.5 py-2 text-sm text-slate-100 [&>option]:bg-[#0f172a] [&>option]:text-slate-100"
                  >
                    {rankedStudents.map((s) => (
                      <option key={s.studentId} value={s.studentId}>
                        {s.studentId} — {s.name} ({s.average.toFixed(2)}%)
                      </option>
                    ))}
                  </select>
                </div>

                <div className="flex flex-wrap gap-2.5">
                  <button
                    type="button"
                    onClick={() => {
                      const blob = generateStudentReportPdfBlob(reportStudent, rankedStudents.length);
                      downloadBlob(blob, `report_${reportStudent.studentId}.pdf`);
                      setToastMessage(`Downloaded PDF report for ${reportStudent.name}.`);
                    }}
                    className="glass-cta inline-flex items-center gap-2 rounded-xl px-4 py-2.5 text-xs sm:text-sm font-semibold text-white whitespace-nowrap cursor-pointer"
                  >
                    <Download className="h-4 w-4" />
                    Download PDF Report
                  </button>
                  <button
                    type="button"
                    onClick={() => {
                      const txt = generateStudentReportText(reportStudent, rankedStudents.length);
                      downloadText(txt, `report_${reportStudent.studentId}.txt`, 'text/plain;charset=utf-8');
                      setToastMessage(`Downloaded TXT report for ${reportStudent.name}.`);
                    }}
                    className="glass-control inline-flex items-center gap-2 rounded-xl px-4 py-2.5 text-xs sm:text-sm font-semibold text-slate-100 hover:bg-white/12 whitespace-nowrap cursor-pointer"
                  >
                    <FileText className="h-4 w-4" />
                    Download Text Report
                  </button>
                </div>
              </div>

              <div className="glass-surface rounded-2xl p-6 sm:p-7">
                <div className="flex flex-wrap items-start justify-between gap-4 border-b border-white/12 pb-5 mb-6">
                  <div>
                    <div className="text-xs font-bold uppercase tracking-wider text-violet-300">
                      {APP_NAME} · Official Student Report Card
                    </div>
                    <h3 className="mt-1 font-display text-2xl font-extrabold text-slate-50">
                      {reportStudent.name}
                    </h3>
                    <p className="mt-1 text-sm text-slate-300/85">
                      ID: <span className="font-mono-num text-slate-100">{reportStudent.studentId}</span> ·{' '}
                      {reportStudent.department} · {reportStudent.semester}
                    </p>
                  </div>
                  <div className="text-right">
                    <div className="text-xs uppercase tracking-wider text-slate-300/80">Class Rank</div>
                    <div className="font-mono-num text-2xl font-extrabold text-cyan-300">
                      #{reportStudent.rank}{' '}
                      <span className="text-sm font-normal text-slate-300/75">/ {rankedStudents.length}</span>
                    </div>
                  </div>
                </div>

                <div className="space-y-4 mb-6">
                  {SUBJECTS.map((sub) => {
                    const score = reportStudent.marks[sub];
                    const subPass = score >= PASS_MARK;
                    return (
                      <div key={sub}>
                        <div className="flex items-center justify-between text-sm mb-1.5">
                          <span className="font-medium text-slate-100">{sub}</span>
                          <div className="flex items-center gap-3">
                            <span className="font-mono-num font-semibold text-slate-100">
                              {score.toFixed(2)} / 100
                            </span>
                            <ResultLabel result={subPass ? 'Pass' : 'Fail'} />
                          </div>
                        </div>
                        <div className="h-2.5 w-full overflow-hidden rounded-full bg-white/10">
                          <div
                            className={`h-full rounded-full ${
                              subPass
                                ? 'bg-gradient-to-r from-[#8B5CF6] to-[#06B6D4]'
                                : 'bg-gradient-to-r from-rose-500 to-orange-500'
                            }`}
                            style={{ width: `${Math.min(100, score)}%` }}
                          />
                        </div>
                      </div>
                    );
                  })}
                </div>

                <div className="glass-control grid grid-cols-2 gap-4 rounded-xl p-4 sm:grid-cols-5">
                  <div>
                    <div className="text-xs text-slate-300/80">Total Marks</div>
                    <div className="mt-1 font-mono-num text-lg font-bold text-slate-100">
                      {reportStudent.total.toFixed(2)} / {TOTAL_MAX_MARKS}
                    </div>
                  </div>
                  <div>
                    <div className="text-xs text-slate-300/80">Average</div>
                    <div className="mt-1 font-mono-num text-lg font-bold text-cyan-300">
                      {reportStudent.average.toFixed(2)}%
                    </div>
                  </div>
                  <div>
                    <div className="text-xs text-slate-300/80">Grade</div>
                    <div className="mt-1.5">
                      <GradeBadge grade={reportStudent.grade} />
                    </div>
                  </div>
                  <div>
                    <div className="text-xs text-slate-300/80">Final Result</div>
                    <div className="mt-1.5">
                      <ResultLabel result={reportStudent.result} />
                    </div>
                  </div>
                  <div>
                    <div className="text-xs text-slate-300/80">Failed Subjects</div>
                    <div className="mt-1 text-sm font-semibold text-rose-300">
                      {reportStudent.failedSubjects.length > 0
                        ? reportStudent.failedSubjects.join(', ')
                        : 'None'}
                    </div>
                  </div>
                </div>
              </div>
            </>
          )}
        </section>

        {/* SECTION 8: CSV IMPORT / EXPORT, GRADING RULES & PLATFORM SETTINGS */}
        <section id="data-settings" className="scroll-mt-20 space-y-5 pb-6">
          <div>
            <h2 className="font-display text-lg font-bold text-slate-50">
              CSV Import / Export & Academic Rules
            </h2>
            <p className="text-xs text-slate-300/80">
              Bulk import class rosters, export CSV datasets, and inspect grading criteria and subject limits
            </p>
          </div>

          <div className="grid grid-cols-1 gap-5 lg:grid-cols-2">
            {/* Import CSV */}
            <div className="glass-surface rounded-2xl p-5 space-y-4">
              <div>
                <h3 className="font-display text-base font-bold text-slate-50">Import Students from CSV</h3>
                <p className="mt-1 text-xs text-slate-300/80">
                  Required columns: Student ID, Student Name, Department, Semester, Maths, Physics, Chemistry, English, Computer Science.
                </p>
              </div>

              <div className="flex flex-wrap gap-3">
                <button
                  type="button"
                  onClick={() => downloadText(generateCsvTemplate(), 'student_import_template.csv', 'text/csv;charset=utf-8')}
                  className="glass-control inline-flex items-center gap-2 rounded-xl px-4 py-2 text-xs sm:text-sm font-semibold text-slate-100 hover:bg-white/12 whitespace-nowrap cursor-pointer"
                >
                  <Download className="h-4 w-4" />
                  Download CSV Template
                </button>

                <input
                  ref={fileInputRef}
                  type="file"
                  accept=".csv,text/csv"
                  onChange={handleCsvUpload}
                  className="hidden"
                />
                <button
                  type="button"
                  onClick={() => fileInputRef.current?.click()}
                  className="glass-cta inline-flex items-center gap-2 rounded-xl px-4 py-2 text-xs sm:text-sm font-semibold text-white whitespace-nowrap cursor-pointer"
                >
                  <Upload className="h-4 w-4" />
                  Upload & Import CSV
                </button>
              </div>

              {csvImportSummary && (
                <div className="glass-control rounded-xl p-4 text-xs space-y-2">
                  <div className="font-semibold text-emerald-300">
                    Imported {csvImportSummary.added} valid student record(s).
                  </div>
                  {csvImportSummary.errors.length > 0 && (
                    <div className="space-y-1 text-rose-300">
                      <div className="font-semibold">Validation issues ({csvImportSummary.errors.length}):</div>
                      {csvImportSummary.errors.map((err, i) => (
                        <div key={i}>• {err}</div>
                      ))}
                    </div>
                  )}
                </div>
              )}
            </div>

            {/* Export CSV */}
            <div className="glass-surface rounded-2xl p-5 space-y-4">
              <div>
                <h3 className="font-display text-base font-bold text-slate-50">Export Academic Data & Summary</h3>
                <p className="mt-1 text-xs text-slate-300/80">
                  Download complete student marksheets or class performance summaries as CSV.
                </p>
              </div>

              {students.length === 0 ? (
                <div className="glass-control rounded-xl p-4 text-xs text-slate-300/80">
                  Add or import students first to enable CSV and summary exports.
                </div>
              ) : (
                <div className="flex flex-col gap-3 sm:flex-row">
                  <button
                    type="button"
                    onClick={() => {
                      downloadText(
                        exportStudentsToCsv(rankedStudents),
                        'student_grade_records.csv',
                        'text/csv;charset=utf-8',
                      );
                      setToastMessage('Exported all student records as CSV.');
                    }}
                    className="glass-cta inline-flex flex-1 items-center justify-center gap-2 rounded-xl px-4 py-2.5 text-xs sm:text-sm font-semibold text-white whitespace-nowrap cursor-pointer"
                  >
                    <Download className="h-4 w-4" />
                    Export Records (CSV)
                  </button>

                  <button
                    type="button"
                    onClick={() => {
                      downloadText(
                        exportClassSummaryCsv(students),
                        'class_performance_summary.csv',
                        'text/csv;charset=utf-8',
                      );
                      setToastMessage('Exported class performance summary CSV.');
                    }}
                    className="glass-control inline-flex flex-1 items-center justify-center gap-2 rounded-xl px-4 py-2.5 text-xs sm:text-sm font-semibold text-slate-100 hover:bg-white/12 whitespace-nowrap cursor-pointer"
                  >
                    <FileSpreadsheet className="h-4 w-4" />
                    Class Summary (CSV)
                  </button>
                </div>
              )}
            </div>

            {/* Grading System & Pass Rule */}
            <div className="glass-surface rounded-2xl p-5 space-y-3">
              <h3 className="font-display text-base font-bold text-slate-50">Grading System & Pass Rule</h3>
              <div className="overflow-x-auto">
                <table className="w-full text-left text-xs">
                  <thead className="border-b border-white/12 text-slate-300 uppercase">
                    <tr>
                      <th className="py-2">Grade</th>
                      <th className="py-2">Average Range</th>
                      <th className="py-2">Standing</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-white/8">
                    {GRADE_RULES.map((rule) => (
                      <tr key={rule.grade}>
                        <td className="py-2">
                          <GradeBadge grade={rule.grade} />
                        </td>
                        <td className="py-2 font-mono-num text-slate-100">{rule.range}</td>
                        <td className="py-2 text-slate-300">{rule.description}</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
              <div className="glass-control rounded-xl p-3 text-xs text-indigo-200">
                Pass Rule: A student passes ONLY if every subject has at least {PASS_MARK} marks.
              </div>
            </div>

            {/* Subject Configuration & Platform Info */}
            <div className="glass-surface rounded-2xl p-5 space-y-4">
              <div>
                <h3 className="font-display text-base font-bold text-slate-50">Subject & Platform Configuration</h3>
                <p className="mt-0.5 text-xs text-slate-300/80">
                  {APP_NAME} v{APP_VERSION} · Total Maximum Marks: {TOTAL_MAX_MARKS} · Standalone Python source in{' '}
                  <code className="text-cyan-300">student-grade-analyzer/</code>
                </p>
              </div>
              <div className="space-y-2 text-sm">
                {SUBJECTS.map((sub) => (
                  <div key={sub} className="flex items-center justify-between border-b border-white/10 pb-1.5">
                    <span className="flex items-center gap-2 text-slate-100">
                      <BookOpen className="h-3.5 w-3.5 text-violet-300" />
                      {sub}
                    </span>
                    <span className="font-mono-num text-xs text-slate-300/80">
                      Pass: {PASS_MARK} · Range: {MIN_MARKS}–{MAX_MARKS}
                    </span>
                  </div>
                ))}
              </div>
            </div>
          </div>
        </section>
      </main>
    </div>
  );
}
