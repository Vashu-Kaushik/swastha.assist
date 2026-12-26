'use client';

import React, { useCallback, useEffect, useState } from 'react';
import Link from 'next/link';
import {
  ArrowRight,
  CheckCircle2,
  Circle,
  Droplets,
  Moon,
  Plus,
  Smile,
  Utensils,
} from 'lucide-react';
import { apiFetch } from '@/lib/api';
import { formatIndianDate, formatTimeLabel } from '@/lib/utils';
import { AIRecommendationCard } from '@/components/AIRecommendationCard';

interface DashboardSummary {
  greeting_name: string;
  is_demo: boolean;
  date: string;
  routine: {
    name: string | null;
    items: {
      id: string;
      title: string;
      category: string;
      start_time: string;
      end_time: string;
      duration_minutes: number;
      completed: boolean;
    }[];
    completed_count: number;
    total_count: number;
  };
  hydration: { today_ml: number; goal_ml: number };
  latest_sleep: { log_date: string; duration_hours: number; quality_rating: number } | null;
  latest_mood: { mood_label: string; mood_score: number; energy_level: number; stress_level: number } | null;
  habit_consistency: { percentage: number | null; completed_7d: number; expected_7d: number; label: string };
  today_meals: { id: string; meal_slot: string; title: string | null; prep_minutes: number | null }[];
  yoga_preview: { course_id: string; title: string; completed_lessons: number; total_lessons: number } | null;
  recent_measurements: {
    id: string;
    measurement_type: string;
    value_primary: number;
    value_secondary: number | null;
    unit: string;
    measured_at: string;
  }[];
  habits_today: { id: string; title: string; category: string; completed_today: boolean }[];
}

