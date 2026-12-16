import {
  GradeLetter,
  PassSummary,
  RankedStudent,
  ResultStatus,
  StudentRecord,
  SubjectName,
  SubjectStats,
} from '../types';

export const APP_NAME = 'Student Grade Analyzer';
export const APP_TAGLINE = 'Smart Academic Performance & Analytics Platform';
export const APP_VERSION = '1.0.0';

export const SUBJECTS: SubjectName[] = [
  'Maths',
  'Physics',
  'Chemistry',
  'English',
  'Computer Science',
];

export const DEPARTMENTS: string[] = [
  'Computer Science',
  'Information Technology',
  'Electronics & Communication',
  'Mechanical Engineering',
  'Civil Engineering',
  'Data Science & AI',
];

export const SEMESTERS: string[] = [
  'Semester 1',
  'Semester 2',
  'Semester 3',
  'Semester 4',
  'Semester 5',
  'Semester 6',
  'Semester 7',
  'Semester 8',
];

export const PASS_MARK = 35;
export const MIN_MARKS = 0;
export const MAX_MARKS = 100;
export const TOTAL_MAX_MARKS = MAX_MARKS * SUBJECTS.length;

export const GRADE_ORDER: GradeLetter[] = ['A+', 'A', 'B', 'C', 'D', 'E', 'F'];

export const GRADE_COLORS: Record<GradeLetter, string> = {
  'A+': '#06B6D4',
  A: '#8B5CF6',
  B: '#6366F1',
  C: '#3B82F6',
  D: '#F59E0B',
  E: '#FB923C',
  F: '#EF4444',
};

export const GRADE_RULES: Array<{ grade: GradeLetter; range: string; description: string }> = [
  { grade: 'A+', range: '90.00 - 100.00', description: 'Outstanding' },
  { grade: 'A', range: '80.00 - 89.99', description: 'Excellent' },
  { grade: 'B', range: '70.00 - 79.99', description: 'Very Good' },
  { grade: 'C', range: '60.00 - 69.99', description: 'Good' },
  { grade: 'D', range: '50.00 - 59.99', description: 'Satisfactory' },
  { grade: 'E', range: '35.00 - 49.99', description: 'Pass / Needs Improvement' },
  { grade: 'F', range: 'Below 35.00', description: 'Fail' },
];

