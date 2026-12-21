'use client';

import React, { useEffect, useState } from 'react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { Download } from 'lucide-react';
import { apiFetch } from '@/lib/api';

interface AnalyticsData {
  range_days: number;
  transparency_note: string;
  sleep_series: { date: string; hours: number; quality: number }[];
  hydration_series: { date: string; amount_ml: number }[];
  mood_series: { date: string; mood_score: number; energy: number; stress: number; label: string }[];
  weight_series: { date: string; weight_kg: number }[];
  workout_summary: { sessions_count: number; total_minutes: number };
  assessment_history: { id: string; submitted_at: string; score: number; max_score: number; band_label: string }[];
  averages: { avg_sleep_hours: number | null; avg_hydration_ml: number | null; avg_mood_score: number | null };
}

export default function InsightsPage() {
  const [days, setDays] = useState(14);
  const [data, setData] = useState<AnalyticsData | null>(null);

  useEffect(() => {
    apiFetch<AnalyticsData>(`/analytics/overview?days=${days}`).then(setData).catch(() => {});
  }, [days]);

  const exportCsv = () => {
    if (!data) return;
    const rows = [['metric', 'date', 'value']];
    data.sleep_series.forEach((s) => rows.push(['sleep_hours', s.date, String(s.hours)]));
    data.hydration_series.forEach((h) => rows.push(['hydration_ml', h.date, String(h.amount_ml)]));
    data.mood_series.forEach((m) => rows.push(['mood_score', m.date, String(m.mood_score)]));
    const csv = rows.map((r) => r.join(',')).join('\n');
    const blob = new Blob([csv], { type: 'text/csv' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = `swastha-analytics-${days}d.csv`;
    a.click();
    URL.revokeObjectURL(url);
  };

  if (!data) return <div className="text-sm text-ink-secondary">Loading analytics...</div>;

  return (
    <div className="space-y-7">
      <div className="flex flex-col justify-between gap-4 border-b border-line pb-5 sm:flex-row sm:items-end">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-forest">Trends from Your Records</p>
          <h1 className="mt-1 font-serif text-3xl font-semibold text-ink">Health Insights</h1>
          <p className="mt-1 text-xs text-ink-secondary">{data.transparency_note}</p>
        </div>
        <div className="flex items-center gap-2">
          {[7, 14, 30].map((d) => (
            <button
              key={d}
              type="button"
              onClick={() => setDays(d)}
              className={`rounded-md border px-3 py-1.5 text-xs font-medium ${
                days === d ? 'border-forest bg-forest text-white' : 'border-line bg-white text-ink-secondary'
              }`}
            >
              {d}d
            </button>
          ))}
          <button type="button" onClick={exportCsv} className="btn-secondary py-1.5 px-3 text-xs">
            <Download className="h-3.5 w-3.5" /> CSV
          </button>
        </div>
      </div>

      {/* Averages Summary */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <div className="surface-card p-5">
          <p className="text-xs text-ink-secondary">Average Sleep Logged</p>
          <p className="mt-1 font-serif text-3xl text-ink">{data.averages.avg_sleep_hours ?? '—'} {data.averages.avg_sleep_hours ? 'hrs' : ''}</p>
        </div>
        <div className="surface-card p-5">
          <p className="text-xs text-ink-secondary">Average Hydration</p>
          <p className="mt-1 font-serif text-3xl text-ink">{data.averages.avg_hydration_ml ?? '—'} {data.averages.avg_hydration_ml ? 'ml' : ''}</p>
        </div>
        <div className="surface-card p-5">
          <p className="text-xs text-ink-secondary">Average Mood Rating</p>
          <p className="mt-1 font-serif text-3xl text-ink">{data.averages.avg_mood_score ?? '—'} {data.averages.avg_mood_score ? '/ 5' : ''}</p>
        </div>
        <div className="surface-card p-5">
          <p className="text-xs text-ink-secondary">Workouts Completed</p>
          <p className="mt-1 font-serif text-3xl text-ink">{data.workout_summary.sessions_count} <span className="text-sm font-sans text-ink-secondary">({data.workout_summary.total_minutes} min)</span></p>
        </div>
      </div>

      {/* Charts */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <section className="surface-card p-6">
          <h2 className="font-serif text-xl text-ink">Sleep Duration (hours)</h2>
          <p className="text-xs text-ink-secondary">Accessible summary: {data.sleep_series.length} sleep entry(ies) logged in the last {days} days.</p>
          {data.sleep_series.length === 0 ? (
            <p className="py-12 text-center text-sm text-ink-secondary">Log sleep on your Overview page to see trends.</p>
          ) : (
            <div className="mt-4 h-60 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={data.sleep_series}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E2E6DF" />
                  <XAxis dataKey="date" tick={{ fontSize: 11, fill: '#68736B' }} />
                  <YAxis domain={[0, 12]} tick={{ fontSize: 11, fill: '#68736B' }} />
                  <Tooltip />
                  <Line type="monotone" dataKey="hours" stroke="#183D32" strokeWidth={2} dot={{ r: 3 }} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          )}
        </section>

        <section className="surface-card p-6">
          <h2 className="font-serif text-xl text-ink">Hydration (ml per day)</h2>
          <p className="text-xs text-ink-secondary">Accessible summary: {data.hydration_series.length} day(s) of hydration logged.</p>
          {data.hydration_series.length === 0 ? (
            <p className="py-12 text-center text-sm text-ink-secondary">Tap +250 ml on your Overview page to start tracking.</p>
          ) : (
            <div className="mt-4 h-60 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data.hydration_series}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E2E6DF" />
                  <XAxis dataKey="date" tick={{ fontSize: 11, fill: '#68736B' }} />
                  <YAxis tick={{ fontSize: 11, fill: '#68736B' }} />
                  <Tooltip />
                  <Bar dataKey="amount_ml" fill="#789681" radius={[4, 4, 0, 0]} />
                </BarChart>
              </ResponsiveContainer>
            </div>
          )}
        </section>

        <section className="surface-card p-6 lg:col-span-2">
          <h2 className="font-serif text-xl text-ink">Mood, Energy &amp; Stress Trends (1–5 scale)</h2>
          <p className="text-xs text-ink-secondary">Personal self-check ratings only — never a psychiatric diagnosis.</p>
          {data.mood_series.length === 0 ? (
            <p className="py-10 text-center text-sm text-ink-secondary">Record a daily check-in under Mental Wellness to populate this chart.</p>
          ) : (
            <div className="mt-4 h-64 w-full">
              <ResponsiveContainer width="100%" height="100%">
                <LineChart data={data.mood_series}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#E2E6DF" />
                  <XAxis dataKey="date" tick={{ fontSize: 11, fill: '#68736B' }} />
                  <YAxis domain={[1, 5]} ticks={[1, 2, 3, 4, 5]} tick={{ fontSize: 11, fill: '#68736B' }} />
                  <Tooltip />
                  <Line type="monotone" dataKey="mood_score" name="Mood" stroke="#183D32" strokeWidth={2} />
                  <Line type="monotone" dataKey="energy" name="Energy" stroke="#789681" strokeWidth={2} />
                  <Line type="monotone" dataKey="stress" name="Stress" stroke="#B7794C" strokeWidth={2} />
                </LineChart>
              </ResponsiveContainer>
            </div>
          )}
        </section>
      </div>
    </div>
  );
}
