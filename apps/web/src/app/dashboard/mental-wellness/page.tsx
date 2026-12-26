'use client';

import React, { useCallback, useEffect, useState } from 'react';
import Link from 'next/link';
import { PhoneCall, ShieldAlert, Wind } from 'lucide-react';
import { apiFetch } from '@/lib/api';
import { formatIndianDate } from '@/lib/utils';
import { AIRecommendationCard } from '@/components/AIRecommendationCard';

interface Practice {
  id: string;
  title: string;
  type: string;
  traditional: boolean;
  duration_minutes: number;
  description: string;
  steps: string[];
  audio_note: string;
}

interface CrisisLine {
  name: string;
  phone: string;
  note: string;
}

interface MoodEntry {
  id: string;
  mood_label: string;
  mood_score: number;
  energy_level: number;
  stress_level: number;
  notes: string | null;
  logged_at: string;
}

const MOOD_OPTIONS = [
  { label: 'Refreshed', score: 5 },
  { label: 'Calm', score: 4 },
  { label: 'Steady', score: 3 },
  { label: 'Tired', score: 2 },
  { label: 'Overwhelmed', score: 1 },
];

export default function MentalWellnessPage() {
  const [practices, setPractices] = useState<Practice[]>([]);
  const [helplines, setHelplines] = useState<CrisisLine[]>([]);
  const [logs, setLogs] = useState<MoodEntry[]>([]);
  const [showTraditional, setShowTraditional] = useState(true);
  const [mood, setMood] = useState({ label: 'Calm', score: 4, energy: 3, stress: 2, notes: '' });
  const [crisisAlert, setCrisisAlert] = useState(false);
  const [breathPhase, setBreathPhase] = useState<'Idle' | 'Inhale' | 'Hold' | 'Exhale' | 'Rest'>('Idle');
  const [breathRunning, setBreathRunning] = useState(false);

  const load = useCallback(async () => {
    const [p, m] = await Promise.all([
      apiFetch<{ practices: Practice[]; crisis_resources: CrisisLine[] }>('/mental-wellness/practices'),
      apiFetch<{ mood_logs: MoodEntry[] }>('/mental-wellness/mood-logs'),
    ]);
    setPractices(p.practices);
    setHelplines(p.crisis_resources);
    setLogs(m.mood_logs);
  }, []);

  useEffect(() => {
    load().catch(() => {});
  }, [load]);

  useEffect(() => {
    if (!breathRunning) {
      setBreathPhase('Idle');
      return;
    }
    const phases: ('Inhale' | 'Hold' | 'Exhale' | 'Rest')[] = ['Inhale', 'Hold', 'Exhale', 'Rest'];
    let i = 0;
    setBreathPhase(phases[0]);
    const interval = setInterval(() => {
      i = (i + 1) % phases.length;
      setBreathPhase(phases[i]);
    }, 4000);
    return () => clearInterval(interval);
  }, [breathRunning]);

  const submitMood = async (e: React.FormEvent) => {
    e.preventDefault();
    const res = await apiFetch<{ distress_escalation: boolean }>('/mental-wellness/mood-logs', {
      method: 'POST',
      body: JSON.stringify({
        mood_label: mood.label,
        mood_score: mood.score,
        energy_level: mood.energy,
        stress_level: mood.stress,
        notes: mood.notes || undefined,
      }),
    });
    if (res.distress_escalation) setCrisisAlert(true);
    setMood({ ...mood, notes: '' });
    load();
  };

  const logPractice = async (p: Practice) => {
    await apiFetch('/mental-wellness/meditation-sessions', {
      method: 'POST',
      body: JSON.stringify({ practice_name: p.title, practice_type: p.type, duration_minutes: p.duration_minutes }),
    });
    load();
  };

  const visiblePractices = showTraditional ? practices : practices.filter((p) => !p.traditional);

  return (
    <div className="space-y-8">
      {/* AI Calm & Stress Coaching */}
      <AIRecommendationCard domain="mental_wellness" heading="Swastha AI · Mindful Guidance" />

      <div className="border-b border-line pb-5">
        <p className="text-xs font-semibold uppercase tracking-wider text-forest">Module 04 · Calm &amp; Support</p>
        <h1 className="mt-1 font-serif text-3xl font-semibold text-ink">Mental Wellness</h1>
        <p className="mt-1 text-sm text-ink-secondary">
          Strictly private check-ins, breathing exercises, and optional traditional contemplative practices.
          Entries are never shared automatically with family members.
        </p>
      </div>

      {crisisAlert && (
        <div role="alert" className="rounded-lg border border-status-error/40 bg-red-50 p-5 text-sm text-ink">
          <div className="flex items-center gap-2 font-semibold text-status-error">
            <ShieldAlert className="h-5 w-5" /> Immediate support is available
          </div>
          <p className="mt-1.5 text-xs leading-relaxed">
            If you are feeling overwhelmed or thinking about harming yourself, please reach out to a trusted person or call a free, confidential 24×7 support line right now:
          </p>
          <div className="mt-3 grid grid-cols-1 gap-2 sm:grid-cols-3">
            {helplines.map((h) => (
              <div key={h.name} className="rounded border border-status-error/20 bg-white p-3 text-xs">
                <p className="font-semibold text-ink">{h.name}</p>
                <p className="mt-0.5 font-mono text-status-error">{h.phone}</p>
                <p className="mt-0.5 text-ink-secondary">{h.note}</p>
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        {/* Daily Check-in */}
        <form onSubmit={submitMood} className="surface-card space-y-5 p-6 lg:col-span-6">
          <h2 className="font-serif text-xl text-ink">Daily Check-In</h2>
          <div className="flex flex-wrap gap-2">
            {MOOD_OPTIONS.map((opt) => (
              <button
                key={opt.label}
                type="button"
                onClick={() => setMood({ ...mood, label: opt.label, score: opt.score })}
                className={`rounded-md border px-3.5 py-2 text-xs font-medium ${
                  mood.label === opt.label ? 'border-forest bg-forest text-white' : 'border-line bg-white text-ink'
                }`}
              >
                {opt.label}
              </button>
            ))}
          </div>

          <div className="grid grid-cols-2 gap-4 text-xs">
            <label>
              <span className="font-medium text-ink">Energy level ({mood.energy}/5)</span>
              <input type="range" min={1} max={5} value={mood.energy} onChange={(e) => setMood({ ...mood, energy: Number(e.target.value) })} className="mt-2 w-full accent-forest" />
            </label>
            <label>
              <span className="font-medium text-ink">Perceived stress ({mood.stress}/5)</span>
              <input type="range" min={1} max={5} value={mood.stress} onChange={(e) => setMood({ ...mood, stress: Number(e.target.value) })} className="mt-2 w-full accent-terracotta" />
            </label>
          </div>

          <div>
            <label htmlFor="mood-notes" className="label-text">Private reflection note (optional)</label>
            <textarea
              id="mood-notes"
              rows={3}
              value={mood.notes}
              onChange={(e) => setMood({ ...mood, notes: e.target.value })}
              className="input-field"
              placeholder="What shaped your mood or energy today?"
            />
          </div>

          <button type="submit" className="btn-primary w-full">Save Check-In</button>
        </form>

        {/* Live Box Breathing Timer */}
        <section className="surface-card flex flex-col items-center justify-center p-8 text-center lg:col-span-6">
          <Wind className="h-6 w-6 text-forest" />
          <h2 className="mt-2 font-serif text-xl text-ink">4–4–4–4 Breathing Pacer</h2>
          <p className="mt-1 max-w-sm text-xs text-ink-secondary">
            Follow the gentle 4-second rhythm below. Stop anytime if you feel lightheaded.
          </p>
          <div
            className={`mt-6 flex h-36 w-36 items-center justify-center rounded-full border-2 border-forest bg-sage-light transition-transform duration-1000 ${
              breathPhase === 'Inhale' || breathPhase === 'Hold' ? 'scale-110' : 'scale-95'
            }`}
          >
            <span className="font-serif text-xl text-forest">{breathPhase}</span>
          </div>
          <button
            type="button"
            onClick={() => setBreathRunning((v) => !v)}
            className="btn-secondary mt-7"
          >
            {breathRunning ? 'Stop Breathing Timer' : 'Start Guided Breathing'}
          </button>
        </section>
      </div>

      {/* Guided Practices & Optional Traditional Content */}
      <section id="practices" className="space-y-4">
        <div className="flex flex-wrap items-center justify-between gap-3">
          <div>
            <h2 className="font-serif text-2xl font-semibold text-ink">Guided Text Practices</h2>
            <p className="text-xs text-ink-secondary">No fake audio playback — all sessions below are honest guided text practices.</p>
          </div>
          <label className="flex items-center gap-2 text-xs text-ink">
            <input type="checkbox" checked={showTraditional} onChange={(e) => setShowTraditional(e.target.checked)} />
            Include optional traditional practices (pranayama, mudras, mantras)
          </label>
        </div>

        <div className="grid grid-cols-1 gap-4 md:grid-cols-2">
          {visiblePractices.map((p) => (
            <div key={p.id} className="surface-card p-5">
              <div className="flex items-center justify-between">
                <span className="text-xs font-medium capitalize text-terracotta">
                  {p.type.replace(/_/g, ' ')} {p.traditional ? '· Optional traditional' : ''}
                </span>
                <span className="text-xs text-ink-secondary">{p.duration_minutes} min</span>
              </div>
              <h3 className="mt-1 font-serif text-lg text-ink">{p.title}</h3>
              <p className="mt-1 text-xs text-ink-secondary">{p.description}</p>
              <ol className="mt-3 space-y-1 text-xs text-ink">
                {p.steps.map((s, idx) => <li key={idx}>{idx + 1}. {s}</li>)}
              </ol>
              <button type="button" onClick={() => logPractice(p)} className="btn-secondary mt-4 py-1.5 px-3 text-xs">
                Log Completed Session
              </button>
            </div>
          ))}
        </div>
      </section>

      {/* Recent Check-Ins & Always-Available Helpline Strip */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <section className="surface-card p-6 lg:col-span-7">
          <h2 className="font-serif text-xl text-ink">Recent Check-Ins</h2>
          {logs.length === 0 ? (
            <p className="mt-3 text-sm text-ink-secondary">No mood check-ins recorded yet.</p>
          ) : (
            <ul className="mt-3 divide-y divide-line text-sm">
              {logs.slice(0, 6).map((l) => (
                <li key={l.id} className="py-3">
                  <div className="flex items-center justify-between">
                    <span className="font-medium text-ink">{l.mood_label} ({l.mood_score}/5)</span>
                    <span className="text-xs text-ink-secondary">{formatIndianDate(l.logged_at)}</span>
                  </div>
                  <p className="mt-0.5 text-xs text-ink-secondary">Energy {l.energy_level}/5 · Stress {l.stress_level}/5 {l.notes ? `· ${l.notes}` : ''}</p>
                </li>
              ))}
            </ul>
          )}
        </section>

        <section className="surface-card p-6 lg:col-span-5 bg-sage-light/40">
          <h2 className="flex items-center gap-2 font-serif text-xl text-ink">
            <PhoneCall className="h-4 w-4 text-forest" /> India Crisis &amp; Support Lines
          </h2>
          <p className="mt-1 text-xs text-ink-secondary">Not a substitute for emergency care. Free, confidential support:</p>
          <ul className="mt-4 space-y-2.5 text-xs">
            {helplines.map((h) => (
              <li key={h.name} className="rounded border border-line bg-white p-3">
                <p className="font-medium text-ink">{h.name}</p>
                <p className="font-mono text-forest mt-0.5">{h.phone}</p>
                <p className="text-ink-secondary mt-0.5">{h.note}</p>
              </li>
            ))}
          </ul>
          <div className="mt-4 rounded border border-line bg-white p-3 text-xs">
            <p className="font-semibold text-terracotta">Classical Perspective · Achara Rasayana (Ci1.4#30–35)</p>
            <p className="mt-1 text-ink-secondary">
              Calm speech, compassion, steady sleep, and balanced senses are framed traditionally as everyday mental renewal.
            </p>
            <Link href="/dashboard/charaka?tab=rasayana" className="mt-1.5 inline-block font-semibold text-forest underline">
              Explore Behavioral Rasayana →
            </Link>
          </div>
        </section>
      </div>
    </div>
  );
}