export function validateStudent(
  studentId: string,
  name: string,
  department: string,
  semester: string,
  existingStudents: StudentRecord[],
): { isValid: boolean; errors: string[] } {
  const errors: string[] = [];
  const cleanId = studentId.trim();
  const cleanName = name.trim();
  const cleanDept = department.trim();
  const cleanSem = semester.trim();

  if (!cleanId) {
    errors.push('Student ID is required and cannot be empty.');
  } else if (cleanId.length < 2) {
    errors.push('Student ID must be at least 2 characters long.');
  } else if (!/^[a-zA-Z0-9_-]+$/.test(cleanId)) {
    errors.push('Student ID may only contain letters, numbers, hyphens (-), and underscores (_).');
  }

  if (!cleanName) {
    errors.push('Student Name is required and cannot be empty.');
  } else if (cleanName.length < 2) {
    errors.push('Student Name must be at least 2 characters long.');
  } else if (!/[a-zA-Z]/.test(cleanName) || !/^[a-zA-Z .'-]+$/.test(cleanName)) {
    errors.push('Student Name must contain valid alphabetic characters (no numbers or special symbols).');
  }

  if (!cleanDept) errors.push('Department is required.');
  if (!cleanSem) errors.push('Year / Semester is required.');

  if (cleanId) {
    const normalized = cleanId.toLowerCase();
    const duplicate = existingStudents.some((s) => s.studentId.trim().toLowerCase() === normalized);
    if (duplicate) {
      errors.push(`Duplicate Student ID '${cleanId}' already exists in records.`);
    }
  }

  return { isValid: errors.length === 0, errors };
}

export function validateMarks(rawMarks: Record<string, string | number>): {
  isValid: boolean;
  errors: string[];
  cleanedMarks: Record<SubjectName, number>;
} {
  const errors: string[] = [];
  const cleanedMarks = {} as Record<SubjectName, number>;

  for (const subject of SUBJECTS) {
    const raw = rawMarks[subject];
    if (raw === undefined || raw === null || String(raw).trim() === '') {
      errors.push(`Marks for ${subject} are required.`);
      continue;
    }
    const num = Number(raw);
    if (!Number.isFinite(num)) {
      errors.push(`${subject} marks must be a valid number (got '${raw}').`);
    } else if (num < MIN_MARKS || num > MAX_MARKS) {
      errors.push(`${subject} marks must be between ${MIN_MARKS} and ${MAX_MARKS} (got ${num}).`);
    } else {
      cleanedMarks[subject] = Math.round(num * 100) / 100;
    }
  }

  return { isValid: errors.length === 0, errors, cleanedMarks };
}

export function calculateTotal(marks: Record<SubjectName, number>): number {
  let total = 0;
  for (const subject of SUBJECTS) {
    total += Number(marks[subject] ?? 0);
  }
  return Math.round(total * 100) / 100;
}

export function calculateAverage(totalMarks: number, subjectCount = SUBJECTS.length): number {
  if (subjectCount <= 0) return 0;
  return Math.round((totalMarks / subjectCount) * 100) / 100;
}

export function calculateGrade(average: number): GradeLetter {
  if (average >= 90) return 'A+';
  if (average >= 80) return 'A';
  if (average >= 70) return 'B';
  if (average >= 60) return 'C';
  if (average >= 50) return 'D';
  if (average >= 35) return 'E';
  return 'F';
}

export function getFailedSubjects(marks: Record<SubjectName, number>): SubjectName[] {
  return SUBJECTS.filter((subject) => Number(marks[subject] ?? 0) < PASS_MARK);
}

export function calculateResult(marks: Record<SubjectName, number>): ResultStatus {
  for (const subject of SUBJECTS) {
    if (Number(marks[subject] ?? 0) < PASS_MARK) {
      return 'Fail';
    }
  }
  return 'Pass';
}

export function buildStudentRecord(
  studentId: string,
  name: string,
  department: string,
  semester: string,
  marks: Record<SubjectName, number>,
  isSample = false,
): StudentRecord {
  const total = calculateTotal(marks);
  const average = calculateAverage(total, SUBJECTS.length);
  const grade = calculateGrade(average);
  const result = calculateResult(marks);
  const failedSubjects = getFailedSubjects(marks);

  return {
    studentId: studentId.trim(),
    name: name.trim(),
    department: department.trim(),
    semester: semester.trim(),
    marks: { ...marks },
    total,
    average,
    grade,
    result,
    failedSubjects,
    isSample,
  };
}

export function calculateRankings(students: StudentRecord[]): RankedStudent[] {
  if (students.length === 0) return [];
  const sorted = [...students].sort((a, b) => {
    if (b.average !== a.average) return b.average - a.average;
    if (b.total !== a.total) return b.total - a.total;
    return a.name.localeCompare(b.name);
  });

  const ranked: RankedStudent[] = [];
  let index = 0;
  let currentRank = 1;
  let prevAvg: number | null = null;

  while (index < sorted.length) {
    const s = sorted[index];
    if (prevAvg !== null && Math.abs(s.average - prevAvg) > 1e-9) {
      currentRank = index + 1;
    }
    ranked.push({ ...s, rank: currentRank });
    prevAvg = s.average;
    index += 1;
  }

  return ranked;
}

export function calculateClassAverage(students: StudentRecord[]): number {
  if (students.length === 0) return 0;
  const sum = students.reduce((acc, s) => acc + s.average, 0);
  return Math.round((sum / students.length) * 100) / 100;
}

export function calculatePassSummary(students: StudentRecord[]): PassSummary {
  const totalStudents = students.length;
  if (totalStudents === 0) {
    return { totalStudents: 0, passedCount: 0, failedCount: 0, passPercentage: 0, failPercentage: 0 };
  }
  const passedCount = students.filter((s) => s.result === 'Pass').length;
  const failedCount = totalStudents - passedCount;
  return {
    totalStudents,
    passedCount,
    failedCount,
    passPercentage: Math.round((passedCount / totalStudents) * 10000) / 100,
    failPercentage: Math.round((failedCount / totalStudents) * 10000) / 100,
  };
}

export function calculateSubjectStatistics(students: StudentRecord[]): SubjectStats[] {
  if (students.length === 0) return [];
  return SUBJECTS.map((subject) => {
    let total = 0;
    let highest = -1;
    let highestStudent = '';
    let lowest = 101;
    let lowestStudent = '';
    let passCount = 0;
    let failCount = 0;

    for (const s of students) {
      const score = s.marks[subject];
      total += score;
      if (score > highest) {
        highest = score;
        highestStudent = s.name;
      }
      if (score < lowest) {
        lowest = score;
        lowestStudent = s.name;
      }
      if (score >= PASS_MARK) passCount += 1;
      else failCount += 1;
    }

    return {
      subject,
      average: Math.round((total / students.length) * 100) / 100,
      highest: Math.round(highest * 100) / 100,
      highestStudent,
      lowest: Math.round(lowest * 100) / 100,
      lowestStudent,
      passCount,
      failCount,
      passRate: Math.round((passCount / students.length) * 10000) / 100,
    };
  });
}

export function calculateGradeDistribution(students: StudentRecord[]): Record<GradeLetter, number> {
  const dist: Record<GradeLetter, number> = {
    'A+': 0,
    A: 0,
    B: 0,
    C: 0,
    D: 0,
    E: 0,
    F: 0,
  };
  for (const s of students) {
    dist[s.grade] = (dist[s.grade] ?? 0) + 1;
  }
  return dist;
}

export function generateStudentReportText(student: RankedStudent, totalStudents: number): string {
  const failedText = student.failedSubjects.length > 0 ? student.failedSubjects.join(', ') : 'None';
  const nowStr = new Date().toISOString().replace('T', ' ').slice(0, 19);
  const lines = [
    '================================================================',
    APP_NAME.toUpperCase(),
    APP_TAGLINE,
    'OFFICIAL STUDENT ACADEMIC REPORT CARD',
    '================================================================',
    `Generated On   : ${nowStr}`,
    `Student ID     : ${student.studentId}`,
    `Student Name   : ${student.name}`,
    `Department     : ${student.department}`,
    `Year/Semester  : ${student.semester}`,
    `Class Rank     : #${student.rank} out of ${totalStudents}`,
    '----------------------------------------------------------------',
    `${'SUBJECT'.padEnd(26)}${'MARKS'.padStart(10)}${'MAX'.padStart(8)}${'STATUS'.padStart(14)}`,
    '----------------------------------------------------------------',
  ];

  for (const subject of SUBJECTS) {
    const score = student.marks[subject];
    const status = score >= PASS_MARK ? 'PASS' : 'FAIL (<35)';
    lines.push(
      `${subject.padEnd(26)}${score.toFixed(2).padStart(10)}${'100'.padStart(8)}${status.padStart(14)}`,
    );
  }

  lines.push(
    '----------------------------------------------------------------',
    `Total Marks    : ${student.total.toFixed(2)} / ${TOTAL_MAX_MARKS}`,
    `Average Marks  : ${student.average.toFixed(2)}%`,
    `Grade          : ${student.grade}`,
    `Final Result   : ${student.result.toUpperCase()}`,
    `Failed Subjects: ${failedText}`,
    '================================================================',
  );
  return lines.join('\n');
}

function escapePdfText(text: string): string {
  return text.replace(/\\/g, '\\\\').replace(/\(/g, '\\(').replace(/\)/g, '\\)');
}

/**
 * Generates a valid single-page PDF document in memory (no external dependency required)
 * so the Download PDF Report button produces a real .pdf file.
 */
export function generateStudentReportPdfBlob(student: RankedStudent, totalStudents: number): Blob {
  const lines: Array<{ text: string; size: number; bold?: boolean; yOffset: number }> = [];
  let y = 760;

  const pushLine = (text: string, size = 11, bold = false, step = 18) => {
    lines.push({ text, size, bold, yOffset: y });
    y -= step;
  };

  pushLine(APP_NAME.toUpperCase(), 18, true, 22);
  pushLine(`${APP_TAGLINE} | Official Academic Report Card`, 10, false, 24);
  pushLine('--------------------------------------------------------------------------', 10, false, 18);
  pushLine(`Student Name   : ${student.name}`, 11, true, 18);
  pushLine(`Student ID     : ${student.studentId}`, 11, false, 18);
  pushLine(`Department     : ${student.department}`, 11, false, 18);
  pushLine(`Year/Semester  : ${student.semester}`, 11, false, 18);
  pushLine(`Class Rank     : #${student.rank} of ${totalStudents}`, 11, false, 24);
  pushLine('SUBJECT-WISE MARKS BREAKDOWN', 12, true, 20);
  pushLine('--------------------------------------------------------------------------', 10, false, 18);

  for (const subject of SUBJECTS) {
    const score = student.marks[subject];
    const status = score >= PASS_MARK ? 'PASS' : 'FAIL (<35)';
    pushLine(
      `${subject.padEnd(24, ' ')}  ${score.toFixed(2).padStart(6, ' ')} / 100   [${status}]`,
      11,
      false,
      18,
    );
  }

  pushLine('--------------------------------------------------------------------------', 10, false, 22);
  pushLine('OVERALL EVALUATION SUMMARY', 12, true, 20);
  pushLine(`Total Marks    : ${student.total.toFixed(2)} / ${TOTAL_MAX_MARKS}`, 11, false, 18);
  pushLine(`Average        : ${student.average.toFixed(2)}%`, 11, true, 18);
  pushLine(`Grade          : ${student.grade}`, 11, true, 18);
  pushLine(`Final Result   : ${student.result.toUpperCase()}`, 11, true, 18);
  const failedText = student.failedSubjects.length > 0 ? student.failedSubjects.join(', ') : 'None';
  pushLine(`Failed Subjects: ${failedText}`, 11, false, 26);
  pushLine(`Generated on ${new Date().toLocaleDateString()} | Pass requires >= 35 in each subject.`, 9, false, 16);

  const streamOps = ['BT'];
  for (const item of lines) {
    const fontRef = item.bold ? '/F2' : '/F1';
    streamOps.push(`${fontRef} ${item.size} Tf 1 0 0 1 54 ${item.yOffset} Tm (${escapePdfText(item.text)}) Tj`);
  }
  streamOps.push('ET');
  const streamContent = streamOps.join('\n');

  const objects: string[] = [
    '1 0 obj << /Type /Catalog /Pages 2 0 R >> endobj',
    '2 0 obj << /Type /Pages /Kids [3 0 R] /Count 1 >> endobj',
    '3 0 obj << /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R /F2 6 0 R >> >> >> endobj',
    `4 0 obj << /Length ${streamContent.length} >> stream\n${streamContent}\nendstream endobj`,
    '5 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Courier >> endobj',
    '6 0 obj << /Type /Font /Subtype /Type1 /BaseFont /Courier-Bold >> endobj',
  ];

  let pdf = '%PDF-1.4\n';
  const offsets: number[] = [0];
  for (const obj of objects) {
    offsets.push(pdf.length);
    pdf += `${obj}\n`;
  }
  const xrefStart = pdf.length;
  pdf += `xref\n0 ${objects.length + 1}\n0000000000 65535 f \n`;
  for (let i = 1; i <= objects.length; i++) {
    pdf += `${String(offsets[i]).padStart(10, '0')} 00000 n \n`;
  }
  pdf += `trailer << /Size ${objects.length + 1} /Root 1 0 R >>\nstartxref\n${xrefStart}\n%%EOF`;

  return new Blob([pdf], { type: 'application/pdf' });
}

function escapeCsvCell(value: string | number | boolean): string {
  const str = String(value);
  if (str.includes(',') || str.includes('"') || str.includes('\n')) {
    return `"${str.replace(/"/g, '""')}"`;
  }
  return str;
}

export function exportStudentsToCsv(students: RankedStudent[]): string {
  const headers = [
    'Rank',
    'Student ID',
    'Student Name',
    'Department',
    'Semester',
    ...SUBJECTS,
    'Total Marks',
    'Average',
    'Grade',
    'Result',
    'Failed Subjects',
    'Is Sample',
  ];
  const rows = students.map((s) =>
    [
      s.rank,
      s.studentId,
      s.name,
      s.department,
      s.semester,
      ...SUBJECTS.map((sub) => s.marks[sub]),
      s.total,
      s.average,
      s.grade,
      s.result,
      s.failedSubjects.join('; '),
      s.isSample,
    ]
      .map(escapeCsvCell)
      .join(','),
  );
  return [headers.join(','), ...rows].join('\n');
}

export function exportClassSummaryCsv(students: StudentRecord[]): string {
  if (students.length === 0) return 'Category,Metric,Value\nClass Overview,Status,No records\n';
  const passSummary = calculatePassSummary(students);
  const classAvg = calculateClassAverage(students);
  const ranked = calculateRankings(students);
  const topper = ranked[0];
  const subjectStats = calculateSubjectStatistics(students);
  const gradeDist = calculateGradeDistribution(students);

  const lines: Array<[string, string, string | number]> = [
    ['Class Overview', 'Total Students', passSummary.totalStudents],
    ['Class Overview', 'Class Average (%)', classAvg],
    ['Class Overview', 'Passed Students', passSummary.passedCount],
    ['Class Overview', 'Failed Students', passSummary.failedCount],
    ['Class Overview', 'Pass Percentage (%)', passSummary.passPercentage],
    ['Class Overview', 'Fail Percentage (%)', passSummary.failPercentage],
    [
      'Class Overview',
      'Topper',
      topper ? `${topper.name} (${topper.studentId}) - ${topper.average}%` : 'N/A',
    ],
  ];

  for (const stat of subjectStats) {
    lines.push([`Subject: ${stat.subject}`, 'Average Marks', stat.average]);
    lines.push([`Subject: ${stat.subject}`, 'Highest Marks', `${stat.highest} (${stat.highestStudent})`]);
    lines.push([`Subject: ${stat.subject}`, 'Lowest Marks', `${stat.lowest} (${stat.lowestStudent})`]);
    lines.push([`Subject: ${stat.subject}`, 'Pass Rate (%)', stat.passRate]);
  }

  for (const grade of GRADE_ORDER) {
    lines.push(['Grade Distribution', `Grade ${grade} Count`, gradeDist[grade]]);
  }

  return ['Category,Metric,Value', ...lines.map((r) => r.map(escapeCsvCell).join(','))].join('\n');
}

export function generateCsvTemplate(): string {
  const headers = ['Student ID', 'Student Name', 'Department', 'Semester', ...SUBJECTS];
  const rows = [
    ['STU2026-001', 'Aarav Sharma', 'Computer Science', 'Semester 4', 92, 88, 84, 90, 96],
    ['STU2026-002', 'Priya Nair', 'Information Technology', 'Semester 4', 78, 74, 69, 82, 85],
  ];
  return [headers.join(','), ...rows.map((r) => r.map(escapeCsvCell).join(','))].join('\n');
}

function splitCsvLine(line: string): string[] {
  const result: string[] = [];
  let current = '';
  let inQuotes = false;
  for (let i = 0; i < line.length; i++) {
    const ch = line[i];
    if (ch === '"') {
      if (inQuotes && line[i + 1] === '"') {
        current += '"';
        i++;
      } else {
        inQuotes = !inQuotes;
      }
    } else if (ch === ',' && !inQuotes) {
      result.push(current.trim());
      current = '';
    } else {
      current += ch;
    }
  }
  result.push(current.trim());
  return result;
}

export function parseCsvText(
  csvText: string,
  existingStudents: StudentRecord[],
): { validRecords: StudentRecord[]; errors: string[] } {
  const rawLines = csvText
    .replace(/\r\n/g, '\n')
    .replace(/\r/g, '\n')
    .split('\n')
    .filter((l) => l.trim().length > 0);

  if (rawLines.length < 2) {
    return { validRecords: [], errors: ['Uploaded CSV file is empty or contains no data rows.'] };
  }

  const headers = splitCsvLine(rawLines[0]);
  const colIndexMap: Record<string, number> = {};
  headers.forEach((h, idx) => {
    colIndexMap[h.trim().toLowerCase()] = idx;
  });

  const requiredCols = ['Student ID', 'Student Name', 'Department', 'Semester', ...SUBJECTS];
  const missing = requiredCols.filter((req) => colIndexMap[req.toLowerCase()] === undefined);
  if (missing.length > 0) {
    return { validRecords: [], errors: [`Missing required CSV column(s): ${missing.join(', ')}`] };
  }

  const validRecords: StudentRecord[] = [];
  const errors: string[] = [];
  const combined = [...existingStudents];

  for (let r = 1; r < rawLines.length; r++) {
    const cells = splitCsvLine(rawLines[r]);
    const lineNum = r + 1;

    const sid = cells[colIndexMap['student id']] ?? '';
    const name = cells[colIndexMap['student name']] ?? '';
    const dept = cells[colIndexMap['department']] ?? '';
    const sem = cells[colIndexMap['semester']] ?? '';

    const rawMarks: Record<string, string> = {};
    for (const sub of SUBJECTS) {
      rawMarks[sub] = cells[colIndexMap[sub.toLowerCase()]] ?? '';
    }

    const stuCheck = validateStudent(sid, name, dept, sem, combined);
    const marksCheck = validateMarks(rawMarks);

    if (!stuCheck.isValid || !marksCheck.isValid) {
      const rowErrs = [...stuCheck.errors, ...marksCheck.errors];
      errors.push(`Row ${lineNum} (ID: '${sid || 'N/A'}'): ${rowErrs.join(' | ')}`);
      continue;
    }

    const record = buildStudentRecord(sid, name, dept, sem, marksCheck.cleanedMarks, false);
    validRecords.push(record);
    combined.push(record);
  }

  return { validRecords, errors };
}

export function getSampleStudents(): StudentRecord[] {
  const raw: Array<{
    id: string;
    name: string;
    dept: string;
    sem: string;
    marks: Record<SubjectName, number>;
  }> = [
    {
      id: 'SGA-101',
      name: 'Ananya Verma',
      dept: 'Computer Science',
      sem: 'Semester 6',
      marks: { Maths: 96, Physics: 94, Chemistry: 91, English: 92, 'Computer Science': 99 },
    },
    {
      id: 'SGA-102',
      name: 'Rohan Kulkarni',
      dept: 'Data Science & AI',
      sem: 'Semester 6',
      marks: { Maths: 92, Physics: 89, Chemistry: 86, English: 88, 'Computer Science': 95 },
    },
    {
      id: 'SGA-103',
      name: 'Meera Iyer',
      dept: 'Information Technology',
      sem: 'Semester 4',
      marks: { Maths: 85, Physics: 82, Chemistry: 80, English: 89, 'Computer Science': 89 },
    },
    {
      id: 'SGA-104',
      name: 'Kabir Malhotra',
      dept: 'Electronics & Communication',
      sem: 'Semester 6',
      marks: { Maths: 88, Physics: 86, Chemistry: 81, English: 84, 'Computer Science': 86 },
    },
    {
      id: 'SGA-105',
      name: 'Sneha Deshmukh',
      dept: 'Computer Science',
      sem: 'Semester 4',
      marks: { Maths: 76, Physics: 72, Chemistry: 75, English: 81, 'Computer Science': 79 },
    },
    {
      id: 'SGA-106',
      name: 'Vikramaditya Rao',
      dept: 'Mechanical Engineering',
      sem: 'Semester 4',
      marks: { Maths: 68, Physics: 71, Chemistry: 64, English: 66, 'Computer Science': 61 },
    },
    {
      id: 'SGA-107',
      name: 'Ishita Chatterjee',
      dept: 'Civil Engineering',
      sem: 'Semester 2',
      marks: { Maths: 58, Physics: 54, Chemistry: 52, English: 63, 'Computer Science': 55 },
    },
    {
      id: 'SGA-108',
      name: 'Arjun Menon',
      dept: 'Information Technology',
      sem: 'Semester 2',
      marks: { Maths: 44, Physics: 41, Chemistry: 39, English: 51, 'Computer Science': 45 },
    },
    {
      id: 'SGA-109',
      name: 'Neha Kapoor',
      dept: 'Data Science & AI',
      sem: 'Semester 4',
      marks: { Maths: 91, Physics: 87, Chemistry: 88, English: 90, 'Computer Science': 94 },
    },
    {
      id: 'SGA-110',
      name: 'Devansh Joshi',
      dept: 'Electronics & Communication',
      sem: 'Semester 2',
      marks: { Maths: 72, Physics: 28, Chemistry: 66, English: 74, 'Computer Science': 70 },
    },
    {
      id: 'SGA-111',
      name: 'Tanvi Bansal',
      dept: 'Mechanical Engineering',
      sem: 'Semester 6',
      marks: { Maths: 31, Physics: 38, Chemistry: 29, English: 48, 'Computer Science': 42 },
    },
    {
      id: 'SGA-112',
      name: 'Siddharth Roy',
      dept: 'Civil Engineering',
      sem: 'Semester 2',
      marks: { Maths: 24, Physics: 26, Chemistry: 22, English: 33, 'Computer Science': 30 },
    },
  ];

  return raw.map((item) =>
    buildStudentRecord(item.id, item.name, item.dept, item.sem, item.marks, true),
  );
}
