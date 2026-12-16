import React, { useState } from 'react';
import { GradeLetter, RankedStudent, SubjectStats } from '../types';
import { GRADE_COLORS, GRADE_ORDER, PASS_MARK, SUBJECTS } from '../utils/analyzer';

const CHART_SERIES_COLORS = ['#8B5CF6', '#06B6D4', '#6366F1', '#22C55E', '#F59E0B', '#EC4899'];

export const StudentPerformanceChart: React.FC<{ students: RankedStudent[] }> = ({ students }) => {
  const [hovered, setHovered] = useState<RankedStudent | null>(null);
  const height = 260;
  const padL = 42;
  const padR = 16;
  const padT = 22;
  const padB = 56;
  const innerW = Math.max(480, students.length * 56);
  const svgW = padL + innerW + padR;
  const plotH = height - padT - padB;
  const barW = Math.min(34, Math.max(18, innerW / Math.max(1, students.length) - 16));

  return (
    <div className="relative">
      <div className="overflow-x-auto">
        <svg viewBox={`0 0 ${svgW} ${height}`} className="w-full min-w-[480px] h-64 select-none">
          {[0, 25, 50, 75, 100].map((tick) => {
            const y = padT + plotH - (tick / 100) * plotH;
            return (
              <g key={tick}>
                <line x1={padL} x2={svgW - padR} y1={y} y2={y} stroke="rgba(148,163,184,0.14)" strokeDasharray="3 3" />
                <text x={padL - 8} y={y + 4} textAnchor="end" className="fill-slate-400 text-[10px] font-mono-num">
                  {tick}
                </text>
              </g>
            );
          })}

          {students.map((s, idx) => {
            const step = innerW / students.length;
            const cx = padL + idx * step + step / 2;
            const barH = (s.average / 100) * plotH;
            const y = padT + plotH - barH;
            const fill = s.result === 'Pass' ? '#8B5CF6' : '#EF4444';
            const isActive = hovered?.studentId === s.studentId;
            return (
              <g
                key={s.studentId}
                onMouseEnter={() => setHovered(s)}
                onMouseLeave={() => setHovered(null)}
                className="cursor-pointer"
              >
                <rect
                  x={cx - barW / 2}
                  y={y}
                  width={barW}
                  height={Math.max(2, barH)}
                  rx={6}
                  fill={fill}
                  opacity={isActive ? 1 : 0.86}
                />
                <text x={cx} y={y - 6} textAnchor="middle" className="fill-slate-200 text-[10px] font-mono-num">
                  {s.average.toFixed(1)}%
                </text>
                <text
                  x={cx}
                  y={padT + plotH + 16}
                  textAnchor="end"
                  transform={`rotate(-28 ${cx} ${padT + plotH + 16})`}
                  className="fill-slate-400 text-[10px]"
                >
                  {s.name.split(' ')[0]}
                </text>
              </g>
            );
          })}
        </svg>
      </div>

      {hovered ? (
        <div className="glass-control mt-2 flex flex-wrap items-center justify-between gap-2 rounded-xl px-3.5 py-2 text-xs text-slate-100">
          <span className="font-semibold">
            {hovered.name} ({hovered.studentId})
          </span>
          <span className="font-mono-num text-cyan-300">
            Avg: {hovered.average.toFixed(2)}% · Total: {hovered.total}/500 · Grade {hovered.grade} · {hovered.result}
          </span>
        </div>
      ) : (
        <div className="mt-2 text-xs text-slate-400">Hover any bar to inspect full student breakdown.</div>
      )}
    </div>
  );
};

