'use client';

import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import { apiFetch } from '@/lib/api';

interface GunaGuide {
  disclaimer: string;
  classifications: {
    name: string;
    sanskrit: string;
    traditional_meaning: string;
    examples: string[];
    modern_note: string;
  }[];
}

interface CurrentSeason {
  sanskrit: string;
  name: string;
  month_label: string;
  dosha_note: string;
  citation: string;
  favor: string[];
}

interface ArticleItem {
  id: string;
  title: string;
  category: string;
  summary: string;
  body_markdown: string;
  sources: { organization: string; title: string }[];
}

const NATURAL_LIVING_CHALLENGES = [
  { id: 'warm-water', title: 'Warm water before morning chai', note: 'Hydrate calmly within 15 minutes of waking.' },
  { id: 'seasonal-fruit', title: 'One whole fresh seasonal fruit', note: 'Mid-morning snack instead of packaged biscuits.' },
  { id: 'sunlight-20', title: '15–20 min natural morning sunlight', note: 'Helps align your daily sleep-wake rhythm.' },
  { id: 'half-plate-veg', title: 'Half your lunch plate with greens & salad', note: 'Simple visual balance without strict counting.' },
  { id: 'early-dinner', title: 'Light dinner finished 2–3 hrs before bed', note: 'Supports comfortable digestion and deeper rest.' },
  { id: 'mindful-bite', title: 'One screen-free unhurried meal', note: 'Put phones aside to notice hunger and fullness.' },
  { id: 'herb-infusion', title: 'Caffeine-free herbal infusion after 5 PM', note: 'Try ginger, tulsi, or fennel instead of late tea/coffee.' },
];

