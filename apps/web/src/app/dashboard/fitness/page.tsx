'use client';

import React, { useCallback, useEffect, useState } from 'react';
import { CheckCircle2, Circle, Clock, Pause, Play, RotateCcw } from 'lucide-react';
import { apiFetch } from '@/lib/api';
import { formatIndianDate } from '@/lib/utils';
import { AIRecommendationCard } from '@/components/AIRecommendationCard';

interface Exercise {
  id: string;
  name: string;
  sets: number;
  reps_or_duration: string;
  rest_seconds: number;
  instructions: string;
  alternative: string | null;
  safety_precaution: string | null;
}

interface WorkoutProgram {
  id: string;
  title: string;
  category: string;
  level: string;
  duration_minutes: number;
  equipment_needed: string;
  description: string;
  safety_notes: string;
  sessions: { id: string; title: string; duration_minutes: number; exercises: Exercise[] }[];
}

interface WorkoutLog {
  id: string;
  session_title: string;
  duration_minutes: number;
  logged_at: string;
}

interface YogaCourse {
  id: string;
  title: string;
  level: string;
  description: string;
  safety_notice: string;
  completed_lessons: number;
  total_lessons: number;
  lessons: {
    id: string;
    day_number: number;
    asana_name: string;
    sanskrit_name: string | null;
    difficulty: string;
    duration_minutes: number;
    instructions: string[];
    safety_precautions: string;
    contraindications: string;
    completed: boolean;
  }[];
}

