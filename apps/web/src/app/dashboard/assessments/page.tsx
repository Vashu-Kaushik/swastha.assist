'use client';

import React, { useCallback, useEffect, useRef, useState } from 'react';
import { AlertCircle, CheckCircle2, ClipboardCheck, Loader2, Sparkles } from 'lucide-react';
import { apiFetch } from '@/lib/api';
import { formatIndianDate } from '@/lib/utils';

interface Question {
  key: string;
  prompt: string;
  input_type: string;
  options: { value?: string; label?: string; min?: number; max?: number; step?: number; unit?: string }[];
  required: boolean;
}

interface QuestionnaireItem {
  id: string;
  slug: string;
  title: string;
  category: string;
  description: string;
  instrument_type: string;
  disclaimer: string;
  version_number: number;
  questions: Question[];
  draft_answers: Record<string, string | number>;
  history: {
    response_id: string;
    submitted_at: string;
    score: number;
    max_score: number;
    band_label: string;
    scoring_explanation: string;
    recommendations: string[];
  }[];
}

export default function AssessmentsPage() {
  const [questionnaires, setQuestionnaires] = useState<QuestionnaireItem[]>([]);
  const [selectedSlug, setSelectedSlug] = useState<string>('healthy-sleep');
  const [answers, setAnswers] = useState<Record<string, string | number>>({});
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const resultRef = useRef<HTMLDivElement | null>(null);
  const [latestResult, setLatestResult] = useState<{
    score: number;
    max_score: number;
    band_label: string;
    scoring_explanation: string;
    recommendations: string[];
    ai_guidance?: string | null;
  } | null>(null);

  const load = useCallback(async (keepAnswers = false) => {
    const data = await apiFetch<QuestionnaireItem[]>('/assessments/questionnaires');
    setQuestionnaires(data);
    const active = data.find((q) => q.slug === selectedSlug) || data[0];
    if (active) {
      setSelectedSlug(active.slug);
      if (!keepAnswers) {
        setAnswers(active.draft_answers || {});
      }
    }
  }, [selectedSlug]);

  useEffect(() => {
    load().catch((err) => {
      setError(err instanceof Error ? err.message : 'Could not load assessments. Please sign in again.');
    });
  }, [load]);

  const active = questionnaires.find((q) => q.slug === selectedSlug) || null;

  const switchForm = (q: QuestionnaireItem) => {
    setSelectedSlug(q.slug);
    setAnswers(q.draft_answers || {});
    setLatestResult(null);
    setMessage('');
    setError('');
  };

  const handleSave = async (submit: boolean) => {
    if (!active) return;
    setError('');
    setMessage('');

    if (submit && Object.keys(answers).length === 0) {
      setError('Please answer at least a few questions before submitting your assessment.');
      return;
    }

    setSubmitting(true);
    try {
      const res = await apiFetch<{ status: string; result?: typeof latestResult }>(
        `/assessments/${active.slug}/save`,
        { method: 'POST', body: JSON.stringify({ answers, submit }) }
      );
      if (submit && res.result) {
        setLatestResult(res.result);
        setMessage('Assessment submitted! Review your transparent score and personalized guidance below.');
        await load(true);
        setTimeout(() => {
          resultRef.current?.scrollIntoView({ behavior: 'smooth', block: 'center' });
        }, 120);
      } else {
        setMessage('Draft saved. You can return and finish anytime.');
        await load(true);
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not submit assessment. Please try again.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="space-y-7">
      <div className="border-b border-line pb-5">
        <p className="text-xs font-semibold uppercase tracking-wider text-forest">Health Worksheets</p>
        <h1 className="mt-1 font-serif text-3xl font-semibold text-ink">Self-Assessments</h1>
        <p className="mt-1 text-sm text-ink-secondary">
          Versioned wellness worksheets preserving and upgrading the original Healthy Sleep Form and Sanitation &amp; Hygiene Form.
        </p>
      </div>

      <div className="flex flex-wrap gap-2">
        {questionnaires.map((q) => (
          <button
            key={q.slug}
            type="button"
            onClick={() => switchForm(q)}
            className={`inline-flex items-center gap-2 rounded-md border px-4 py-2 text-sm font-medium ${
              selectedSlug === q.slug ? 'border-forest bg-forest text-white' : 'border-line bg-white text-ink hover:bg-ivory-muted'
            }`}
          >
            <ClipboardCheck className="h-4 w-4" />
            {q.title}
          </button>
        ))}
      </div>

      {message && (
        <div className="rounded-md border border-status-success/30 bg-sage-light px-4 py-2.5 text-xs font-medium text-forest">
          {message}
        </div>
      )}

      {error && (
        <div className="flex items-start gap-2 rounded-md border border-status-error/30 bg-red-50 px-4 py-2.5 text-xs font-medium text-status-error">
          <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
          <span>{error}</span>
        </div>
      )}

      {active && (
        <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
          <div className="surface-card space-y-6 p-6 lg:col-span-8">
            <div className="border-b border-line pb-4">
              <span className="text-[11px] font-semibold uppercase tracking-wider text-terracotta">
                Custom Wellness Worksheet · v{active.version_number}
              </span>
              <h2 className="mt-1 font-serif text-2xl text-ink">{active.title}</h2>
              <p className="mt-1 text-sm text-ink-secondary">{active.description}</p>
              <p className="mt-2 text-xs text-ink-secondary italic">{active.disclaimer}</p>
            </div>

            <div className="space-y-5">
              {active.questions.map((qq, idx) => (
                <div key={qq.key} className="space-y-2">
                  <label className="block text-sm font-medium text-ink">
                    {idx + 1}. {qq.prompt}
                  </label>

                  {qq.input_type === 'time' && (
                    <input
                      type="time"
                      value={String(answers[qq.key] || '')}
                      onChange={(e) => setAnswers({ ...answers, [qq.key]: e.target.value })}
                      className="input-field max-w-xs"
                    />
                  )}

                  {qq.input_type === 'number' && (
                    <div className="flex items-center gap-2 max-w-xs">
                      <input
                        type="number"
                        min={qq.options[0]?.min}
                        max={qq.options[0]?.max}
                        step={qq.options[0]?.step || 0.5}
                        value={answers[qq.key] ?? ''}
                        onChange={(e) => setAnswers({ ...answers, [qq.key]: Number(e.target.value) })}
                        className="input-field"
                      />
                      {qq.options[0]?.unit && <span className="text-xs text-ink-secondary">{qq.options[0].unit}</span>}
                    </div>
                  )}

                  {qq.input_type === 'scale' && (
                    <div className="flex gap-2">
                      {[1, 2, 3, 4, 5].map((n) => (
                        <button
                          key={n}
                          type="button"
                          onClick={() => setAnswers({ ...answers, [qq.key]: n })}
                          className={`h-10 w-10 rounded-md border text-sm font-medium ${
                            Number(answers[qq.key]) === n ? 'border-forest bg-forest text-white' : 'border-line bg-white text-ink'
                          }`}
                        >
                          {n}
                        </button>
                      ))}
                    </div>
                  )}

                  {qq.input_type === 'choice' && (
                    <div className="grid grid-cols-1 gap-2 sm:grid-cols-2">
                      {qq.options.map((opt) => (
                        <button
                          key={opt.value}
                          type="button"
                          onClick={() => setAnswers({ ...answers, [qq.key]: opt.value || '' })}
                          className={`rounded-md border px-3.5 py-2.5 text-left text-xs font-medium ${
                            answers[qq.key] === opt.value
                              ? 'border-forest bg-forest-light text-forest'
                              : 'border-line bg-ivory/40 text-ink hover:bg-white'
                          }`}
                        >
                          {opt.label}
                        </button>
                      ))}
                    </div>
                  )}
                </div>
              ))}
            </div>

            <div className="flex flex-wrap items-center gap-3 border-t border-line pt-5">
              <button type="button" disabled={submitting} onClick={() => handleSave(false)} className="btn-secondary">
                Save Draft
              </button>
              <button type="button" disabled={submitting} onClick={() => handleSave(true)} className="btn-primary">
                {submitting ? (
                  <>
                    <Loader2 className="h-4 w-4 animate-spin" /> Scoring Assessment...
                  </>
                ) : (
                  'Submit Assessment'
                )}
              </button>
              {Object.keys(answers).length > 0 && (
                <button
                  type="button"
                  disabled={submitting}
                  onClick={() => {
                    setAnswers({});
                    setLatestResult(null);
                    setMessage('');
                    setError('');
                  }}
                  className="text-xs font-medium text-ink-secondary hover:text-ink underline ml-auto"
                >
                  Clear form
                </button>
              )}
            </div>
          </div>

          <div ref={resultRef} className="space-y-5 lg:col-span-4">
            {latestResult && (
              <section className="surface-card border-2 border-forest bg-sage-light/40 p-6">
                <div className="flex items-center gap-2 text-status-success">
                  <CheckCircle2 className="h-5 w-5" />
                  <h3 className="font-serif text-xl font-semibold text-ink">Your Assessment Result</h3>
                </div>
                <p className="mt-3 font-serif text-4xl font-semibold text-forest">
                  {latestResult.score} <span className="text-base font-normal text-ink-secondary">/ {latestResult.max_score}</span>
                </p>
                <div className="mt-2 h-2 w-full overflow-hidden rounded-full bg-white">
                  <div
                    className="h-full rounded-full bg-forest transition-all duration-500"
                    style={{ width: `${Math.min(100, Math.round((latestResult.score / (latestResult.max_score || 100)) * 100))}%` }}
                  />
                </div>
                <p className="mt-2 text-sm font-semibold text-ink">{latestResult.band_label}</p>
                <p className="mt-2 text-[11px] leading-relaxed text-ink-secondary">{latestResult.scoring_explanation}</p>
                <ul className="mt-4 space-y-2 border-t border-line pt-3 text-xs leading-relaxed text-ink">
                  {latestResult.recommendations.map((rec, i) => <li key={i}>• {rec}</li>)}
                </ul>
                {latestResult.ai_guidance && (
                  <div className="mt-4 rounded-md border border-forest/20 bg-white p-3.5 text-xs leading-relaxed text-ink">
                    <p className="mb-1 inline-flex items-center gap-1.5 font-semibold text-forest">
                      <Sparkles className="h-3.5 w-3.5" /> Personalized Swastha AI Tips
                    </p>
                    <p className="whitespace-pre-line text-ink-secondary">{latestResult.ai_guidance}</p>
                  </div>
                )}
              </section>
            )}

            <section className="surface-card p-6">
              <h3 className="font-serif text-xl text-ink">Submission History</h3>
              {active.history.length === 0 ? (
                <p className="mt-2 text-xs text-ink-secondary">No previous submissions yet.</p>
              ) : (
                <ul className="mt-3 divide-y divide-line text-xs">
                  {active.history.map((h) => (
                    <li key={h.response_id} className="py-3">
                      <div className="flex items-center justify-between">
                        <span className="font-medium text-ink">{h.score} / {h.max_score}</span>
                        <span className="text-ink-secondary">{formatIndianDate(h.submitted_at)}</span>
                      </div>
                      <p className="mt-0.5 text-forest">{h.band_label}</p>
                    </li>
                  ))}
                </ul>
              )}
            </section>
          </div>
        </div>
      )}
    </div>
  );
}
