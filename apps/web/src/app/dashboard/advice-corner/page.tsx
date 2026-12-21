'use client';

import React, { useEffect, useState } from 'react';
import { apiFetch } from '@/lib/api';

interface ArticleItem {
  id: string;
  title: string;
  audience: string;
  summary: string;
  body_markdown: string;
  sources: { organization: string; title: string }[];
}

const AUDIENCES = [
  { key: 'adolescent', label: 'Adolescents & Teens', photo: '/images/student-routine.jpg', note: 'Puberty, menstrual health, academic stress, sleep, nutrition & digital well-being.' },
  { key: 'adult', label: 'Adults & Professionals', photo: '/images/yoga-movement.jpg', note: 'Work-life balance, sedentary lifestyles, shift-work routines & preventive health.' },
  { key: 'senior', label: 'Senior Citizens', photo: '/images/senior-walk.jpg', note: 'Healthy ageing, gentle movement, fall prevention, medication organization & social well-being.' },
];

export default function AdviceCornerPage() {
  const [selected, setSelected] = useState<'adolescent' | 'adult' | 'senior'>('adolescent');
  const [articles, setArticles] = useState<ArticleItem[]>([]);

  useEffect(() => {
    apiFetch<ArticleItem[]>(`/articles?audience=${selected}`).then(setArticles).catch(() => {});
  }, [selected]);

  const currentMeta = AUDIENCES.find((a) => a.key === selected)!;

  return (
    <div className="space-y-7">
      <div className="border-b border-line pb-5">
        <p className="text-xs font-semibold uppercase tracking-wider text-terracotta">Age-Appropriate Guidance</p>
        <h1 className="mt-1 font-serif text-3xl font-semibold text-ink">Advice Corner</h1>
        <p className="mt-1 text-sm text-ink-secondary">
          Dedicated educational spaces tailored thoughtfully for adolescents, adults, and senior citizens — without making assumptions based solely on age.
        </p>
      </div>

      <div className="grid grid-cols-1 gap-4 md:grid-cols-3">
        {AUDIENCES.map((aud) => (
          <button
            key={aud.key}
            type="button"
            onClick={() => setSelected(aud.key as 'adolescent' | 'adult' | 'senior')}
            className={`overflow-hidden rounded-lg border text-left transition-colors ${
              selected === aud.key ? 'border-forest bg-white' : 'border-line bg-white/70 hover:bg-white'
            }`}
          >
            <img src={aud.photo} alt={aud.label} className="aspect-[16/9] w-full object-cover" />
            <div className="p-4">
              <p className="font-serif text-lg text-ink">{aud.label}</p>
              <p className="mt-1 text-xs text-ink-secondary">{aud.note}</p>
            </div>
          </button>
        ))}
      </div>

      <div className="space-y-5">
        <h2 className="font-serif text-2xl font-semibold text-ink">{currentMeta.label} Guidance</h2>
        {articles.map((a) => (
          <article key={a.id} className="surface-card p-6 lg:p-8">
            <div className="flex flex-wrap items-center justify-between gap-2 text-xs">
              <span className="font-medium text-forest capitalize">{a.audience} focus</span>
              <span className="rounded bg-terracotta-light px-2 py-0.5 text-status-warning">Awaiting Clinical Review</span>
            </div>
            <h3 className="mt-2 font-serif text-2xl text-ink">{a.title}</h3>
            <p className="mt-3 text-sm leading-7 text-ink-secondary whitespace-pre-line">{a.body_markdown.replace(/\*\*/g, '').replace(/\*/g, '')}</p>
            {a.sources[0] && (
              <p className="mt-5 border-t border-line pt-3 text-xs text-ink-secondary">
                Reference: {a.sources[0].organization} — {a.sources[0].title}
              </p>
            )}
          </article>
        ))}
      </div>
    </div>
  );
}
