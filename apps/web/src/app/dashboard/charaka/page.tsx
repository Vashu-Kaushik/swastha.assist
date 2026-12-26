'use client';

import React, { Suspense, useEffect, useState } from 'react';
import { useSearchParams } from 'next/navigation';
import Link from 'next/link';
import {
  AlertTriangle,
  BookOpen,
  Calendar,
  CheckCircle2,
  Compass,
  Leaf,
  Scale,
  ScrollText,
  Search,
  ShieldAlert,
  Sparkles,
  Sun,
  Utensils,
} from 'lucide-react';
import { apiFetch } from '@/lib/api';

type TabKey = 'seasons' | 'principles' | 'food' | 'daily' | 'rasayana' | 'scope';

interface Season {
  id: string;
  sanskrit: string;
  name: string;
  months: number[];
  month_label: string;
  phase: string;
  dosha_note: string;
  citation: string;
  favor: string[];
  limit: string[];
}

interface PairingMatch {
  id: string;
  display: string;
  type: string;
  citation: string;
  traditional_note: string;
  modern_note: string;
  severity: string;
}

interface PairingResult {
  item_a: string;
  item_b: string;
  flagged: boolean;
  matches: PairingMatch[];
  message?: string;
  disclaimer: string;
}

interface OverviewData {
  scope: {
    treatise: string;
    source_analyzed: string;
    volume_ii_status: string;
    licensing_note: string;
    health_disclaimer: string;
  };
  eight_sthanas: { code: string; name: string; chapters: number; focus: string }[];
  total_chapters_corrected: number;
  errata_corrected: { location: string; issue: string; fix: string }[];
  excluded_for_safety: { category: string; reason: string }[];
  current_season: Season;
}

interface PrinciplesData {
  disclaimer: string;
  doshas: { name: string; sanskrit: string; elements: string; citation: string; qualities: string[]; normal_role: string; imbalance_cues: string; lifestyle_balance: string }[];
  twenty_gunas_corrected: { pair: number; sanskrit_a: string; english_a: string; sanskrit_b: string; english_b: string }[];
  five_mahabhutas: { element: string; sense: string; qualities: string }[];
  six_rasas: { rasa: string; english: string; elements: string; pacifies: string[]; aggravates: string[]; everyday_examples: string; moderation_note: string }[];
  four_agni_types: { type: string; dosha_link: string; description: string; citation: string }[];
  seven_dhatus: { order: number; name: string; english: string; note: string }[];
  life_stages: { stage: string; age_span: string; dosha: string; focus: string; citation: string }[];
  land_climates: { name: string; climate: string; note: string }[];
}

interface SeasonsData {
  disclaimer: string;
  current_season: Season;
  seasons: Season[];
  citation: string;
}

interface DailyLivingData {
  disclaimer: string;
  dinacharya: { id: string; time_slot: string; practice: string; citation: string; summary: string; modern_note: string }[];
  exercise_guidelines: { citation: string; benefits: string[]; good_dose_signals: string[]; overexertion_warning: string[]; take_it_easy_when: string[] };
  thirteen_natural_urges: { urge: string; citation: string; note: string; safe_tip: string }[];
  gradual_habit_change: { title: string; citation: string; summary: string; steps: { phase: string; fraction: string; action: string }[] };
  mental_reflection_qualities: { title: string; citation: string; disclaimer: string; qualities: { name: string; meaning: string; prompt: string }[] };
}

interface NutritionWisdomData {
  disclaimer: string;
  nine_rules_of_eating: { order: number; rule: string; reason: string; citation: string }[];
  eight_diet_variables: { sanskrit: string; english: string; meaning: string }[];
  stomach_third_rule: { citation: string; solid_pct: number; liquid_pct: number; space_pct: number; description: string };
  classical_food_taxonomy: { group: string; item: string; rasa: string; virya: string; note: string }[];
  agrya_staples: { category: string; traditional_best: string; citation: string }[];
  viruddha_ahara_pairs: PairingMatch[];
  eighteen_antagonism_categories: string[];
  anupana_principles: { context: string; traditional_afterdrink: string; citation: string }[];
}

interface RasayanaData {
  disclaimer: string;
  achara_rasayana: { pillar: string; practice: string; citation: string }[];
  medhya_rasayanas: { name: string; traditional_role: string; safety_note: string }[];
  mahakashaya_groups: { group: string; theme: string; citation: string; categories: string[] }[];
  mahakashaya_note: string;
  culinary_yavagu_gruels: { name: string; inspiration: string; note: string }[];
  supervised_therapies: { name: string; citation: string; summary: string; safety: string }[];
  ten_admin_times_summary: { code: number; timing: string; citation: string }[];
}

const VALID_TABS: TabKey[] = ['seasons', 'principles', 'food', 'daily', 'rasayana', 'scope'];

