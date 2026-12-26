'use client';

import React, { useCallback, useEffect, useState } from 'react';
import Link from 'next/link';
import { Download, Plus, Trash2 } from 'lucide-react';
import { apiFetch } from '@/lib/api';
import { formatIndianDate } from '@/lib/utils';

interface Reflection {
  id: string;
  category: string;
  cadence: string;
  title: string;
  content: string;
  entry_date: string;
}

interface Goal {
  id: string;
  title: string;
  category: string;
  horizon: string;
  progress_percent: number;
  status: string;
}

const CATEGORIES = [
  { key: 'personal_strengths', label: 'Personal Strengths' },
  { key: 'areas_for_improvement', label: 'Areas for Improvement' },
  { key: 'short_term_goals', label: 'Short-Term Goals' },
  { key: 'long_term_goals', label: 'Long-Term Goals' },
  { key: 'personal_values', label: 'Personal Values' },
  { key: 'emotional_awareness', label: 'Emotional Awareness' },
  { key: 'stress_triggers', label: 'Stress Triggers' },
  { key: 'daily_habits', label: 'Daily Habits' },
  { key: 'relationships', label: 'Personal Relationships' },
  { key: 'work_life_balance', label: 'Work-Life Balance' },
  { key: 'life_satisfaction', label: 'Life Satisfaction' },
];