export const SubjectPerformanceChart: React.FC<{ stats: SubjectStats[] }> = ({ stats }) => {
  const [hovered, setHovered] = useState<SubjectStats | null>(null);
  const svgW = 540;
  const height = 260;
  const padL = 40;
  const padR = 16;
  const padT = 22;
  const padB = 46;
  const innerW = svgW - padL - padR;
  const plotH = height - padT - padB;
  const passY = padT + plotH - (PASS_MARK / 100) * plotH;

  return (
    <div>
      <svg viewBox={`0 0 ${svgW} ${height}`} className="w-full h-64 select-none">
        {[0, 25, 50, 75, 100].map((tick) => {
          const y = padT + plotH - (tick / 100) * plotH;
          return (
            <g key={tick}>
              <line x1={padL} x2={svgW - padR} y1={y} y2={y} stroke="rgba(148,163,184,0.14)" strokeDasharray="3 3" />
              <text x={padL - 8} y={y + 4} textAnchor="end" className="fill-slate-400 text-[10px] font-mono-num">
                {tick}
              </text>
            </g>
          );
        })}

        <line x1={padL} x2={svgW - padR} y1={passY} y2={passY} stroke="#EF4444" strokeDasharray="4 4" strokeWidth={1.5} />
        <text x={svgW - padR - 4} y={passY - 5} textAnchor="end" className="fill-rose-400 text-[10px]">
          Pass Mark (35)
        </text>

        {stats.map((st, idx) => {
          const groupW = innerW / stats.length;
          const gx = padL + idx * groupW + groupW / 2;
          const barW = 14;
          const bars = [
            { label: 'Avg', val: st.average, color: '#06B6D4', offset: -18 },
            { label: 'High', val: st.highest, color: '#8B5CF6', offset: 0 },
            { label: 'Low', val: st.lowest, color: '#F59E0B', offset: 18 },
          ];
          return (
            <g
              key={st.subject}
              onMouseEnter={() => setHovered(st)}
              onMouseLeave={() => setHovered(null)}
              className="cursor-pointer"
            >
              {bars.map((b) => {
                const bh = (b.val / 100) * plotH;
                return (
                  <rect
                    key={b.label}
                    x={gx + b.offset - barW / 2}
                    y={padT + plotH - bh}
                    width={barW}
                    height={Math.max(2, bh)}
                    rx={4}
                    fill={b.color}
                    opacity={hovered?.subject === st.subject ? 1 : 0.88}
                  />
                );
              })}
              <text x={gx} y={padT + plotH + 18} textAnchor="middle" className="fill-slate-300 text-[10px]">
                {st.subject === 'Computer Science' ? 'Comp. Sci' : st.subject}
              </text>
            </g>
          );
        })}
      </svg>

      <div className="mt-2 flex flex-wrap items-center justify-between gap-3 text-xs">
        <div className="flex items-center gap-4 text-slate-300">
          <span className="flex items-center gap-1.5">
            <span className="inline-block h-2.5 w-2.5 rounded-sm bg-cyan-500" /> Average
          </span>
          <span className="flex items-center gap-1.5">
            <span className="inline-block h-2.5 w-2.5 rounded-sm bg-violet-500" /> Highest
          </span>
          <span className="flex items-center gap-1.5">
            <span className="inline-block h-2.5 w-2.5 rounded-sm bg-amber-500" /> Lowest
          </span>
        </div>
        {hovered && (
          <span className="font-mono-num text-cyan-300">
            {hovered.subject}: Avg {hovered.average} · High {hovered.highest} · Low {hovered.lowest}
          </span>
        )}
      </div>
    </div>
  );
};

interface DonutSegment {
  label: string;
  value: number;
  color: string;
}

const DonutChartBase: React.FC<{ segments: DonutSegment[]; centerLabel: string; centerSub: string }> = ({
  segments,
  centerLabel,
  centerSub,
}) => {
  const [active, setActive] = useState<DonutSegment | null>(null);
  const total = segments.reduce((sum, s) => sum + s.value, 0);
  const size = 200;
  const cx = size / 2;
  const cy = size / 2;
  const r = 70;
  const circumference = 2 * Math.PI * r;

  let cumulative = 0;

  return (
    <div className="flex flex-col sm:flex-row items-center gap-6">
      <div className="relative shrink-0">
        <svg width={size} height={size} viewBox={`0 0 ${size} ${size}`} className="-rotate-90">
          <circle cx={cx} cy={cy} r={r} fill="none" stroke="rgba(148,163,184,0.12)" strokeWidth={24} />
          {segments
            .filter((s) => s.value > 0)
            .map((seg) => {
              const frac = total > 0 ? seg.value / total : 0;
              const dash = frac * circumference;
              const offset = -cumulative * circumference;
              cumulative += frac;
              const isHovered = active?.label === seg.label;
              return (
                <circle
                  key={seg.label}
                  cx={cx}
                  cy={cy}
                  r={r}
                  fill="none"
                  stroke={seg.color}
                  strokeWidth={isHovered ? 28 : 24}
                  strokeDasharray={`${dash} ${circumference}`}
                  strokeDashoffset={offset}
                  onMouseEnter={() => setActive(seg)}
                  onMouseLeave={() => setActive(null)}
                  className="cursor-pointer transition-all duration-150"
                />
              );
            })}
        </svg>
        <div className="pointer-events-none absolute inset-0 flex flex-col items-center justify-center text-center">
          <span className="font-mono-num text-xl font-bold text-slate-50">
            {active ? active.value : centerLabel}
          </span>
          <span className="text-[11px] text-slate-400">
            {active ? `${active.label} (${((active.value / Math.max(1, total)) * 100).toFixed(1)}%)` : centerSub}
          </span>
        </div>
      </div>

      <div className="flex-1 w-full space-y-2">
        {segments.map((seg) => {
          const pct = total > 0 ? ((seg.value / total) * 100).toFixed(1) : '0.0';
          return (
            <div
              key={seg.label}
              onMouseEnter={() => setActive(seg)}
              onMouseLeave={() => setActive(null)}
              className="flex items-center justify-between rounded-lg px-2.5 py-1.5 text-xs transition-colors hover:bg-white/5 cursor-pointer"
            >
              <span className="flex items-center gap-2 text-slate-200 font-medium">
                <span className="inline-block h-2.5 w-2.5 rounded-sm" style={{ backgroundColor: seg.color }} />
                {seg.label}
              </span>
              <span className="font-mono-num text-slate-300">
                {seg.value} <span className="text-slate-500">({pct}%)</span>
              </span>
            </div>
          );
        })}
      </div>
    </div>
  );
};

