'use client';

import React, { useCallback, useEffect, useState } from 'react';
import Link from 'next/link';
import {
  AlertTriangle,
  CheckCircle2,
  Circle,
  Copy,
  Download,
  Plus,
  Trash2,
} from 'lucide-react';
import { API_BASE, apiFetch } from '@/lib/api';
import { formatTimeLabel } from '@/lib/utils';
import { AIRecommendationCard } from '@/components/AIRecommendationCard';

interface RoutineTemplate {
  key: string;
  label: string;
  description: string;
  activity_count: number;
}

interface RoutineActivity {
  id: string;
  title: string;
  category: string;
  start_time: string;
  end_time: string;
  duration_minutes: number;
  completed_today: boolean;
}

interface RoutineItem {
  id: string;
  name: string;
  template_type: string | null;
  is_active: boolean;
  activities: RoutineActivity[];
  analysis: {
    totals_hours: Record<string, number>;
    allocated_minutes: number;
    unallocated_minutes: number;
    overlaps: { first: string; second: string; overlap_minutes: number }[];
    recommendations: string[];
  };
}

export default function RoutinePlannerPage() {
  const [templates, setTemplates] = useState<RoutineTemplate[]>([]);
  const [routines, setRoutines] = useState<RoutineItem[]>([]);
  const [activeId, setActiveId] = useState<string>('');
  const [loading, setLoading] = useState(true);
  const [newAct, setNewAct] = useState({ title: '', category: 'fitness', start_time: '07:00', end_time: '07:30' });
  const [message, setMessage] = useState('');

  const load = useCallback(async () => {
    try {
      const [tmpl, list] = await Promise.all([
        apiFetch<RoutineTemplate[]>('/routines/templates'),
        apiFetch<RoutineItem[]>('/routines'),
      ]);
      setTemplates(tmpl);
      setRoutines(list);
      const act = list.find((r) => r.is_active) || list[0];
      if (act && (!activeId || !list.some((r) => r.id === activeId))) {
        setActiveId(act.id);
      }
    } finally {
      setLoading(false);
    }
  }, [activeId]);

  useEffect(() => {
    load();
  }, [load]);

  const current = routines.find((r) => r.id === activeId) || routines[0] || null;

  const createFromTemplate = async (key: string, label: string) => {
    const r = await apiFetch<RoutineItem>('/routines', {
      method: 'POST',
      body: JSON.stringify({ name: `${label} Routine`, template_type: key }),
    });
    setActiveId(r.id);
    setMessage(`Created "${r.name}" and set it as active.`);
    load();
  };

  const addActivity = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!current || !newAct.title.trim()) return;
    await apiFetch(`/routines/${current.id}/activities`, {
      method: 'POST',
      body: JSON.stringify(newAct),
    });
    setNewAct({ title: '', category: 'fitness', start_time: '07:00', end_time: '07:30' });
    load();
  };

  const toggleAct = async (actId: string, done: boolean) => {
    await apiFetch(`/routines/activities/${actId}/toggle`, {
      method: 'POST',
      body: JSON.stringify({ completed: !done }),
    });
    load();
  };

  const deleteAct = async (actId: string) => {
    await apiFetch(`/routines/activities/${actId}`, { method: 'DELETE' });
    load();
  };

  const duplicateRoutine = async (id: string) => {
    const copy = await apiFetch<RoutineItem>(`/routines/${id}/duplicate`, { method: 'POST' });
    setActiveId(copy.id);
    load();
  };

  const deleteRoutine = async (id: string) => {
    await apiFetch(`/routines/${id}`, { method: 'DELETE' });
    setActiveId('');
    load();
  };

  if (loading) return <div className="text-sm text-ink-secondary">Loading routine planner...</div>;

  return (
    <div className="space-y-7">
      {/* AI Routine Optimization Card */}
      <AIRecommendationCard domain="routine" heading="Swastha AI · Routine Optimizer" />

      <div className="flex flex-col justify-between gap-4 border-b border-line pb-5 sm:flex-row sm:items-end">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-forest">Module 01 · Daily Rhythm</p>
          <h1 className="mt-1 font-serif text-3xl font-semibold text-ink">Personalized Routine Planner</h1>
          <p className="mt-1 text-sm text-ink-secondary">
            Build realistic schedules around work, study, shifts, or retirement — with automatic duration &amp; balance analysis.
          </p>
        </div>
        {current && (
          <div className="flex flex-wrap gap-2">
            <button type="button" onClick={() => duplicateRoutine(current.id)} className="btn-secondary py-2 px-3 text-xs">
              <Copy className="h-3.5 w-3.5" /> Duplicate
            </button>
            <a
              href={`${API_BASE}/routines/${current.id}/export-ics`}
              className="btn-secondary py-2 px-3 text-xs"
            >
              <Download className="h-3.5 w-3.5" /> Export .ics
            </a>
          </div>
        )}
      </div>

      {message && (
        <div className="rounded-md border border-status-success/30 bg-sage-light px-4 py-2.5 text-xs text-forest">
          {message}
        </div>
      )}

      {/* Routine Selector & Templates */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <div className="space-y-6 lg:col-span-8">
          {routines.length > 1 && (
            <div className="flex flex-wrap gap-2">
              {routines.map((r) => (
                <button
                  key={r.id}
                  type="button"
                  onClick={() => setActiveId(r.id)}
                  className={`rounded-md border px-3.5 py-2 text-xs font-medium ${
                    current?.id === r.id
                      ? 'border-forest bg-forest text-white'
                      : 'border-line bg-white text-ink hover:bg-ivory-muted'
                  }`}
                >
                  {r.name}
                </button>
              ))}
            </div>
          )}

          {current ? (
            <div className="surface-card p-6">
              <div className="flex items-center justify-between border-b border-line pb-4">
                <h2 className="font-serif text-xl text-ink">{current.name}</h2>
                <button
                  type="button"
                  onClick={() => deleteRoutine(current.id)}
                  className="text-xs text-status-error hover:underline"
                >
                  Delete routine
                </button>
              </div>

              <ul className="mt-3 divide-y divide-line">
                {current.activities.map((a) => (
                  <li key={a.id} className="flex items-center justify-between gap-3 py-3">
                    <button
                      type="button"
                      onClick={() => toggleAct(a.id, a.completed_today)}
                      className="flex min-w-0 flex-1 items-center gap-3 text-left"
                    >
                      {a.completed_today ? (
                        <CheckCircle2 className="h-4 w-4 shrink-0 text-status-success" />
                      ) : (
                        <Circle className="h-4 w-4 shrink-0 text-line" />
                      )}
                      <div className="min-w-0">
                        <p className={`text-sm ${a.completed_today ? 'text-ink-secondary line-through' : 'font-medium text-ink'}`}>
                          {a.title}
                        </p>
                        <p className="text-xs text-ink-secondary capitalize">
                          {a.category.replace(/_/g, ' ')} · {a.duration_minutes} min
                        </p>
                      </div>
                    </button>
                    <div className="flex shrink-0 items-center gap-3">
                      <span className="text-xs text-ink-secondary">
                        {formatTimeLabel(a.start_time)} – {formatTimeLabel(a.end_time)}
                      </span>
                      <button
                        type="button"
                        onClick={() => deleteAct(a.id)}
                        className="text-ink-secondary hover:text-status-error"
                        aria-label={`Remove ${a.title}`}
                      >
                        <Trash2 className="h-3.5 w-3.5" />
                      </button>
                    </div>
                  </li>
                ))}
              </ul>

              {/* Add Custom Activity Form */}
              <form onSubmit={addActivity} className="mt-5 grid grid-cols-1 gap-3 border-t border-line pt-5 sm:grid-cols-12">
                <input
                  required
                  placeholder="Add activity block (e.g. Evening Walk)"
                  value={newAct.title}
                  onChange={(e) => setNewAct({ ...newAct, title: e.target.value })}
                  className="input-field sm:col-span-4"
                />
                <select
                  value={newAct.category}
                  onChange={(e) => setNewAct({ ...newAct, category: e.target.value })}
                  className="input-field sm:col-span-3"
                >
                  <option value="health">Health / Hydration</option>
                  <option value="fitness">Fitness / Yoga</option>
                  <option value="nutrition">Meals / Nutrition</option>
                  <option value="work">Work</option>
                  <option value="study">Study</option>
                  <option value="mental_wellness">Mental Wellness</option>
                  <option value="leisure">Leisure / Family</option>
                  <option value="sleep">Sleep</option>
                </select>
                <input type="time" value={newAct.start_time} onChange={(e) => setNewAct({ ...newAct, start_time: e.target.value })} className="input-field sm:col-span-2" />
                <input type="time" value={newAct.end_time} onChange={(e) => setNewAct({ ...newAct, end_time: e.target.value })} className="input-field sm:col-span-2" />
                <button type="submit" className="btn-primary px-3 sm:col-span-1" aria-label="Add activity">
                  <Plus className="h-4 w-4" />
                </button>
              </form>
            </div>
          ) : (
            <div className="surface-card p-10 text-center">
              <p className="font-serif text-xl text-ink">Choose a starter template to plan your day</p>
              <p className="mt-2 text-sm text-ink-secondary">Pick a lifestyle template on the right — you can customize every time block afterward.</p>
            </div>
          )}
        </div>

        {/* Right Side: Routine Analyzer + Templates */}
        <div className="space-y-6 lg:col-span-4">
          {current && (
            <section className="surface-card p-6">
              <h2 className="font-serif text-xl text-ink">Routine Analyzer</h2>
              <div className="mt-4 grid grid-cols-2 gap-3 text-sm">
                {[
                  ['Sleep', `${current.analysis.totals_hours.sleep || 0}h`],
                  ['Work / Study', `${current.analysis.totals_hours.work_study || 0}h`],
                  ['Movement', `${current.analysis.totals_hours.fitness || 0}h`],
                  ['Meals', `${current.analysis.totals_hours.nutrition || 0}h`],
                  ['Mind / Rest', `${current.analysis.totals_hours.mental_wellness || 0}h`],
                  ['Leisure', `${current.analysis.totals_hours.leisure || 0}h`],
                ].map(([label, val]) => (
                  <div key={label} className="rounded-md border border-line bg-ivory p-3">
                    <p className="text-[11px] text-ink-secondary">{label}</p>
                    <p className="mt-0.5 font-serif text-lg text-ink">{val}</p>
                  </div>
                ))}
              </div>

              {current.analysis.overlaps.length > 0 && (
                <div className="mt-4 rounded-md border border-status-warning/40 bg-terracotta-light p-3 text-xs text-ink">
                  <p className="flex items-center gap-1.5 font-medium text-status-warning">
                    <AlertTriangle className="h-3.5 w-3.5" /> Overlapping blocks detected
                  </p>
                  <ul className="mt-1.5 space-y-1 text-ink-secondary">
                    {current.analysis.overlaps.map((o, i) => (
                      <li key={i}>{o.first} &amp; {o.second} ({o.overlap_minutes}m)</li>
                    ))}
                  </ul>
                </div>
              )}

              <div className="mt-4 border-t border-line pt-4">
                <p className="text-xs font-semibold uppercase tracking-wider text-forest">Practical Suggestions</p>
                <ul className="mt-2 space-y-2 text-xs leading-relaxed text-ink-secondary">
                  {current.analysis.recommendations.map((rec, i) => (
                    <li key={i}>• {rec}</li>
                  ))}
                </ul>
              </div>
            </section>
          )}

          <section className="surface-card border-l-4 border-l-terracotta p-5">
            <p className="text-[11px] font-bold uppercase tracking-wider text-terracotta">Charaka Samhita · Su7#36–37</p>
            <h2 className="mt-1 font-serif text-lg text-ink">Quarter-Step Habit Change</h2>
            <p className="mt-1 text-xs leading-relaxed text-ink-secondary">
              Instead of forcing an abrupt overnight overhaul, shift one habit by 25% every 2–3 days so your new routine sticks calmly.
            </p>
            <Link href="/dashboard/charaka?tab=daily" className="mt-2.5 inline-block text-xs font-semibold text-forest underline">
              Open Dinacharya &amp; 1/4-Step Tracker →
            </Link>
          </section>

          <section className="surface-card p-6">
            <h2 className="font-serif text-xl text-ink">Lifestyle Templates</h2>
            <p className="mt-1 text-xs text-ink-secondary">Start a new routine from an age- or profession-aware structure.</p>
            <div className="mt-4 space-y-2.5">
              {templates.map((tmpl) => (
                <button
                  key={tmpl.key}
                  type="button"
                  onClick={() => createFromTemplate(tmpl.key, tmpl.label)}
                  className="w-full rounded-md border border-line bg-ivory/60 p-3.5 text-left transition-colors hover:border-forest hover:bg-white"
                >
                  <div className="flex items-center justify-between">
                    <span className="text-sm font-medium text-ink">{tmpl.label}</span>
                    <span className="text-[11px] text-ink-secondary">{tmpl.activity_count} blocks</span>
                  </div>
                  <p className="mt-1 text-xs text-ink-secondary">{tmpl.description}</p>
                </button>
              ))}
            </div>
          </section>
        </div>
      </div>
    </div>
  );
}
