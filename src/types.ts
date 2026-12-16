export type SubjectName =
  | 'Maths'
  | 'Physics'
  | 'Chemistry'
  | 'English'
  | 'Computer Science';

export type GradeLetter = 'A+' | 'A' | 'B' | 'C' | 'D' | 'E' | 'F';

export type ResultStatus = 'Pass' | 'Fail';

export type NavPage =
  | 'Dashboard'
  | 'Add Student'
  | 'All Students'
  | 'Rankings'
  | 'Analytics'
  | 'Student Reports'
  | 'Import / Export'
  | 'Settings';

export interface StudentRecord {
  studentId: string;
  name: string;
  department: string;
  semester: string;
  marks: Record<SubjectName, number>;
  total: number;
  average: number;
  grade: GradeLetter;
  result: ResultStatus;
  failedSubjects: SubjectName[];
  isSample: boolean;
}

export interface RankedStudent extends StudentRecord {
  rank: number;
}

export interface PassSummary {
  totalStudents: number;
  passedCount: number;
  failedCount: number;
  passPercentage: number;
  failPercentage: number;
}

export interface SubjectStats {
  subject: SubjectName;
  average: number;
  highest: number;
  highestStudent: string;
  lowest: number;
  lowestStudent: string;
  passCount: number;
  failCount: number;
  passRate: number;
}