export const GradeDistributionDonut: React.FC<{ distribution: Record<GradeLetter, number> }> = ({
  distribution,
}) => {
  const segments: DonutSegment[] = GRADE_ORDER.map((g) => ({
    label: `Grade ${g}`,
    value: distribution[g] ?? 0,
    color: GRADE_COLORS[g],
  }));
  const total = segments.reduce((a, b) => a + b.value, 0);
  return <DonutChartBase segments={segments} centerLabel={String(total)} centerSub="Total Students" />;
};

export const PassFailDonut: React.FC<{ passed: number; failed: number }> = ({ passed, failed }) => {
  const total = passed + failed;
  const passRate = total > 0 ? `${((passed / total) * 100).toFixed(1)}%` : '0%';
  const segments: DonutSegment[] = [
    { label: 'Pass', value: passed, color: '#22C55E' },
    { label: 'Fail', value: failed, color: '#EF4444' },
  ];
  return <DonutChartBase segments={segments} centerLabel={passRate} centerSub="Pass Rate" />;
};

export const PerformanceVsAverageChart: React.FC<{
  students: RankedStudent[];
  classAverage: number;
}> = ({ students, classAverage }) => {
  const [hovered, setHovered] = useState<RankedStudent | null>(null);
  const height = 250;
  const padL = 42;
  const padR = 20;
  const padT = 22;
  const padB = 54;
  const innerW = Math.max(520, students.length * 56);
  const svgW = padL + innerW + padR;
  const plotH = height - padT - padB;
  const barW = Math.min(34, Math.max(18, innerW / Math.max(1, students.length) - 16));
  const avgY = padT + plotH - (classAverage / 100) * plotH;

  return (
    <div>
      <div className="overflow-x-auto">
        <svg viewBox={`0 0 ${svgW} ${height}`} className="w-full min-w-[520px] h-64 select-none">
          {[0, 25, 50, 75, 100].map((tick) => {
            const y = padT + plotH - (tick / 100) * plotH;
            return (
              <g key={tick}>
                <line x1={padL} x2={svgW - padR} y1={y} y2={y} stroke="rgba(148,163,184,0.14)" strokeDasharray="3 3" />
                <text x={padL - 8} y={y + 4} textAnchor="end" className="fill-slate-400 text-[10px] font-mono-num">
                  {tick}
                </text>
              </g>
            );
          })}

          {students.map((s, idx) => {
            const step = innerW / students.length;
            const cx = padL + idx * step + step / 2;
            const barH = (s.average / 100) * plotH;
            const y = padT + plotH - barH;
            const above = s.average >= classAverage;
            return (
              <g
                key={s.studentId}
                onMouseEnter={() => setHovered(s)}
                onMouseLeave={() => setHovered(null)}
                className="cursor-pointer"
              >
                <rect
                  x={cx - barW / 2}
                  y={y}
                  width={barW}
                  height={Math.max(2, barH)}
                  rx={6}
                  fill={above ? '#06B6D4' : '#6366F1'}
                  opacity={hovered?.studentId === s.studentId ? 1 : 0.85}
                />
                <text
                  x={cx}
                  y={padT + plotH + 16}
                  textAnchor="end"
                  transform={`rotate(-25 ${cx} ${padT + plotH + 16})`}
                  className="fill-slate-400 text-[10px]"
                >
                  {s.name.split(' ')[0]}
                </text>
              </g>
            );
          })}

          <line x1={padL} x2={svgW - padR} y1={avgY} y2={avgY} stroke="#F59E0B" strokeDasharray="6 4" strokeWidth={2} />
          <text x={padL + 6} y={avgY - 6} className="fill-amber-400 text-[11px] font-mono-num font-semibold">
            Class Avg: {classAverage.toFixed(2)}%
          </text>
        </svg>
      </div>

      <div className="mt-2 flex flex-wrap items-center justify-between gap-2 text-xs text-slate-300">
        <div className="flex items-center gap-4">
          <span className="flex items-center gap-1.5">
            <span className="inline-block h-2.5 w-2.5 rounded-sm bg-cyan-500" /> At or Above Class Avg
          </span>
          <span className="flex items-center gap-1.5">
            <span className="inline-block h-2.5 w-2.5 rounded-sm bg-indigo-500" /> Below Class Avg
          </span>
        </div>
        {hovered && (
          <span className="font-mono-num text-cyan-300">
            {hovered.name}: {hovered.average.toFixed(2)}% (
            {hovered.average >= classAverage ? '+' : ''}
            {(hovered.average - classAverage).toFixed(2)}% vs class)
          </span>
        )}
      </div>
    </div>
  );
};