export default function FitnessYogaPage() {
  const [programs, setPrograms] = useState<WorkoutProgram[]>([]);
  const [logs, setLogs] = useState<WorkoutLog[]>([]);
  const [courses, setCourses] = useState<YogaCourse[]>([]);
  const [levelFilter, setLevelFilter] = useState('');
  const [restSeconds, setRestSeconds] = useState<number>(0);
  const [timerActive, setTimerActive] = useState(false);
  const [toast, setToast] = useState('');

  const load = useCallback(async () => {
    const [p, l, y] = await Promise.all([
      apiFetch<WorkoutProgram[]>(`/fitness/programs${levelFilter ? `?level=${levelFilter}` : ''}`),
      apiFetch<WorkoutLog[]>('/fitness/logs'),
      apiFetch<YogaCourse[]>('/yoga/courses'),
    ]);
    setPrograms(p);
    setLogs(l);
    setCourses(y);
  }, [levelFilter]);

  useEffect(() => {
    load().catch(() => {});
  }, [load]);

  useEffect(() => {
    if (!timerActive || restSeconds <= 0) return;
    const t = setInterval(() => {
      setRestSeconds((s) => {
        if (s <= 1) {
          setTimerActive(false);
          return 0;
        }
        return s - 1;
      });
    }, 1000);
    return () => clearInterval(t);
  }, [timerActive, restSeconds]);

  const startRest = (sec: number) => {
    setRestSeconds(sec);
    setTimerActive(true);
  };

  const logSession = async (programId: string, title: string, duration: number) => {
    await apiFetch('/fitness/logs', {
      method: 'POST',
      body: JSON.stringify({ program_id: programId, session_title: title, duration_minutes: duration, perceived_effort: 3 }),
    });
    setToast(`Logged "${title}" (${duration} min).`);
    load();
  };

  const toggleLesson = async (lessonId: string, completed: boolean) => {
    await apiFetch(`/yoga/lessons/${lessonId}/progress`, {
      method: 'POST',
      body: JSON.stringify({ completed: !completed }),
    });
    load();
  };

  return (
    <div className="space-y-9">
      {/* AI Movement & Yoga Coaching */}
      <AIRecommendationCard domain="fitness" heading="Swastha AI · Movement & Yoga Suggestions" />

      <div className="flex flex-col justify-between gap-4 border-b border-line pb-5 sm:flex-row sm:items-end">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-forest">Module 03 · Movement &amp; Practice</p>
          <h1 className="mt-1 font-serif text-3xl font-semibold text-ink">Physical Fitness &amp; Yoga Academy</h1>
          <p className="mt-1 text-sm text-ink-secondary">
            Structured beginner, intermediate, and advanced workouts alongside lesson-by-lesson yoga courses.
          </p>
        </div>

        {/* Live Rest Timer Pill */}
        <div className="flex items-center gap-3 rounded-md border border-line bg-white px-4 py-2 text-sm">
          <Clock className="h-4 w-4 text-forest" />
          <span className="font-mono font-medium text-ink">00:{String(restSeconds).padStart(2, '0')}</span>
          <button type="button" onClick={() => setTimerActive((v) => !v)} className="text-forest" aria-label="Toggle rest timer">
            {timerActive ? <Pause className="h-4 w-4" /> : <Play className="h-4 w-4" />}
          </button>
          <button type="button" onClick={() => { setTimerActive(false); setRestSeconds(45); }} className="text-ink-secondary" aria-label="Reset timer to 45s">
            <RotateCcw className="h-3.5 w-3.5" />
          </button>
        </div>
      </div>

      {toast && <div className="rounded-md border border-status-success/30 bg-sage-light px-4 py-2.5 text-xs text-forest">{toast}</div>}

      {/* Workout Programs */}
      <section className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <h2 className="font-serif text-2xl font-semibold text-ink">Structured Workouts</h2>
          <div className="flex gap-1.5">
            {['', 'beginner', 'intermediate', 'advanced'].map((lvl) => (
              <button
                key={lvl || 'all'}
                type="button"
                onClick={() => setLevelFilter(lvl)}
                className={`rounded-md border px-3 py-1.5 text-xs font-medium capitalize ${
                  levelFilter === lvl ? 'border-forest bg-forest text-white' : 'border-line bg-white text-ink-secondary'
                }`}
              >
                {lvl || 'All Levels'}
              </button>
            ))}
          </div>
        </div>

        <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
          {programs.map((p) => (
            <div key={p.id} className="surface-card flex flex-col p-6">
              <div className="flex items-start justify-between gap-3">
                <div>
                  <span className="text-xs font-semibold uppercase tracking-wider text-terracotta">{p.level} · {p.duration_minutes} min</span>
                  <h3 className="mt-1 font-serif text-xl text-ink">{p.title}</h3>
                </div>
                <span className="rounded bg-ivory px-2.5 py-1 text-[11px] text-ink-secondary">{p.equipment_needed}</span>
              </div>
              <p className="mt-2 text-xs leading-relaxed text-ink-secondary">{p.description}</p>
              <p className="mt-2 rounded bg-terracotta-light/60 px-3 py-2 text-[11px] text-ink-secondary">
                <strong>Safety:</strong> {p.safety_notes}
              </p>

              {p.sessions[0] && (
                <div className="mt-4 space-y-2.5 flex-1">
                  {p.sessions[0].exercises.map((ex) => (
                    <div key={ex.id} className="rounded-md border border-line bg-ivory/60 p-3 text-xs">
                      <div className="flex items-center justify-between gap-2">
                        <span className="font-medium text-ink">{ex.name}</span>
                        <span className="text-ink-secondary">{ex.sets} × {ex.reps_or_duration}</span>
                      </div>
                      <p className="mt-1 text-ink-secondary">{ex.instructions}</p>
                      <div className="mt-2 flex flex-wrap items-center justify-between gap-2 text-[11px]">
                        {ex.alternative && <span className="text-forest">Alt: {ex.alternative}</span>}
                        {ex.rest_seconds > 0 && (
                          <button type="button" onClick={() => startRest(ex.rest_seconds)} className="rounded border border-line bg-white px-2 py-0.5 text-ink hover:border-forest">
                            Start {ex.rest_seconds}s rest
                          </button>
                        )}
                      </div>
                    </div>
                  ))}
                  <button
                    type="button"
                    onClick={() => logSession(p.id, p.sessions[0].title, p.duration_minutes)}
                    className="btn-primary mt-3 w-full py-2 text-xs"
                  >
                    Mark Session Complete
                  </button>
                </div>
              )}
            </div>
          ))}
        </div>
      </section>

      {/* Yoga Academy */}
      <section id="yoga" className="space-y-4 pt-4">
        <div>
          <h2 className="font-serif text-2xl font-semibold text-ink">Yoga Academy</h2>
          <p className="text-sm text-ink-secondary">Multi-day courses with Sanskrit names, safety precautions, and contraindications.</p>
        </div>
        <div className="space-y-5">
          {courses.map((c) => (
            <div key={c.id} className="surface-card p-6">
              <div className="flex flex-col justify-between gap-3 border-b border-line pb-4 sm:flex-row sm:items-center">
                <div>
                  <span className="text-xs font-semibold uppercase tracking-wider text-forest">{c.level}</span>
                  <h3 className="mt-0.5 font-serif text-2xl text-ink">{c.title}</h3>
                  <p className="mt-1 text-xs text-ink-secondary">{c.description}</p>
                </div>
                <div className="text-right shrink-0">
                  <p className="text-sm font-medium text-ink">{c.completed_lessons} / {c.total_lessons} lessons</p>
                  <div className="mt-1.5 h-1.5 w-32 overflow-hidden rounded-full bg-ivory-muted">
                    <div className="h-full bg-forest" style={{ width: `${(c.completed_lessons / Math.max(1, c.total_lessons)) * 100}%` }} />
                  </div>
                </div>
              </div>
              <p className="mt-3 text-[11px] text-ink-secondary"><strong>Practice note:</strong> {c.safety_notice}</p>

              <div className="mt-4 divide-y divide-line">
                {c.lessons.map((l) => (
                  <div key={l.id} className="py-4">
                    <div className="flex items-start justify-between gap-3">
                      <button
                        type="button"
                        onClick={() => toggleLesson(l.id, l.completed)}
                        className="flex items-start gap-3 text-left"
                      >
                        {l.completed ? (
                          <CheckCircle2 className="mt-0.5 h-5 w-5 shrink-0 text-status-success" />
                        ) : (
                          <Circle className="mt-0.5 h-5 w-5 shrink-0 text-line" />
                        )}
                        <div>
                          <p className="font-medium text-ink">
                            Day {l.day_number}: {l.asana_name}{' '}
                            {l.sanskrit_name && <span className="font-normal italic text-ink-secondary">({l.sanskrit_name})</span>}
                          </p>
                          <p className="text-xs text-ink-secondary">{l.duration_minutes} min · {l.difficulty}</p>
                        </div>
                      </button>
                    </div>
                    <div className="mt-2.5 pl-8 space-y-1.5 text-xs text-ink-secondary">
                      {l.instructions.map((st, idx) => <p key={idx}>{idx + 1}. {st}</p>)}
                      <p className="pt-1 text-forest"><strong>Precaution:</strong> {l.safety_precautions}</p>
                      <p className="text-status-warning"><strong>Contraindications:</strong> {l.contraindications}</p>
                    </div>
                  </div>
                ))}
              </div>
            </div>
          ))}
        </div>
      </section>

      {/* Workout History */}
      {logs.length > 0 && (
        <section className="surface-card p-6">
          <h2 className="font-serif text-xl text-ink">Recent Workout History</h2>
          <ul className="mt-3 divide-y divide-line text-sm">
            {logs.slice(0, 6).map((l) => (
              <li key={l.id} className="flex items-center justify-between py-2.5">
                <span className="text-ink">{l.session_title}</span>
                <span className="text-xs text-ink-secondary">{l.duration_minutes} min · {formatIndianDate(l.logged_at)}</span>
              </li>
            ))}
          </ul>
        </section>
      )}
    </div>
  );
}
