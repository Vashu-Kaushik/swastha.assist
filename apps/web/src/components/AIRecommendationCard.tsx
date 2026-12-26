'use client';

import React, { useCallback, useEffect, useState } from 'react';
import { Loader2, RefreshCw, Sparkles } from 'lucide-react';
import { apiFetch } from '@/lib/api';

export type AIDomain =
  | 'dashboard'
  | 'routine'
  | 'nutrition'
  | 'fitness'
  | 'mental_wellness'
  | 'health_card';

interface RecommendationResponse {
  domain: AIDomain;
  provider_used: string;
  title: string;
  summary: string;
  recommendations: string[];
  budget_estimate?: {
    tier_label: string;
    monthly_inr: number;
    weekly_inr: number;
    daily_inr: number;
  } | null;
  safety_note: string;
}

interface AIRecommendationCardProps {
  domain: AIDomain;
  heading?: string;
  className?: string;
  autoLoad?: boolean;
}

/**
 * Reusable Gemini-powered personalized recommendation card mounted across
 * Dashboard, Routine, Nutrition, Fitness & Yoga, Mental Wellness, and Health Card.
 * Gracefully shows transparent rule-based fallback when Gemini is unavailable.
 */
export function AIRecommendationCard({
  domain,
  heading,
  className = '',
  autoLoad = true,
}: AIRecommendationCardProps) {
  const [data, setData] = useState<RecommendationResponse | null>(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  const fetchRecs = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const res = await apiFetch<RecommendationResponse>('/ai/recommendations', {
        method: 'POST',
        body: JSON.stringify({ domain }),
      });
      setData(res);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to generate recommendations right now.');
    } finally {
      setLoading(false);
    }
  }, [domain]);

  useEffect(() => {
    if (autoLoad) {
      fetchRecs();
    }
  }, [autoLoad, fetchRecs]);

  const isLiveGemini = Boolean(data?.provider_used?.startsWith('gemini'));

  return (
    <section
      className={`surface-card border-l-4 border-l-forest bg-sage-light/30 p-5 sm:p-6 ${className}`}
    >
      <div className="flex flex-wrap items-start justify-between gap-3">
        <div>
          <p className="inline-flex items-center gap-1.5 text-[11px] font-bold uppercase tracking-wider text-forest">
            <Sparkles className="h-3.5 w-3.5 text-terracotta" />
            {heading || 'Swastha AI Personalized Guidance'}
          </p>
          {data?.title && (
            <h3 className="mt-1 font-serif text-xl font-semibold text-ink">{data.title}</h3>
          )}
        </div>

        <div className="flex items-center gap-2">
          {data && (
            <span className="rounded border border-line bg-white px-2 py-0.5 text-[10px] font-semibold text-ink-secondary">
              {isLiveGemini ? 'Gemini Live' : 'Rule-Based Engine'}
            </span>
          )}
          <button
            type="button"
            onClick={fetchRecs}
            disabled={loading}
            className="btn-secondary whitespace-nowrap px-3 py-1.5 text-xs"
            aria-label="Refresh AI recommendations"
          >
            {loading ? <Loader2 className="h-3.5 w-3.5 animate-spin" /> : <RefreshCw className="h-3.5 w-3.5" />}
            {data ? 'Refresh' : 'Generate'}
          </button>
        </div>
      </div>

      {error && (
        <p className="mt-3 rounded bg-red-50 px-3 py-2 text-xs text-status-error">{error}</p>
      )}

      {loading && !data && (
        <div className="mt-3 flex items-center gap-2 text-xs text-ink-secondary">
          <Loader2 className="h-3.5 w-3.5 animate-spin text-forest" />
          Analyzing your profile, preferences, and recent wellness records...
        </div>
      )}

      {data && (
        <div className="mt-3 space-y-3">
          <p className="text-sm leading-relaxed text-ink">{data.summary}</p>

          {data.budget_estimate && (
            <div className="flex flex-wrap gap-2 text-xs">
              <span className="rounded border border-line bg-white px-2.5 py-1 font-semibold text-forest">
                Monthly Budget Target: ₹{data.budget_estimate.monthly_inr.toLocaleString('en-IN')}
              </span>
              <span className="rounded border border-line bg-white px-2.5 py-1 text-ink-secondary">
                ~₹{data.budget_estimate.weekly_inr.toLocaleString('en-IN')} / week
              </span>
              <span className="rounded border border-line bg-white px-2.5 py-1 text-ink-secondary">
                ~₹{data.budget_estimate.daily_inr.toLocaleString('en-IN')} / day
              </span>
            </div>
          )}

          {data.recommendations.length > 0 && (
            <ul className="space-y-1.5 text-xs leading-relaxed text-ink sm:text-sm">
              {data.recommendations.map((rec, i) => (
                <li key={i} className="flex items-start gap-2">
                  <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-terracotta" />
                  <span>{rec}</span>
                </li>
              ))}
            </ul>
          )}

          <p className="border-t border-line/80 pt-2.5 text-[11px] text-ink-secondary italic">
            {data.safety_note}
          </p>
        </div>
      )}
    </section>
  );
}