export const StudentComparisonLineChart: React.FC<{ students: RankedStudent[] }> = ({ students }) => {
  const svgW = 540;
  const height = 250;
  const padL = 40;
  const padR = 20;
  const padT = 20;
  const padB = 42;
  const innerW = svgW - padL - padR;
  const plotH = height - padT - padB;

  if (students.length === 0) {
    return <div className="text-sm text-slate-400 py-8 text-center">Select at least one student to compare subjects.</div>;
  }

  return (
    <div>
      <svg viewBox={`0 0 ${svgW} ${height}`} className="w-full h-60 select-none">
        {[0, 25, 50, 75, 100].map((tick) => {
          const y = padT + plotH - (tick / 100) * plotH;
          return (
            <g key={tick}>
              <line x1={padL} x2={svgW - padR} y1={y} y2={y} stroke="rgba(148,163,184,0.14)" strokeDasharray="3 3" />
              <text x={padL - 8} y={y + 4} textAnchor="end" className="fill-slate-400 text-[10px] font-mono-num">
                {tick}
              </text>
            </g>
          );
        })}

        {SUBJECTS.map((sub, idx) => {
          const x = padL + (idx / (SUBJECTS.length - 1)) * innerW;
          return (
            <text key={sub} x={x} y={padT + plotH + 20} textAnchor="middle" className="fill-slate-300 text-[10px]">
              {sub === 'Computer Science' ? 'Comp. Sci' : sub}
            </text>
          );
        })}

        {students.map((s, sIdx) => {
          const color = CHART_SERIES_COLORS[sIdx % CHART_SERIES_COLORS.length];
          const points = SUBJECTS.map((sub, idx) => {
            const x = padL + (idx / (SUBJECTS.length - 1)) * innerW;
            const y = padT + plotH - (s.marks[sub] / 100) * plotH;
            return { x, y, val: s.marks[sub] };
          });
          const pathD = points.map((p, i) => `${i === 0 ? 'M' : 'L'} ${p.x} ${p.y}`).join(' ');
          return (
            <g key={s.studentId}>
              <path d={pathD} fill="none" stroke={color} strokeWidth={2.2} />
              {points.map((p, idx) => (
                <circle key={idx} cx={p.x} cy={p.y} r={4} fill={color} stroke="#0B1020" strokeWidth={1.5} />
              ))}
            </g>
          );
        })}
      </svg>

      <div className="mt-2 flex flex-wrap gap-4 text-xs text-slate-300">
        {students.map((s, sIdx) => (
          <span key={s.studentId} className="flex items-center gap-1.5">
            <span
              className="inline-block h-2.5 w-2.5 rounded-full"
              style={{ backgroundColor: CHART_SERIES_COLORS[sIdx % CHART_SERIES_COLORS.length] }}
            />
            {s.name}
          </span>
        ))}
      </div>
    </div>
  );
};