export default function HealthyKitchenPage() {
  const [gunaGuide, setGunaGuide] = useState<GunaGuide | null>(null);
  const [articles, setArticles] = useState<ArticleItem[]>([]);
  const [currentSeason, setCurrentSeason] = useState<CurrentSeason | null>(null);
  const [completedChallenges, setCompletedChallenges] = useState<string[]>([]);

  useEffect(() => {
    try {
      const saved = localStorage.getItem('swastha_kitchen_challenges');
      if (saved) setCompletedChallenges(JSON.parse(saved));
    } catch {
      // ignore
    }
    Promise.all([
      apiFetch<GunaGuide>('/nutrition/traditional-guide'),
      apiFetch<ArticleItem[]>('/articles'),
      apiFetch<{ current_season: CurrentSeason }>('/charaka/seasons'),
    ]).then(([g, arts, ch]) => {
      setGunaGuide(g);
      setCurrentSeason(ch.current_season);
      setArticles(
        arts.filter((a) => ['healthy_kitchen', 'traditional_wellness', 'medicinal_plants', 'gardening'].includes(a.category))
      );
    }).catch(() => {});
  }, []);

  const toggleChallenge = (id: string) => {
    setCompletedChallenges((prev) => {
      const next = prev.includes(id) ? prev.filter((x) => x !== id) : [...prev, id];
      try {
        localStorage.setItem('swastha_kitchen_challenges', JSON.stringify(next));
      } catch {
        // ignore
      }
      return next;
    });
  };

  return (
    <div className="space-y-9">
      <div className="flex flex-col justify-between gap-4 border-b border-line pb-5 sm:flex-row sm:items-end">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-terracotta">Healthy Kitchen &amp; Traditional Wisdom</p>
          <h1 className="mt-1 font-serif text-3xl font-semibold text-ink">Elements of a Healthy Indian Kitchen</h1>
          <p className="mt-1 text-sm text-ink-secondary">
            Practical cooking habits, food safety, herbs and spices, seasonal eating, and the classical Satvik, Rajsik, and Tamsik perspective.
          </p>
        </div>
        <Link href="/dashboard/nutrition?tab=satvic" className="btn-primary shrink-0 whitespace-nowrap px-4 py-2 text-xs">
          Explore Satvic Recipes &amp; Add Yours →
        </Link>
      </div>

      {/* Editorial Photo Split (Refreshed Satvic-inspired daylight photography) */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <div className="overflow-hidden rounded-lg border border-line bg-white lg:col-span-7">
          <img
            src="/images/wellness-bowl.jpg"
            alt="Colorful homemade Indian whole-food lunch bowl with turmeric khichdi, fresh chutney, sprouted moong salad, and ginger-tulsi tea"
            className="h-full max-h-[360px] w-full object-cover"
          />
        </div>
        <div className="overflow-hidden rounded-lg border border-line bg-white lg:col-span-5">
          <img
            src="/images/morning-sunrise.jpg"
            alt="Peaceful morning wellness courtyard in golden sunlight with potted plants and woven mat"
            className="h-full max-h-[360px] w-full object-cover"
          />
        </div>
      </div>

      {/* Current Season (Charaka Samhita Ritucharya) */}
      {currentSeason && (
        <section className="surface-card border-l-4 border-l-forest p-6">
          <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-start">
            <div>
              <p className="text-[11px] font-bold uppercase tracking-wider text-forest">
                Charaka Samhita · Current Season ({currentSeason.citation})
              </p>
              <h2 className="mt-1 font-serif text-2xl text-ink">
                {currentSeason.sanskrit} <span className="text-base font-normal text-terracotta">({currentSeason.name})</span>
              </h2>
              <p className="mt-1 text-xs text-ink-secondary">{currentSeason.month_label} · {currentSeason.dosha_note}</p>
            </div>
            <div className="flex flex-wrap gap-2 shrink-0">
              <Link href="/dashboard/charaka?tab=food" className="btn-secondary whitespace-nowrap px-3 py-1.5 text-xs">
                Food-Pairing Checker
              </Link>
              <Link href="/dashboard/charaka?tab=seasons" className="btn-primary whitespace-nowrap px-3 py-1.5 text-xs">
                All 6 Seasons →
              </Link>
            </div>
          </div>
          <ul className="mt-3 grid grid-cols-1 gap-2 text-xs text-ink-secondary sm:grid-cols-3">
            {currentSeason.favor.map((f) => (
              <li key={f} className="rounded border border-line bg-sage-light/30 px-3 py-2">{f}</li>
            ))}
          </ul>
        </section>
      )}

      {/* 7-Day Natural Living Practice Checklist (Satvic Movement inspired) */}
      <section className="surface-card p-6 lg:p-8">
        <div className="flex flex-col justify-between gap-2 border-b border-line pb-4 sm:flex-row sm:items-end">
          <div>
            <p className="text-xs font-bold uppercase tracking-wider text-forest">Guided Daily Rhythm</p>
            <h2 className="mt-1 font-serif text-2xl font-semibold text-ink">7 Natural Living Practices</h2>
            <p className="mt-1 text-xs text-ink-secondary">
              Small, sustainable kitchen &amp; lifestyle habits inspired by traditional living — check off what you practiced today.
            </p>
          </div>
          <span className="text-sm font-semibold text-forest">
            {completedChallenges.length} / {NATURAL_LIVING_CHALLENGES.length} practiced
          </span>
        </div>
        <div className="mt-5 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
          {NATURAL_LIVING_CHALLENGES.map((ch) => {
            const done = completedChallenges.includes(ch.id);
            return (
              <button
                key={ch.id}
                type="button"
                onClick={() => toggleChallenge(ch.id)}
                className={`rounded-md border p-4 text-left transition-colors ${
                  done ? 'border-forest bg-forest-light' : 'border-line bg-ivory/50 hover:bg-white'
                }`}
              >
                <p className={`text-sm font-semibold ${done ? 'text-forest line-through' : 'text-ink'}`}>{ch.title}</p>
                <p className="mt-1 text-xs text-ink-secondary">{ch.note}</p>
              </button>
            );
          })}
        </div>
      </section>

      {/* Satvik / Rajsik / Tamsik Guide */}
      {gunaGuide && (
        <section id="gunas" className="space-y-5">
          <div>
            <h2 className="font-serif text-2xl font-semibold text-ink">Satvik, Rajsik &amp; Tamsik — Cultural Overview</h2>
            <p className="mt-2 rounded-md border border-line bg-sage-light/60 p-3.5 text-xs leading-relaxed text-ink">
              <strong>Important distinction:</strong> {gunaGuide.disclaimer}
            </p>
          </div>
          <div className="grid grid-cols-1 gap-5 md:grid-cols-3">
            {gunaGuide.classifications.map((c) => (
              <div key={c.name} className="surface-card flex flex-col p-6">
                <div className="flex items-baseline justify-between border-b border-line pb-3">
                  <h3 className="font-serif text-2xl text-ink">{c.name}</h3>
                  <span className="text-sm text-terracotta">{c.sanskrit}</span>
                </div>
                <p className="mt-3 text-xs leading-relaxed text-ink">{c.traditional_meaning}</p>
                <p className="mt-4 text-[11px] font-semibold uppercase tracking-wider text-ink-secondary">Common examples</p>
                <ul className="mt-1.5 space-y-1 text-xs text-ink-secondary flex-1">
                  {c.examples.map((ex) => <li key={ex}>• {ex}</li>)}
                </ul>
                <p className="mt-4 border-t border-line pt-3 text-[11px] leading-relaxed text-forest">
                  <strong>Modern nutrition note:</strong> {c.modern_note}
                </p>
              </div>
            ))}
          </div>
        </section>
      )}

      {/* Ayurvedic & Healthy Kitchen Library Articles */}
      <section id="ayurveda" className="space-y-4">
        <h2 className="font-serif text-2xl font-semibold text-ink">Kitchen Practices, Herbs &amp; Seasonal Rhythm</h2>
        <div className="grid grid-cols-1 gap-5 md:grid-cols-2">
          {articles.map((a) => (
            <article key={a.id} className="surface-card p-6">
              <div className="flex items-center justify-between text-xs">
                <span className="capitalize font-medium text-terracotta">{a.category.replace(/_/g, ' ')}</span>
                <span className="text-ink-secondary">Awaiting clinical review</span>
              </div>
              <h3 className="mt-2 font-serif text-xl text-ink">{a.title}</h3>
              <p className="mt-2 text-xs leading-relaxed text-ink-secondary whitespace-pre-line">
                {a.body_markdown.replace(/\*\*/g, '').replace(/\*/g, '')}
              </p>
              {a.sources[0] && (
                <p className="mt-4 border-t border-line pt-3 text-[11px] text-ink-secondary">
                  Reference: {a.sources[0].organization} — {a.sources[0].title}
                </p>
              )}
            </article>
          ))}
        </div>
      </section>
    </div>
  );
}