export default function KnowYourselfPage() {
  const [entries, setEntries] = useState<Reflection[]>([]);
  const [goals, setGoals] = useState<Goal[]>([]);
  const [form, setForm] = useState({ category: 'personal_strengths', cadence: 'weekly', title: '', content: '' });
  const [goalForm, setGoalForm] = useState({ title: '', category: 'routine', horizon: 'short_term' });

  const load = useCallback(async () => {
    const [r, g] = await Promise.all([
      apiFetch<Reflection[]>('/reflections'),
      apiFetch<Goal[]>('/goals'),
    ]);
    setEntries(r);
    setGoals(g);
  }, []);

  useEffect(() => {
    load().catch(() => {});
  }, [load]);

  const saveReflection = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiFetch('/reflections', { method: 'POST', body: JSON.stringify(form) });
    setForm({ ...form, title: '', content: '' });
    load();
  };

  const deleteReflection = async (id: string) => {
    await apiFetch(`/reflections/${id}`, { method: 'DELETE' });
    load();
  };

  const addGoal = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiFetch('/goals', { method: 'POST', body: JSON.stringify(goalForm) });
    setGoalForm({ ...goalForm, title: '' });
    load();
  };

  const bumpGoal = async (g: Goal, pct: number) => {
    await apiFetch(`/goals/${g.id}`, { method: 'PATCH', body: JSON.stringify({ progress_percent: pct }) });
    load();
  };

  const exportJson = () => {
    const blob = new Blob([JSON.stringify({ reflections: entries, goals }, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'swastha-know-yourself.json';
    a.click();
    URL.revokeObjectURL(url);
  };

  return (
    <div className="space-y-8">
      <div className="flex flex-col justify-between gap-4 border-b border-line pb-5 sm:flex-row sm:items-end">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-forest">Intrapersonal Development</p>
          <h1 className="mt-1 font-serif text-3xl font-semibold text-ink">Know Yourself</h1>
          <p className="mt-1 text-sm text-ink-secondary">
            Take a moment to reflect privately on strengths, values, triggers, and goals — without pseudoscientific personality labels.
          </p>
        </div>
        <button type="button" onClick={exportJson} className="btn-secondary py-2 px-3.5 text-xs">
          <Download className="h-3.5 w-3.5" /> Export Reflections
        </button>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <form onSubmit={saveReflection} className="surface-card space-y-4 p-6 lg:col-span-6">
          <h2 className="font-serif text-xl text-ink">Write a Private Reflection</h2>
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
            <div>
              <label className="label-text">Category</label>
              <select value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value })} className="input-field">
                {CATEGORIES.map((c) => <option key={c.key} value={c.key}>{c.label}</option>)}
              </select>
            </div>
            <div>
              <label className="label-text">Cadence</label>
              <select value={form.cadence} onChange={(e) => setForm({ ...form, cadence: e.target.value })} className="input-field">
                <option value="ad_hoc">Personal note</option>
                <option value="weekly">Weekly reflection</option>
                <option value="monthly">Monthly reflection</option>
              </select>
            </div>
          </div>
          <div>
            <label className="label-text">Title</label>
            <input required value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} className="input-field" placeholder="e.g. What gave me energy this week" />
          </div>
          <div>
            <label className="label-text">Reflection</label>
            <textarea required rows={4} value={form.content} onChange={(e) => setForm({ ...form, content: e.target.value })} className="input-field" placeholder="Write honestly for your own review..." />
          </div>
          <button type="submit" className="btn-primary w-full">Save Reflection</button>
        </form>

        <section className="surface-card p-6 lg:col-span-6">
          <h2 className="font-serif text-xl text-ink">Personal Goals &amp; Milestones</h2>
          <form onSubmit={addGoal} className="mt-4 flex flex-col gap-2 sm:flex-row">
            <input required placeholder="Add a clear goal..." value={goalForm.title} onChange={(e) => setGoalForm({ ...goalForm, title: e.target.value })} className="input-field flex-1" />
            <select value={goalForm.horizon} onChange={(e) => setGoalForm({ ...goalForm, horizon: e.target.value })} className="input-field sm:w-36">
              <option value="short_term">Short-term</option>
              <option value="long_term">Long-term</option>
            </select>
            <button type="submit" className="btn-primary px-3.5"><Plus className="h-4 w-4" /></button>
          </form>

          <div className="mt-5 space-y-3">
            {goals.length === 0 ? (
              <p className="text-sm text-ink-secondary">No goals added yet.</p>
            ) : (
              goals.map((g) => (
                <div key={g.id} className="rounded-md border border-line bg-ivory/60 p-4">
                  <div className="flex items-center justify-between gap-2">
                    <p className="text-sm font-medium text-ink">{g.title}</p>
                    <span className="text-xs text-forest font-medium">{g.progress_percent}%</span>
                  </div>
                  <p className="text-[11px] capitalize text-ink-secondary mt-0.5">{g.horizon.replace(/_/g, ' ')} · {g.category}</p>
                  <input
                    type="range"
                    min={0}
                    max={100}
                    step={5}
                    value={g.progress_percent}
                    onChange={(e) => bumpGoal(g, Number(e.target.value))}
                    className="mt-2 w-full accent-forest"
                    aria-label={`Progress for ${g.title}`}
                  />
                </div>
              ))
            )}
          </div>
        </section>
      </div>

      {/* Classical Reflective Lens (Non-Labeling) */}
      <section className="surface-card border-l-4 border-l-forest p-5">
        <div className="flex flex-col justify-between gap-2 sm:flex-row sm:items-center">
          <div>
            <p className="text-[11px] font-bold uppercase tracking-wider text-forest">Charaka Samhita Reflection Prompts · Sa4#36–40</p>
            <p className="mt-1 text-xs text-ink-secondary">
              Use <strong>Sattva</strong> (clarity), <strong>Rajas</strong> (urgency/drive), and <strong>Tamas</strong> (need for rest or inertia)
              strictly as open-ended check-in questions — never as fixed personality boxes.
            </p>
          </div>
          <Link href="/dashboard/charaka?tab=daily" className="btn-secondary shrink-0 whitespace-nowrap px-3 py-1.5 text-xs">
            View Prompts &amp; 1/4-Step Habit Tool
          </Link>
        </div>
      </section>

      {/* Reflection Timeline */}
      <section className="surface-card p-6">
        <h2 className="font-serif text-xl text-ink">Your Reflection Timeline</h2>
        {entries.length === 0 ? (
          <p className="mt-3 text-sm text-ink-secondary">No private reflections yet. Write your first entry above.</p>
        ) : (
          <div className="mt-4 divide-y divide-line">
            {entries.map((r) => (
              <article key={r.id} className="py-4">
                <div className="flex items-start justify-between gap-3">
                  <div>
                    <p className="text-xs text-terracotta capitalize font-medium">
                      {r.category.replace(/_/g, ' ')} · {r.cadence.replace(/_/g, ' ')} · {formatIndianDate(r.entry_date)}
                    </p>
                    <h3 className="mt-1 font-serif text-lg text-ink">{r.title}</h3>
                  </div>
                  <button type="button" onClick={() => deleteReflection(r.id)} className="text-ink-secondary hover:text-status-error" aria-label="Delete reflection">
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>
                <p className="mt-1.5 text-sm leading-relaxed text-ink-secondary whitespace-pre-line">{r.content}</p>
              </article>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