function CharakaHubContent() {
  const searchParams = useSearchParams();
  const [tab, setTab] = useState<TabKey>('seasons');
  const [overview, setOverview] = useState<OverviewData | null>(null);
  const [principles, setPrinciples] = useState<PrinciplesData | null>(null);
  const [seasonsData, setSeasonsData] = useState<SeasonsData | null>(null);
  const [daily, setDaily] = useState<DailyLivingData | null>(null);
  const [food, setFood] = useState<NutritionWisdomData | null>(null);
  const [rasayana, setRasayana] = useState<RasayanaData | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  // Food pairing checker state
  const [itemA, setItemA] = useState('Milk');
  const [itemB, setItemB] = useState('Sour fruit');
  const [pairingResult, setPairingResult] = useState<PairingResult | null>(null);
  const [checkingPair, setCheckingPair] = useState(false);

  // Classical food taxonomy filter
  const [foodGroupFilter, setFoodGroupFilter] = useState('All');

  // Quarter-step habit tracker state (local non-sensitive UI preference)
  const [activeHabit, setActiveHabit] = useState('Sleep 30 minutes earlier');
  const [habitStep, setHabitStep] = useState(0);

  useEffect(() => {
    const t = searchParams.get('tab') as TabKey | null;
    if (t && VALID_TABS.includes(t)) {
      setTab(t);
    }
  }, [searchParams]);

  useEffect(() => {
    try {
      const saved = localStorage.getItem('swastha_charaka_quarter_step');
      if (saved) {
        const parsed = JSON.parse(saved);
        if (typeof parsed.habit === 'string') setActiveHabit(parsed.habit);
        if (typeof parsed.step === 'number') setHabitStep(parsed.step);
      }
    } catch {
      // ignore storage errors
    }
    Promise.all([
      apiFetch<OverviewData>('/charaka/overview'),
      apiFetch<PrinciplesData>('/charaka/principles'),
      apiFetch<SeasonsData>('/charaka/seasons'),
      apiFetch<DailyLivingData>('/charaka/daily-living'),
      apiFetch<NutritionWisdomData>('/charaka/nutrition-wisdom'),
      apiFetch<RasayanaData>('/charaka/rasayana-and-herbs'),
    ])
      .then(([ov, pr, se, dl, fd, rs]) => {
        setOverview(ov);
        setPrinciples(pr);
        setSeasonsData(se);
        setDaily(dl);
        setFood(fd);
        setRasayana(rs);
      })
      .catch(() => setError('Could not load Charaka Samhita reference data right now.'))
      .finally(() => setLoading(false));
  }, []);

  const persistHabit = (habit: string, step: number) => {
    setActiveHabit(habit);
    setHabitStep(step);
    try {
      localStorage.setItem('swastha_charaka_quarter_step', JSON.stringify({ habit, step }));
    } catch {
      // ignore
    }
  };

  const runPairingCheck = async (a = itemA, b = itemB) => {
    if (a.trim().length < 2 || b.trim().length < 2) return;
    setCheckingPair(true);
    try {
      const res = await apiFetch<PairingResult>(
        `/charaka/check-food-pairing?item_a=${encodeURIComponent(a)}&item_b=${encodeURIComponent(b)}`
      );
      setPairingResult(res);
    } finally {
      setCheckingPair(false);
    }
  };

  if (loading) {
    return <div className="surface-card p-8 text-sm text-ink-secondary">Loading classical Charaka Samhita reference...</div>;
  }

  if (error || !overview) {
    return <div className="rounded-md border border-status-error/30 bg-red-50 p-6 text-sm text-status-error">{error || 'Data unavailable.'}</div>;
  }

  const tabs: { key: TabKey; label: string; icon: React.ComponentType<{ className?: string }> }[] = [
    { key: 'seasons', label: '6 Seasons (Ritucharya)', icon: Sun },
    { key: 'principles', label: 'Core Principles', icon: Compass },
    { key: 'food', label: 'Food & Pairing Checker', icon: Utensils },
    { key: 'daily', label: 'Daily Living & Habits', icon: Calendar },
    { key: 'rasayana', label: 'Rasayana & Herbs', icon: Leaf },
    { key: 'scope', label: 'Scope & Safety', icon: ShieldAlert },
  ];

  const foodGroups = food
    ? ['All', ...Array.from(new Set(food.classical_food_taxonomy.map((x) => x.group)))]
    : ['All'];

  const filteredFood = food
    ? food.classical_food_taxonomy.filter((x) => foodGroupFilter === 'All' || x.group === foodGroupFilter)
    : [];

  return (
    <div className="space-y-7">
      {/* Header */}
      <div className="flex flex-col justify-between gap-4 border-b border-line pb-5 lg:flex-row lg:items-end">
        <div>
          <p className="flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wider text-terracotta">
            <ScrollText className="h-3.5 w-3.5" /> Classical Indian Wellness Reference · Paraphrased &amp; Safety-Filtered
          </p>
          <h1 className="mt-1 font-serif text-3xl font-semibold text-ink">Charaka Samhita Hub</h1>
          <p className="mt-1.5 max-w-3xl text-sm text-ink-secondary">
            Safe, paraphrased preventive living concepts from Volume I mapped to sutra citations — spanning seasonal
            routines, mindful eating, classical food pairings, gradual habit change, and behavioral renewal.
          </p>
        </div>
        <Link href="/dashboard/assistant" className="btn-secondary shrink-0 whitespace-nowrap px-4 py-2 text-xs">
          <Sparkles className="h-3.5 w-3.5" /> Ask Swastha AI
        </Link>
      </div>

      {/* Prominent Educational Disclaimer */}
      <div className="rounded-md border border-status-warning/30 bg-terracotta-light/70 p-3.5 text-xs leading-relaxed text-ink">
        <strong>Historical &amp; Cultural Wellness Education Only:</strong> {overview.scope.health_disclaimer}
      </div>

      {/* Tabs */}
      <div className="flex flex-wrap gap-2 border-b border-line pb-3">
        {tabs.map((t) => {
          const Icon = t.icon;
          return (
            <button
              key={t.key}
              type="button"
              onClick={() => setTab(t.key)}
              className={`inline-flex items-center gap-1.5 rounded-md px-3.5 py-2 text-xs font-semibold transition-colors sm:text-sm ${
                tab === t.key ? 'bg-forest text-white' : 'text-ink-secondary hover:bg-white hover:text-ink'
              }`}
            >
              <Icon className="h-3.5 w-3.5" /> {t.label}
            </button>
          );
        })}
      </div>

      {/* TAB 1: SEASONS */}
      {tab === 'seasons' && seasonsData && (
        <div className="space-y-6">
          <section className="surface-card border-l-4 border-l-forest p-6">
            <p className="text-xs font-bold uppercase tracking-wider text-forest">Active Indian Season Today · {seasonsData.current_season.citation}</p>
            <div className="mt-1 flex flex-wrap items-baseline gap-3">
              <h2 className="font-serif text-3xl text-ink">{seasonsData.current_season.sanskrit}</h2>
              <span className="text-base text-terracotta font-medium">({seasonsData.current_season.name})</span>
              <span className="text-xs text-ink-secondary">{seasonsData.current_season.month_label}</span>
            </div>
            <p className="mt-2 text-xs text-ink-secondary">
              <strong>Solar Phase:</strong> {seasonsData.current_season.phase} · <strong>Dosha Cycle:</strong> {seasonsData.current_season.dosha_note}
            </p>
            <div className="mt-4 grid grid-cols-1 gap-4 md:grid-cols-2">
              <div className="rounded-md border border-line bg-sage-light/40 p-4">
                <p className="text-xs font-semibold text-forest uppercase tracking-wider">Traditionally Favored</p>
                <ul className="mt-2 space-y-1.5 text-xs text-ink">
                  {seasonsData.current_season.favor.map((f) => <li key={f}>• {f}</li>)}
                </ul>
              </div>
              <div className="rounded-md border border-line bg-terracotta-light/40 p-4">
                <p className="text-xs font-semibold text-terracotta uppercase tracking-wider">Traditionally Moderated</p>
                <ul className="mt-2 space-y-1.5 text-xs text-ink">
                  {seasonsData.current_season.limit.map((l) => <li key={l}>• {l}</li>)}
                </ul>
              </div>
            </div>
          </section>

          <div className="grid grid-cols-1 gap-5 md:grid-cols-2 lg:grid-cols-3">
            {seasonsData.seasons.map((s) => {
              const isNow = s.id === seasonsData.current_season.id;
              return (
                <article
                  key={s.id}
                  className={`surface-card p-5 ${isNow ? 'ring-1 ring-forest bg-white' : ''}`}
                >
                  <div className="flex items-start justify-between gap-2">
                    <div>
                      <h3 className="font-serif text-xl text-ink">{s.sanskrit}</h3>
                      <p className="text-xs font-medium text-terracotta">{s.name}</p>
                    </div>
                    {isNow && (
                      <span className="rounded bg-forest px-2 py-0.5 text-[10px] font-semibold text-white">Now</span>
                    )}
                  </div>
                  <p className="mt-1.5 text-[11px] text-ink-secondary">{s.month_label} · {s.citation}</p>
                  <p className="mt-2 text-xs text-forest font-medium">{s.dosha_note}</p>
                  <p className="mt-3 text-[11px] font-semibold uppercase tracking-wider text-ink-secondary">Favor</p>
                  <ul className="mt-1 space-y-1 text-xs text-ink-secondary">
                    {s.favor.map((f) => <li key={f}>• {f}</li>)}
                  </ul>
                  <p className="mt-3 text-[11px] font-semibold uppercase tracking-wider text-ink-secondary">Limit</p>
                  <ul className="mt-1 space-y-1 text-xs text-ink-secondary">
                    {s.limit.map((l) => <li key={l}>• {l}</li>)}
                  </ul>
                </article>
              );
            })}
          </div>
        </div>
      )}

      {/* TAB 2: PRINCIPLES */}
      {tab === 'principles' && principles && (
        <div className="space-y-8">
          <section>
            <h2 className="font-serif text-2xl text-ink">Three Doshas (Vata, Pitta, Kapha)</h2>
            <p className="mt-1 text-xs text-ink-secondary">Classical functional principles — presented as lifestyle concepts, never as a medical diagnosis quiz.</p>
            <div className="mt-4 grid grid-cols-1 gap-5 md:grid-cols-3">
              {principles.doshas.map((d) => (
                <article key={d.name} className="surface-card p-6">
                  <div className="flex items-baseline justify-between border-b border-line pb-2.5">
                    <h3 className="font-serif text-2xl text-ink">{d.name}</h3>
                    <span className="text-sm text-terracotta">{d.sanskrit}</span>
                  </div>
                  <p className="mt-2 text-[11px] font-medium text-forest">{d.elements} · {d.citation}</p>
                  <div className="mt-2 flex flex-wrap gap-1.5">
                    {d.qualities.map((q) => (
                      <span key={q} className="rounded bg-ivory px-2 py-0.5 text-[11px] text-ink-secondary border border-line">{q}</span>
                    ))}
                  </div>
                  <p className="mt-3 text-xs leading-relaxed text-ink"><strong>Normal role:</strong> {d.normal_role}</p>
                  <p className="mt-2 text-xs leading-relaxed text-ink-secondary"><strong>Imbalance cues:</strong> {d.imbalance_cues}</p>
                  <p className="mt-3 border-t border-line pt-2.5 text-xs leading-relaxed text-forest"><strong>Lifestyle balance:</strong> {d.lifestyle_balance}</p>
                </article>
              ))}
            </div>
          </section>

          <section className="surface-card p-6">
            <div className="flex flex-wrap items-baseline justify-between gap-2">
              <h2 className="font-serif text-2xl text-ink">Six Rasas (Tastes) &amp; Dosha Relationships</h2>
              <span className="text-xs text-ink-secondary">Su1#66, Vi1#6 · Sweet elements corrected (Earth + Water)</span>
            </div>
            <div className="mt-4 overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="border-b border-line text-[11px] uppercase tracking-wider text-ink-secondary">
                  <tr>
                    <th className="py-2 pr-3">Taste (Rasa)</th>
                    <th className="py-2 pr-3">Elements</th>
                    <th className="py-2 pr-3">Pacifies</th>
                    <th className="py-2 pr-3">Aggravates</th>
                    <th className="py-2 pr-3">Examples</th>
                    <th className="py-2">Moderation Note</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-line">
                  {principles.six_rasas.map((r) => (
                    <tr key={r.rasa}>
                      <td className="py-2.5 pr-3 font-medium text-ink">{r.rasa} ({r.english})</td>
                      <td className="py-2.5 pr-3 text-ink-secondary">{r.elements}</td>
                      <td className="py-2.5 pr-3 text-forest font-medium">{r.pacifies.join(', ')}</td>
                      <td className="py-2.5 pr-3 text-terracotta">{r.aggravates.join(', ')}</td>
                      <td className="py-2.5 pr-3 text-ink-secondary">{r.everyday_examples}</td>
                      <td className="py-2.5 text-ink-secondary">{r.moderation_note}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>

          <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
            <section className="surface-card p-6">
              <h2 className="font-serif text-xl text-ink">Ten Pairs of Qualities (20 Gunas)</h2>
              <p className="mt-1 text-xs text-forest">Corrected alignment (fixing the shifted Sanskrit column on p. 20 of the study PDF).</p>
              <div className="mt-3 overflow-x-auto">
                <table className="w-full text-left text-xs">
                  <thead className="border-b border-line text-[11px] uppercase text-ink-secondary">
                    <tr>
                      <th className="py-1.5 pr-2">#</th>
                      <th className="py-1.5 pr-3">Quality A</th>
                      <th className="py-1.5">Opposite Quality B</th>
                    </tr>
                  </thead>
                  <tbody className="divide-y divide-line">
                    {principles.twenty_gunas_corrected.map((g) => (
                      <tr key={g.pair}>
                        <td className="py-2 pr-2 text-ink-secondary">{g.pair}</td>
                        <td className="py-2 pr-3 font-medium text-ink">{g.sanskrit_a} ({g.english_a})</td>
                        <td className="py-2 text-ink-secondary">{g.sanskrit_b} ({g.english_b})</td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            </section>

            <div className="space-y-6">
              <section className="surface-card p-6">
                <h2 className="font-serif text-xl text-ink">Four Types of Agni (Digestion · Vi6#12)</h2>
                <div className="mt-3 space-y-2.5">
                  {principles.four_agni_types.map((a) => (
                    <div key={a.type} className="rounded border border-line bg-ivory/60 p-3 text-xs">
                      <div className="flex justify-between gap-2">
                        <span className="font-semibold text-ink">{a.type}</span>
                        <span className="text-forest">{a.dosha_link}</span>
                      </div>
                      <p className="mt-1 text-ink-secondary">{a.description}</p>
                    </div>
                  ))}
                </div>
              </section>

              <section className="surface-card p-6">
                <h2 className="font-serif text-xl text-ink">Three Life Stages (Vi8#122) &amp; Climate Zones</h2>
                <div className="mt-3 space-y-2 text-xs">
                  {principles.life_stages.map((ls) => (
                    <div key={ls.stage} className="border-b border-line pb-2 last:border-0">
                      <p className="font-semibold text-ink">{ls.stage} <span className="font-normal text-ink-secondary">({ls.age_span})</span></p>
                      <p className="text-ink-secondary">{ls.dosha} — {ls.focus}</p>
                    </div>
                  ))}
                  <div className="pt-2 grid grid-cols-1 gap-2 sm:grid-cols-3">
                    {principles.land_climates.map((lc) => (
                      <div key={lc.name} className="rounded border border-line bg-ivory p-2.5">
                        <p className="font-semibold text-forest">{lc.name}</p>
                        <p className="text-[11px] text-ink-secondary">{lc.climate}</p>
                      </div>
                    ))}
                  </div>
                </div>
              </section>
            </div>
          </div>

          <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
            <section className="surface-card p-6">
              <h2 className="font-serif text-xl text-ink">Five Mahabhutas &amp; Senses</h2>
              <div className="mt-3 space-y-2 text-xs">
                {principles.five_mahabhutas.map((m) => (
                  <div key={m.element} className="flex flex-wrap justify-between gap-2 border-b border-line pb-2 last:border-0">
                    <span className="font-medium text-ink">{m.element}</span>
                    <span className="text-terracotta">{m.sense}</span>
                    <span className="w-full text-ink-secondary">{m.qualities}</span>
                  </div>
                ))}
              </div>
            </section>

            <section className="surface-card p-6">
              <h2 className="font-serif text-xl text-ink">Seven Dhatus (Classical Nourishment Chain)</h2>
              <div className="mt-3 space-y-2 text-xs">
                {principles.seven_dhatus.map((d) => (
                  <div key={d.name} className="flex items-start gap-2.5 border-b border-line pb-2 last:border-0">
                    <span className="flex h-5 w-5 shrink-0 items-center justify-center rounded-full bg-forest-light text-[10px] font-bold text-forest">{d.order}</span>
                    <div>
                      <p className="font-medium text-ink">{d.name} ({d.english})</p>
                      <p className="text-ink-secondary">{d.note}</p>
                    </div>
                  </div>
                ))}
              </div>
            </section>
          </div>
        </div>
      )}

      {/* TAB 3: FOOD WISDOM & PAIRING CHECKER */}
      {tab === 'food' && food && (
        <div className="space-y-8">
          {/* Interactive Viruddha Ahara Pairing Checker */}
          <section className="surface-card border-l-4 border-l-terracotta p-6">
            <h2 className="flex items-center gap-2 font-serif text-2xl text-ink">
              <Scale className="h-5 w-5 text-terracotta" /> Interactive Food-Pairing Checker (Viruddha Ahara)
            </h2>
            <p className="mt-1 text-xs text-ink-secondary">
              Compare two everyday items to view both the classical Charaka Samhita caution (Su26 / Su7) and honest modern nutrition evidence.
            </p>
            <form
              onSubmit={(e) => {
                e.preventDefault();
                runPairingCheck();
              }}
              className="mt-4 flex flex-col gap-2 sm:flex-row"
            >
              <input value={itemA} onChange={(e) => setItemA(e.target.value)} placeholder="First item (e.g., Milk)" className="input-field flex-1" />
              <span className="hidden self-center text-sm font-semibold text-ink-secondary sm:inline">+</span>
              <input value={itemB} onChange={(e) => setItemB(e.target.value)} placeholder="Second item (e.g., Fish or Citrus)" className="input-field flex-1" />
              <button type="submit" disabled={checkingPair} className="btn-primary whitespace-nowrap px-4">
                <Search className="h-3.5 w-3.5" /> {checkingPair ? 'Checking...' : 'Check Pairing'}
              </button>
            </form>
            <div className="mt-3 flex flex-wrap gap-2 text-[11px]">
              {[
                ['Milk', 'Fish'],
                ['Milk', 'Sour citrus'],
                ['Honey', 'Hot water'],
                ['Honey', 'Ghee'],
                ['Curd', 'Night dinner'],
                ['Rice', 'Moong dal'],
              ].map(([a, b]) => (
                <button
                  key={`${a}-${b}`}
                  type="button"
                  onClick={() => {
                    setItemA(a);
                    setItemB(b);
                    runPairingCheck(a, b);
                  }}
                  className="rounded-full border border-line bg-ivory px-3 py-1 text-ink-secondary hover:border-forest hover:text-ink"
                >
                  {a} + {b}
                </button>
              ))}
            </div>

            {pairingResult && (
              <div className={`mt-4 rounded-md border p-4 text-xs ${pairingResult.flagged ? 'border-status-warning/40 bg-terracotta-light/50' : 'border-forest/30 bg-sage-light/40'}`}>
                {pairingResult.flagged ? (
                  <div className="space-y-3">
                    {pairingResult.matches.map((m) => (
                      <div key={m.id} className="space-y-1">
                        <p className="flex items-center gap-1.5 font-semibold text-ink">
                          <AlertTriangle className="h-4 w-4 text-status-warning" /> {m.display} · {m.type} ({m.citation})
                        </p>
                        <p className="text-ink"><strong>Traditional Charaka view:</strong> {m.traditional_note}</p>
                        <p className="text-forest"><strong>Modern evidence note:</strong> {m.modern_note}</p>
                      </div>
                    ))}
                  </div>
                ) : (
                  <p className="flex items-center gap-2 text-forest">
                    <CheckCircle2 className="h-4 w-4 shrink-0" /> {pairingResult.message}
                  </p>
                )}
              </div>
            )}
          </section>

          {/* 1/3 Stomach Rule + 9 Rules of Eating */}
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
            <section className="surface-card p-6 lg:col-span-5">
              <h2 className="font-serif text-xl text-ink">The 1/3 – 1/3 – 1/3 Balance ({food.stomach_third_rule.citation})</h2>
              <p className="mt-2 text-xs leading-relaxed text-ink-secondary">{food.stomach_third_rule.description}</p>
              <div className="mt-4 flex h-8 w-full overflow-hidden rounded-md border border-line text-[11px] font-semibold text-white">
                <div className="flex w-1/3 items-center justify-center bg-forest">1/3 Solids</div>
                <div className="flex w-1/3 items-center justify-center bg-terracotta">1/3 Liquids</div>
                <div className="flex w-1/3 items-center justify-center bg-ivory text-ink-secondary">1/3 Space</div>
              </div>

              <h3 className="mt-6 font-serif text-lg text-ink">Agrya — Everyday Wholesome Staples</h3>
              <ul className="mt-2.5 space-y-1.5 text-xs">
                {food.agrya_staples.map((a) => (
                  <li key={a.category} className="flex justify-between gap-2 border-b border-line pb-1.5 last:border-0">
                    <span className="font-medium text-ink">{a.category}</span>
                    <span className="text-right text-ink-secondary">{a.traditional_best}</span>
                  </li>
                ))}
              </ul>
            </section>

            <section className="surface-card p-6 lg:col-span-7">
              <h2 className="font-serif text-xl text-ink">Nine Rules of Mindful Eating (Ahara Vidhi · Vi1#24)</h2>
              <div className="mt-3 grid grid-cols-1 gap-2.5 sm:grid-cols-2">
                {food.nine_rules_of_eating.map((r) => (
                  <div key={r.order} className="rounded border border-line bg-ivory/60 p-3 text-xs">
                    <p className="font-semibold text-ink">{r.order}. {r.rule}</p>
                    <p className="mt-1 text-ink-secondary">{r.reason} <span className="text-[10px]">({r.citation})</span></p>
                  </div>
                ))}
              </div>
            </section>
          </div>

          {/* 8 Diet Variables */}
          <section className="surface-card p-6">
            <h2 className="font-serif text-xl text-ink">Eight Variables of Dieting (Vi1#21–22)</h2>
            <div className="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
              {food.eight_diet_variables.map((v) => (
                <div key={v.sanskrit} className="rounded-md border border-line bg-ivory/50 p-3 text-xs">
                  <p className="font-semibold text-forest">{v.sanskrit}</p>
                  <p className="text-[11px] font-medium text-terracotta">{v.english}</p>
                  <p className="mt-1 text-ink-secondary">{v.meaning}</p>
                </div>
              ))}
            </div>
          </section>

          {/* Safe Classical Food Taxonomy Browser */}
          <section className="surface-card p-6">
            <div className="flex flex-col justify-between gap-3 sm:flex-row sm:items-center">
              <div>
                <h2 className="font-serif text-xl text-ink">Curated Classical Food Taxonomy (Safe Plant, Dairy &amp; Kitchen Staples)</h2>
                <p className="text-xs text-ink-secondary">Meat, alcohol, and raw/exotic remedies from historical chapters are filtered out.</p>
              </div>
              <select
                value={foodGroupFilter}
                onChange={(e) => setFoodGroupFilter(e.target.value)}
                className="input-field sm:w-64 text-xs"
              >
                {foodGroups.map((g) => <option key={g} value={g}>{g}</option>)}
              </select>
            </div>
            <div className="mt-4 overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="border-b border-line text-[11px] uppercase text-ink-secondary">
                  <tr>
                    <th className="py-2 pr-3">Group</th>
                    <th className="py-2 pr-3">Item</th>
                    <th className="py-2 pr-3">Classical Taste</th>
                    <th className="py-2 pr-3">Virya</th>
                    <th className="py-2">Note</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-line">
                  {filteredFood.map((it) => (
                    <tr key={it.item}>
                      <td className="py-2.5 pr-3 text-terracotta font-medium whitespace-nowrap">{it.group}</td>
                      <td className="py-2.5 pr-3 font-medium text-ink">{it.item}</td>
                      <td className="py-2.5 pr-3 text-ink-secondary">{it.rasa}</td>
                      <td className="py-2.5 pr-3 text-forest">{it.virya}</td>
                      <td className="py-2.5 text-ink-secondary">{it.note}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>

          {/* Anupana + 18 Antagonisms */}
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
            <section className="surface-card p-6">
              <h2 className="font-serif text-xl text-ink">After-Drink Principles (Anupana · Non-Alcoholic)</h2>
              <div className="mt-3 space-y-2.5 text-xs">
                {food.anupana_principles.map((a) => (
                  <div key={a.context} className="rounded border border-line bg-ivory/60 p-3">
                    <p className="font-semibold text-ink">{a.context}</p>
                    <p className="mt-0.5 text-ink-secondary">{a.traditional_afterdrink}</p>
                  </div>
                ))}
              </div>
            </section>

            <section className="surface-card p-6">
              <h2 className="font-serif text-xl text-ink">18 Broad Antagonism Contexts (Su26#86–101)</h2>
              <ul className="mt-3 grid grid-cols-1 gap-1.5 text-xs text-ink-secondary sm:grid-cols-2">
                {food.eighteen_antagonism_categories.map((cat, idx) => (
                  <li key={cat}>• <span className="text-ink font-medium">{idx + 1}.</span> {cat}</li>
                ))}
              </ul>
            </section>
          </div>
        </div>
      )}

      {/* TAB 4: DAILY LIVING & HABITS */}
      {tab === 'daily' && daily && (
        <div className="space-y-7">
          {/* Interactive Quarter-Step Habit Tracker */}
          <section className="surface-card border-l-4 border-l-forest p-6">
            <div className="flex flex-wrap items-baseline justify-between gap-2">
              <h2 className="font-serif text-2xl text-ink">{daily.gradual_habit_change.title}</h2>
              <span className="text-xs font-medium text-forest">{daily.gradual_habit_change.citation}</span>
            </div>
            <p className="mt-1.5 text-xs text-ink-secondary">{daily.gradual_habit_change.summary}</p>
            <div className="mt-4 flex flex-col gap-2 sm:flex-row sm:items-center">
              <label className="text-xs font-medium text-ink shrink-0">Habit I&apos;m practicing gently:</label>
              <input
                value={activeHabit}
                onChange={(e) => persistHabit(e.target.value, habitStep)}
                className="input-field max-w-md text-xs"
              />
            </div>
            <div className="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
              {daily.gradual_habit_change.steps.map((st, idx) => {
                const selected = habitStep === idx;
                const done = habitStep > idx;
                return (
                  <button
                    key={st.phase}
                    type="button"
                    onClick={() => persistHabit(activeHabit, idx)}
                    className={`rounded-md border p-4 text-left transition-colors ${
                      selected
                        ? 'border-forest bg-forest-light'
                        : done
                        ? 'border-forest/40 bg-sage-light/40'
                        : 'border-line bg-ivory/50 hover:bg-white'
                    }`}
                  >
                    <p className="text-[11px] font-bold uppercase text-forest">{st.fraction} · {st.phase}</p>
                    <p className="mt-1.5 text-xs text-ink-secondary">{st.action}</p>
                  </button>
                );
              })}
            </div>
          </section>

          {/* Dinacharya + Exercise */}
          <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
            <section className="surface-card p-6 lg:col-span-7">
              <h2 className="font-serif text-xl text-ink">Safe Daily Routine Practices (Dinacharya)</h2>
              <div className="mt-3 space-y-3">
                {daily.dinacharya.map((p) => (
                  <div key={p.id} className="rounded-md border border-line bg-ivory/60 p-4 text-xs">
                    <div className="flex flex-wrap justify-between gap-2">
                      <span className="font-semibold text-ink">{p.practice}</span>
                      <span className="text-terracotta font-medium">{p.time_slot} · {p.citation}</span>
                    </div>
                    <p className="mt-1 text-ink-secondary">{p.summary}</p>
                    <p className="mt-1.5 text-forest"><strong>Modern note:</strong> {p.modern_note}</p>
                  </div>
                ))}
              </div>
            </section>

            <section className="surface-card p-6 lg:col-span-5">
              <h2 className="font-serif text-xl text-ink">Moderate Exercise Cues ({daily.exercise_guidelines.citation})</h2>
              <div className="mt-3 space-y-4 text-xs">
                <div>
                  <p className="font-semibold uppercase tracking-wider text-forest text-[11px]">Signs of a Healthy Dose</p>
                  <ul className="mt-1 space-y-1 text-ink-secondary">
                    {daily.exercise_guidelines.good_dose_signals.map((x) => <li key={x}>• {x}</li>)}
                  </ul>
                </div>
                <div>
                  <p className="font-semibold uppercase tracking-wider text-terracotta text-[11px]">Signs to Slow Down / Stop</p>
                  <ul className="mt-1 space-y-1 text-ink-secondary">
                    {daily.exercise_guidelines.overexertion_warning.map((x) => <li key={x}>• {x}</li>)}
                  </ul>
                </div>
                <div>
                  <p className="font-semibold uppercase tracking-wider text-ink-secondary text-[11px]">Rest Instead When</p>
                  <ul className="mt-1 space-y-1 text-ink-secondary">
                    {daily.exercise_guidelines.take_it_easy_when.map((x) => <li key={x}>• {x}</li>)}
                  </ul>
                </div>
              </div>
            </section>
          </div>

          {/* 13 Natural Urges */}
          <section className="surface-card p-6">
            <h2 className="font-serif text-xl text-ink">13 Non-Suppressible Natural Urges (Su7#5–24)</h2>
            <p className="mt-1 text-xs text-ink-secondary">Modernized as safe body-awareness guidance — excluding historical enemas, bloodletting, wine, or smoking remedies.</p>
            <div className="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
              {daily.thirteen_natural_urges.map((u) => (
                <div key={u.urge} className="rounded border border-line bg-ivory/60 p-3.5 text-xs">
                  <p className="font-semibold text-ink">{u.urge} <span className="font-normal text-[10px] text-ink-secondary">({u.citation})</span></p>
                  <p className="mt-1 text-ink-secondary">{u.note}</p>
                  <p className="mt-1.5 text-forest">{u.safe_tip}</p>
                </div>
              ))}
            </div>
          </section>

          {/* 3 Mental Qualities (Reflective Only) */}
          <section className="surface-card p-6">
            <h2 className="font-serif text-xl text-ink">{daily.mental_reflection_qualities.title}</h2>
            <p className="mt-1 text-xs text-ink-secondary">{daily.mental_reflection_qualities.disclaimer}</p>
            <div className="mt-4 grid grid-cols-1 gap-4 md:grid-cols-3">
              {daily.mental_reflection_qualities.qualities.map((q) => (
                <div key={q.name} className="rounded border border-line bg-sage-light/30 p-4 text-xs">
                  <p className="font-serif text-lg text-ink">{q.name}</p>
                  <p className="mt-1 text-ink-secondary">{q.meaning}</p>
                  <p className="mt-2.5 italic text-forest">&ldquo;{q.prompt}&rdquo;</p>
                </div>
              ))}
            </div>
          </section>
        </div>
      )}

      {/* TAB 5: RASAYANA & HERBS */}
      {tab === 'rasayana' && rasayana && (
        <div className="space-y-7">
          <section className="surface-card p-6">
            <h2 className="font-serif text-2xl text-ink">Achara (Behavioral) Rasayana · Ci1.4#30–35</h2>
            <p className="mt-1 text-xs text-ink-secondary">Timeless everyday conduct linked classically with longevity and mental calm — completely accessible without buying supplements.</p>
            <div className="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-3">
              {rasayana.achara_rasayana.map((a) => (
                <div key={a.pillar} className="rounded border border-line bg-sage-light/40 p-4 text-xs">
                  <p className="font-semibold text-forest">{a.pillar}</p>
                  <p className="mt-1 text-ink-secondary">{a.practice}</p>
                </div>
              ))}
            </div>
          </section>

          <section className="surface-card p-6">
            <h2 className="font-serif text-xl text-ink">4 Classical Medhya Rasayanas (Educational + Interaction Safety)</h2>
            <div className="mt-3 grid grid-cols-1 gap-4 md:grid-cols-2">
              {rasayana.medhya_rasayanas.map((m) => (
                <div key={m.name} className="rounded border border-line bg-ivory/60 p-4 text-xs">
                  <p className="font-semibold text-ink">{m.name}</p>
                  <p className="mt-1 text-ink-secondary">{m.traditional_role}</p>
                  <p className="mt-2 text-status-warning font-medium">{m.safety_note}</p>
                </div>
              ))}
            </div>
          </section>

          <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
            <section className="surface-card p-6">
              <h2 className="font-serif text-xl text-ink">Kitchen-Safe Gruel Inspirations (Yavagu · Su2)</h2>
              <div className="mt-3 space-y-2.5 text-xs">
                {rasayana.culinary_yavagu_gruels.map((g) => (
                  <div key={g.name} className="rounded border border-line bg-ivory/60 p-3">
                    <p className="font-semibold text-ink">{g.name}</p>
                    <p className="text-[11px] text-terracotta">{g.inspiration}</p>
                    <p className="mt-1 text-ink-secondary">{g.note}</p>
                  </div>
                ))}
              </div>
            </section>

            <section className="surface-card p-6">
              <h2 className="font-serif text-xl text-ink">Supervised-Only Clinical Context</h2>
              <div className="mt-3 space-y-3 text-xs">
                {rasayana.supervised_therapies.map((t) => (
                  <div key={t.name} className="rounded border border-status-warning/30 bg-terracotta-light/40 p-3.5">
                    <p className="font-semibold text-ink">{t.name} <span className="font-normal text-ink-secondary">({t.citation})</span></p>
                    <p className="mt-1 text-ink-secondary">{t.summary}</p>
                    <p className="mt-1.5 font-medium text-status-warning">{t.safety}</p>
                  </div>
                ))}
                <div className="rounded border border-line bg-ivory/60 p-3">
                  <p className="font-semibold text-ink">Historical Drug-Timing Framework (Ci30#298–300)</p>
                  <p className="mt-1 text-ink-secondary">
                    {rasayana.ten_admin_times_summary.map((t) => t.timing).join(' · ')}
                  </p>
                </div>
              </div>
            </section>
          </div>

          <section className="surface-card p-6">
            <h2 className="font-serif text-xl text-ink">50 Great Extractive Categories (Mahakashayas · Su4)</h2>
            <p className="mt-1 text-xs text-ink-secondary">{rasayana.mahakashaya_note}</p>
            <div className="mt-4 grid grid-cols-1 gap-3 md:grid-cols-2">
              {rasayana.mahakashaya_groups.map((grp) => (
                <div key={grp.group} className="rounded border border-line bg-ivory/50 p-3.5 text-xs">
                  <p className="font-semibold text-forest">Group {grp.group} · {grp.theme} <span className="font-normal text-ink-secondary">({grp.citation})</span></p>
                  <ul className="mt-1.5 space-y-0.5 text-ink-secondary">
                    {grp.categories.map((c) => <li key={c}>• {c}</li>)}
                  </ul>
                </div>
              ))}
            </div>
          </section>
        </div>
      )}

      {/* TAB 6: SCOPE, CITATIONS & SAFETY */}
      {tab === 'scope' && (
        <div className="space-y-6">
          <section className="surface-card p-6">
            <h2 className="flex items-center gap-2 font-serif text-2xl text-ink">
              <BookOpen className="h-5 w-5 text-forest" /> Edition Scope &amp; Copyright Respect
            </h2>
            <div className="mt-3 space-y-2 text-xs leading-relaxed text-ink-secondary">
              <p><strong>Treatise:</strong> {overview.scope.treatise}</p>
              <p><strong>Analyzed source:</strong> {overview.scope.source_analyzed}</p>
              <p><strong>Missing volume:</strong> {overview.scope.volume_ii_status}</p>
              <p><strong>Paraphrasing &amp; licensing:</strong> {overview.scope.licensing_note}</p>
            </div>
          </section>

          <section className="surface-card p-6">
            <h2 className="font-serif text-xl text-ink">Eight Sthanas Index (Corrected Total: {overview.total_chapters_corrected} Chapters)</h2>
            <div className="mt-3 overflow-x-auto">
              <table className="w-full text-left text-xs">
                <thead className="border-b border-line text-[11px] uppercase text-ink-secondary">
                  <tr>
                    <th className="py-2 pr-3">Code</th>
                    <th className="py-2 pr-3">Section</th>
                    <th className="py-2 pr-3">Chapters</th>
                    <th className="py-2">Focus &amp; App Handling</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-line">
                  {overview.eight_sthanas.map((s) => (
                    <tr key={s.code}>
                      <td className="py-2 pr-3 font-mono font-semibold text-forest">{s.code}</td>
                      <td className="py-2 pr-3 font-medium text-ink">{s.name}</td>
                      <td className="py-2 pr-3 text-ink-secondary">{s.chapters}</td>
                      <td className="py-2 text-ink-secondary">{s.focus}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </section>

          <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
            <section className="surface-card p-6">
              <h2 className="font-serif text-xl text-ink">Source Errata Caught &amp; Corrected</h2>
              <ul className="mt-3 space-y-2.5 text-xs">
                {overview.errata_corrected.map((e) => (
                  <li key={e.location} className="rounded border border-line bg-sage-light/30 p-3">
                    <p className="font-semibold text-ink">{e.location}</p>
                    <p className="text-ink-secondary">Issue: {e.issue}</p>
                    <p className="text-forest mt-0.5">Fix: {e.fix}</p>
                  </li>
                ))}
              </ul>
            </section>

            <section className="surface-card p-6">
              <h2 className="font-serif text-xl text-ink">Intentionally Excluded for Safety</h2>
              <ul className="mt-3 space-y-2.5 text-xs">
                {overview.excluded_for_safety.map((ex) => (
                  <li key={ex.category} className="rounded border border-status-warning/30 bg-terracotta-light/40 p-3">
                    <p className="font-semibold text-ink">{ex.category}</p>
                    <p className="text-ink-secondary mt-0.5">{ex.reason}</p>
                  </li>
                ))}
              </ul>
            </section>
          </div>
        </div>
      )}
    </div>
  );
}

export default function CharakaPage() {
  return (
    <Suspense fallback={<div className="surface-card p-8 text-sm text-ink-secondary">Loading Charaka Samhita hub...</div>}>
      <CharakaHubContent />
    </Suspense>
  );
}