export default function DashboardOverviewPage() {
  const [data, setData] = useState<DashboardSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [sleepHours, setSleepHours] = useState('7.5');
  const [showSleepForm, setShowSleepForm] = useState(false);

  const load = useCallback(async () => {
    try {
      const res = await apiFetch<DashboardSummary>('/dashboard/summary');
      setData(res);
    } catch {
      // handled cleanly by empty state
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const addWater = async (ml: number) => {
    await apiFetch('/dashboard/hydration', { method: 'POST', body: JSON.stringify({ amount_ml: ml }) });
    load();
  };

  const toggleHabit = async (habitId: string, current: boolean) => {
    await apiFetch(`/habits/${habitId}/toggle`, {
      method: 'POST',
      body: JSON.stringify({ completed: !current }),
    });
    load();
  };

  const toggleRoutineAct = async (actId: string, current: boolean) => {
    await apiFetch(`/routines/activities/${actId}/toggle`, {
      method: 'POST',
      body: JSON.stringify({ completed: !current }),
    });
    load();
  };

  const saveSleep = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiFetch('/dashboard/sleep', {
      method: 'POST',
      body: JSON.stringify({ duration_hours: Number(sleepHours), quality_rating: 4 }),
    });
    setShowSleepForm(false);
    load();
  };

  if (loading) {
    return <div className="text-sm text-ink-secondary">Loading today&apos;s workspace...</div>;
  }

  if (!data) {
    return <div className="surface-card p-8 text-sm text-ink-secondary">Unable to load your dashboard right now. Please refresh.</div>;
  }

  const hydrationPct = Math.min(100, Math.round((data.hydration.today_ml / Math.max(1, data.hydration.goal_ml)) * 100));

  return (
    <div className="space-y-7">
      {/* Cross-pillar Swastha AI Daily Coaching */}
      <AIRecommendationCard domain="dashboard" heading="Swastha AI · Your Daily Coaching" />

      {/* Greeting Header */}
      <div className="flex flex-col justify-between gap-4 border-b border-line pb-6 sm:flex-row sm:items-end">
        <div>
          <p className="text-xs font-medium uppercase tracking-wider text-terracotta">
            {formatIndianDate(data.date)}
          </p>
          <h1 className="mt-1 font-serif text-3xl font-semibold text-ink sm:text-4xl">
            Good day, {data.greeting_name}
          </h1>
          <p className="mt-1 text-sm text-ink-secondary">
            Plan your day, track everyday habits, and review your personal wellness records.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <Link href="/dashboard/routine" className="btn-secondary py-2 px-3.5 text-xs">Plan your day</Link>
          <Link href="/dashboard/health-card" className="btn-primary py-2 px-3.5 text-xs">Add a health record</Link>
        </div>
      </div>

      {/* One-Tap Quick Log Strip (HealthifyMe-inspired low friction) */}
      <div className="flex flex-wrap items-center gap-2.5">
        <button type="button" onClick={() => addWater(250)} className="btn-secondary py-2 px-3.5 text-xs">
          <Droplets className="h-3.5 w-3.5 text-sage" /> +250 ml Water
        </button>
        <Link href="/dashboard/nutrition" className="btn-secondary py-2 px-3.5 text-xs">
          <Utensils className="h-3.5 w-3.5 text-terracotta" /> Log a Meal
        </Link>
        <button type="button" onClick={() => setShowSleepForm(true)} className="btn-secondary py-2 px-3.5 text-xs">
          <Moon className="h-3.5 w-3.5 text-forest" /> Log Sleep
        </button>
        <Link href="/dashboard/mental-wellness" className="btn-secondary py-2 px-3.5 text-xs">
          <Smile className="h-3.5 w-3.5 text-terracotta" /> Mood Check-In
        </Link>
      </div>

      {/* Top Real-Record Snapshot Strip */}
      <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 xl:grid-cols-4">
        <div className="surface-card p-5">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-ink-secondary">Sleep</span>
            <Moon className="h-4 w-4 text-forest" />
          </div>
          {data.latest_sleep ? (
            <div className="mt-2.5">
              <p className="font-serif text-2xl text-ink">{data.latest_sleep.duration_hours} hrs</p>
              <p className="mt-0.5 text-xs text-ink-secondary">
                Quality {data.latest_sleep.quality_rating}/5 · {formatIndianDate(data.latest_sleep.log_date)}
              </p>
            </div>
          ) : (
            <div className="mt-2.5">
              <p className="text-sm text-ink-secondary">No sleep logged yet.</p>
              <button type="button" onClick={() => setShowSleepForm(true)} className="mt-1.5 text-xs font-medium text-forest hover:underline">
                Log your first night of sleep
              </button>
            </div>
          )}
          {showSleepForm && (
            <form onSubmit={saveSleep} className="mt-3 flex gap-2">
              <input type="number" step="0.5" min="1" max="16" value={sleepHours} onChange={(e) => setSleepHours(e.target.value)} className="input-field py-1.5 text-xs" />
              <button type="submit" className="btn-primary py-1.5 px-3 text-xs">Save</button>
            </form>
          )}
        </div>

        <div className="surface-card p-5">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-ink-secondary">Hydration today</span>
            <Droplets className="h-4 w-4 text-sage" />
          </div>
          <p className="mt-2.5 font-serif text-2xl text-ink">
            {data.hydration.today_ml} <span className="text-sm font-sans text-ink-secondary">/ {data.hydration.goal_ml} ml</span>
          </p>
          <div className="mt-2.5 h-1.5 w-full overflow-hidden rounded-full bg-ivory-muted">
            <div className="h-full bg-forest transition-all" style={{ width: `${hydrationPct}%` }} />
          </div>
          <div className="mt-3 flex gap-2">
            <button type="button" onClick={() => addWater(250)} className="rounded border border-line bg-ivory px-2.5 py-1 text-xs font-medium text-ink hover:bg-sage-light">
              +250 ml
            </button>
            <button type="button" onClick={() => addWater(500)} className="rounded border border-line bg-ivory px-2.5 py-1 text-xs font-medium text-ink hover:bg-sage-light">
              +500 ml
            </button>
          </div>
        </div>

        <div className="surface-card p-5">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-ink-secondary">Mood check-in</span>
            <Smile className="h-4 w-4 text-terracotta" />
          </div>
          {data.latest_mood ? (
            <div className="mt-2.5">
              <p className="font-serif text-2xl text-ink">{data.latest_mood.mood_label}</p>
              <p className="mt-0.5 text-xs text-ink-secondary">
                Energy {data.latest_mood.energy_level}/5 · Stress {data.latest_mood.stress_level}/5
              </p>
            </div>
          ) : (
            <div className="mt-2.5">
              <p className="text-sm text-ink-secondary">No check-in yet.</p>
              <Link href="/dashboard/mental-wellness" className="mt-1.5 inline-block text-xs font-medium text-forest hover:underline">
                Record how you feel
              </Link>
            </div>
          )}
        </div>

        <div className="surface-card p-5">
          <div className="flex items-center justify-between">
            <span className="text-xs font-medium text-ink-secondary">Weekly habit consistency</span>
            <CheckCircle2 className="h-4 w-4 text-status-success" />
          </div>
          <p className="mt-2.5 font-serif text-2xl text-ink">
            {data.habit_consistency.percentage !== null ? `${data.habit_consistency.percentage}%` : '—'}
          </p>
          <p className="mt-0.5 text-[11px] leading-snug text-ink-secondary">
            {data.habit_consistency.percentage !== null
              ? `${data.habit_consistency.completed_7d}/${data.habit_consistency.expected_7d} habit check-ins (non-clinical)`
              : 'Add daily habits to track weekly consistency.'}
          </p>
        </div>
      </div>

      {/* Main Asymmetric Workspace Grid */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        {/* Today's Routine */}
        <section className="surface-card p-6 lg:col-span-7">
          <div className="flex items-center justify-between border-b border-line pb-4">
            <div>
              <h2 className="font-serif text-xl font-semibold text-ink">
                {data.routine.name || "Today's Routine"}
              </h2>
              <p className="text-xs text-ink-secondary">
                {data.routine.total_count > 0
                  ? `${data.routine.completed_count} of ${data.routine.total_count} blocks completed today`
                  : 'Create a routine tailored to your work, study, or shift schedule'}
              </p>
            </div>
            <Link href="/dashboard/routine" className="inline-flex items-center gap-1 text-xs font-medium text-forest hover:underline">
              Open planner <ArrowRight className="h-3.5 w-3.5" />
            </Link>
          </div>

          {data.routine.items.length === 0 ? (
            <div className="py-10 text-center">
              <p className="text-sm text-ink-secondary">You don&apos;t have an active routine yet.</p>
              <Link href="/dashboard/routine" className="btn-secondary mt-4 text-xs">
                <Plus className="h-3.5 w-3.5" /> Choose a routine template
              </Link>
            </div>
          ) : (
            <ul className="mt-4 divide-y divide-line">
              {data.routine.items.slice(0, 7).map((item) => (
                <li key={item.id} className="flex items-center justify-between gap-3 py-3">
                  <button
                    type="button"
                    onClick={() => toggleRoutineAct(item.id, item.completed)}
                    className="flex min-w-0 flex-1 items-center gap-3 text-left"
                  >
                    {item.completed ? (
                      <CheckCircle2 className="h-4 w-4 shrink-0 text-status-success" />
                    ) : (
                      <Circle className="h-4 w-4 shrink-0 text-line" />
                    )}
                    <div className="min-w-0">
                      <p className={`truncate text-sm ${item.completed ? 'text-ink-secondary line-through' : 'font-medium text-ink'}`}>
                        {item.title}
                      </p>
                      <p className="text-xs text-ink-secondary capitalize">{item.category.replace(/_/g, ' ')}</p>
                    </div>
                  </button>
                  <span className="shrink-0 text-xs text-ink-secondary">
                    {formatTimeLabel(item.start_time)}
                  </span>
                </li>
              ))}
            </ul>
          )}
        </section>

        {/* Right Contextual Column */}
        <div className="space-y-6 lg:col-span-5">
          {/* Today's Habits */}
          <section className="surface-card p-6">
            <h2 className="font-serif text-xl font-semibold text-ink">Daily Habits</h2>
            {data.habits_today.length === 0 ? (
              <p className="mt-3 text-xs text-ink-secondary">
                No habits created yet. Add small, realistic habits in{' '}
                <Link href="/dashboard/know-yourself" className="text-forest underline">Know Yourself</Link>.
              </p>
            ) : (
              <ul className="mt-3 space-y-2.5">
                {data.habits_today.map((h) => (
                  <li key={h.id}>
                    <button
                      type="button"
                      onClick={() => toggleHabit(h.id, h.completed_today)}
                      className="flex w-full items-center gap-2.5 rounded-md border border-line px-3 py-2.5 text-left text-sm hover:bg-ivory"
                    >
                      {h.completed_today ? (
                        <CheckCircle2 className="h-4 w-4 shrink-0 text-status-success" />
                      ) : (
                        <Circle className="h-4 w-4 shrink-0 text-line" />
                      )}
                      <span className={h.completed_today ? 'text-ink-secondary line-through' : 'text-ink'}>
                        {h.title}
                      </span>
                    </button>
                  </li>
                ))}
              </ul>
            )}
          </section>

          {/* Today's Meals Preview */}
          <section className="surface-card p-6">
            <div className="flex items-center justify-between">
              <h2 className="flex items-center gap-2 font-serif text-xl font-semibold text-ink">
                <Utensils className="h-4 w-4 text-terracotta" /> Your meals for today
              </h2>
              <Link href="/dashboard/nutrition" className="text-xs font-medium text-forest hover:underline">Manage</Link>
            </div>
            {data.today_meals.length === 0 ? (
              <p className="mt-3 text-xs text-ink-secondary">
                No meal plan active.{' '}
                <Link href="/dashboard/nutrition" className="text-forest underline">Generate a weekly Indian meal plan</Link>.
              </p>
            ) : (
              <ul className="mt-3 divide-y divide-line text-sm">
                {data.today_meals.map((m) => (
                  <li key={m.id} className="flex items-center justify-between gap-3 py-2.5">
                    <span className="text-xs capitalize text-ink-secondary w-24 shrink-0">{m.meal_slot.replace(/_/g, ' ')}</span>
                    <span className="truncate flex-1 font-medium text-ink">{m.title || 'Custom meal'}</span>
                  </li>
                ))}
              </ul>
            )}
          </section>

          {/* Continue Yoga Course */}
          {data.yoga_preview && (
            <section className="surface-card p-6">
              <p className="text-xs font-semibold uppercase tracking-wider text-forest">Yoga Academy</p>
              <h2 className="mt-1 font-serif text-lg text-ink">{data.yoga_preview.title}</h2>
              <p className="mt-1 text-xs text-ink-secondary">
                {data.yoga_preview.completed_lessons} of {data.yoga_preview.total_lessons} lessons completed
              </p>
              <div className="mt-3 h-1.5 w-full overflow-hidden rounded-full bg-ivory-muted">
                <div
                  className="h-full bg-sage"
                  style={{
                    width: `${(data.yoga_preview.completed_lessons / Math.max(1, data.yoga_preview.total_lessons)) * 100}%`,
                  }}
                />
              </div>
              <Link href="/dashboard/fitness#yoga" className="mt-4 inline-flex items-center gap-1.5 text-xs font-medium text-forest hover:underline">
                Continue your yoga course <ArrowRight className="h-3.5 w-3.5" />
              </Link>
            </section>
          )}
        </div>
      </div>

      {/* Recent Health Measurements */}
      <section className="surface-card p-6">
        <div className="flex items-center justify-between border-b border-line pb-4">
          <div>
            <h2 className="font-serif text-xl font-semibold text-ink">Recent Health Measurements</h2>
            <p className="text-xs text-ink-secondary">User-entered values recorded in your Digital Health Card (not clinically verified).</p>
          </div>
          <Link href="/dashboard/health-card" className="text-xs font-medium text-forest hover:underline">
            Open Health Card
          </Link>
        </div>
        {data.recent_measurements.length === 0 ? (
          <p className="py-6 text-sm text-ink-secondary">
            No measurements logged yet. Track blood pressure, glucose, heart rate, or weight in your Digital Health Card.
          </p>
        ) : (
          <div className="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
            {data.recent_measurements.map((m) => (
              <div key={m.id} className="rounded-md border border-line bg-ivory p-4">
                <p className="text-xs capitalize text-ink-secondary">{m.measurement_type.replace(/_/g, ' ')}</p>
                <p className="mt-1 font-serif text-xl text-ink">
                  {m.value_primary}
                  {m.value_secondary ? `/${m.value_secondary}` : ''} <span className="text-xs font-sans text-ink-secondary">{m.unit}</span>
                </p>
                <p className="mt-1 text-[11px] text-ink-secondary">{formatIndianDate(m.measured_at)}</p>
              </div>
            ))}
          </div>
        )}
      </section>
    </div>
  );
}
