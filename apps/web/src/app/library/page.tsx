'use client';

import React, { useEffect, useState } from 'react';
import { BookOpen, Bookmark, ExternalLink, Search } from 'lucide-react';
import { PublicNav } from '@/components/PublicNav';
import { PublicFooter } from '@/components/PublicFooter';
import { apiFetch } from '@/lib/api';
import { useAuth } from '@/components/AuthProvider';

export interface ArticleItem {
  id: string;
  slug: string;
  title: string;
  category: string;
  audience: string;
  summary: string;
  body_markdown: string;
  reading_minutes: number;
  author_label: string;
  review_status: string;
  safety_note: string | null;
  sources: { organization: string; title: string; url: string | null }[];
  bookmarked: boolean;
}

const CATEGORIES = [
  { key: '', label: 'All Topics' },
  { key: 'healthy_kitchen', label: 'Healthy Kitchen' },
  { key: 'nutrition', label: 'Nutrition' },
  { key: 'traditional_wellness', label: 'Traditional Wellness' },
  { key: 'medicinal_plants', label: 'Herbs & Spices' },
  { key: 'lifestyle_diseases', label: 'Lifestyle Diseases' },
  { key: 'hygiene', label: 'Hygiene' },
  { key: 'sanitation', label: 'Sanitation' },
  { key: 'gardening', label: 'Gardening' },
  { key: 'food_habits', label: 'Food Habits' },
  { key: 'first_aid', label: 'First Aid' },
  { key: 'sleep', label: 'Sleep' },
];

export default function PublicLibraryPage() {
  const { user } = useAuth();
  const [articles, setArticles] = useState<ArticleItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [category, setCategory] = useState('');
  const [selected, setSelected] = useState<ArticleItem | null>(null);

  useEffect(() => {
    const params = new URLSearchParams();
    if (category) params.set('category', category);
    if (search.trim()) params.set('search', search.trim());
    setLoading(true);
    apiFetch<ArticleItem[]>(`/articles?${params.toString()}`)
      .then((data) => {
        setArticles(data);
        if (data.length > 0 && !selected) setSelected(data[0]);
      })
      .catch(() => {})
      .finally(() => setLoading(false));
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [category, search]);

  const toggleBookmark = async (art: ArticleItem) => {
    if (!user) return;
    try {
      const res = await apiFetch<{ bookmarked: boolean }>(`/articles/${art.id}/bookmark`, { method: 'POST' });
      setArticles((prev) => prev.map((a) => (a.id === art.id ? { ...a, bookmarked: res.bookmarked } : a)));
      if (selected?.id === art.id) setSelected({ ...art, bookmarked: res.bookmarked });
    } catch {
      // ignore
    }
  };

  return (
    <div className="min-h-screen bg-ivory">
      <PublicNav />
      <main className="mx-auto max-w-editorial px-5 py-12 lg:px-10">
        <div className="max-w-2xl">
          <p className="text-xs font-semibold uppercase tracking-[0.14em] text-forest">Health Journal &amp; Library</p>
          <h1 className="mt-2 font-serif text-4xl font-semibold text-ink">Evidence-grounded wellness reading.</h1>
          <p className="mt-3 text-sm leading-relaxed text-ink-secondary">
            Articles cover nutrition, hygiene, sanitation, kitchen gardening, first aid, sleep, and traditional wellness. Every article cites reference sources and transparently notes its review status.
          </p>
        </div>

        <div className="mt-8 flex flex-col gap-4 md:flex-row md:items-center">
          <div className="relative flex-1 max-w-md">
            <Search className="pointer-events-none absolute left-3 top-3 h-4 w-4 text-ink-secondary" />
            <input
              type="search"
              value={search}
              onChange={(e) => setSearch(e.target.value)}
              placeholder="Search articles..."
              className="input-field !pl-10"
              aria-label="Search health library"
            />
          </div>
          <div className="flex flex-wrap gap-2">
            {CATEGORIES.map((c) => (
              <button
                key={c.key}
                type="button"
                onClick={() => setCategory(c.key)}
                className={`rounded-md border px-3 py-1.5 text-xs font-medium transition-colors ${
                  category === c.key
                    ? 'border-forest bg-forest text-white'
                    : 'border-line bg-white text-ink-secondary hover:text-ink'
                }`}
              >
                {c.label}
              </button>
            ))}
          </div>
        </div>

        <div className="mt-8 grid grid-cols-1 gap-8 lg:grid-cols-12">
          <div className="space-y-3 lg:col-span-5">
            {loading ? (
              <div className="surface-card p-6 text-sm text-ink-secondary">Loading articles...</div>
            ) : articles.length === 0 ? (
              <div className="surface-card p-6 text-sm text-ink-secondary">No articles matched your filter.</div>
            ) : (
              articles.map((a) => (
                <button
                  key={a.id}
                  type="button"
                  onClick={() => setSelected(a)}
                  className={`w-full rounded-lg border p-5 text-left transition-colors ${
                    selected?.id === a.id
                      ? 'border-forest bg-white'
                      : 'border-line bg-white/70 hover:bg-white'
                  }`}
                >
                  <div className="flex items-center justify-between gap-2 text-xs text-ink-secondary">
                    <span className="capitalize text-terracotta font-medium">{a.category.replace(/_/g, ' ')}</span>
                    <span>{a.reading_minutes} min read</span>
                  </div>
                  <h2 className="mt-1.5 font-serif text-lg font-medium text-ink">{a.title}</h2>
                  <p className="mt-1 line-clamp-2 text-xs leading-relaxed text-ink-secondary">{a.summary}</p>
                </button>
              ))
            )}
          </div>

          <div className="lg:col-span-7">
            {selected ? (
              <article className="surface-card p-7 lg:p-10">
                <div className="flex flex-wrap items-center justify-between gap-3 border-b border-line pb-4">
                  <div className="flex flex-wrap items-center gap-2 text-xs">
                    <span className="rounded bg-sage-light px-2.5 py-1 font-medium text-forest capitalize">
                      {selected.category.replace(/_/g, ' ')}
                    </span>
                    <span className="rounded border border-status-warning/30 bg-terracotta-light px-2.5 py-1 font-medium text-status-warning">
                      Awaiting Clinical Review
                    </span>
                  </div>
                  {user && (
                    <button
                      type="button"
                      onClick={() => toggleBookmark(selected)}
                      className="inline-flex items-center gap-1.5 rounded-md border border-line px-3 py-1.5 text-xs font-medium text-ink hover:bg-ivory-muted"
                    >
                      <Bookmark className={`h-3.5 w-3.5 ${selected.bookmarked ? 'fill-forest text-forest' : ''}`} />
                      {selected.bookmarked ? 'Bookmarked' : 'Bookmark'}
                    </button>
                  )}
                </div>

                <h2 className="mt-5 font-serif text-3xl font-semibold text-ink">{selected.title}</h2>
                <p className="mt-2 text-xs text-ink-secondary">
                  {selected.author_label} · {selected.reading_minutes} min read
                </p>

                <div className="mt-6 space-y-4 text-sm leading-7 text-ink">
                  {selected.body_markdown.split('\n\n').map((block, i) => (
                    <p key={i} className="whitespace-pre-line">{block.replace(/\*\*/g, '')}</p>
                  ))}
                </div>

                {selected.safety_note && (
                  <div className="mt-8 rounded-md border border-line bg-ivory p-4 text-xs leading-relaxed text-ink-secondary">
                    <strong className="text-ink">Note: </strong>{selected.safety_note}
                  </div>
                )}

                {selected.sources.length > 0 && (
                  <div className="mt-6 border-t border-line pt-5">
                    <h3 className="flex items-center gap-2 text-xs font-semibold uppercase tracking-wider text-ink-secondary">
                      <BookOpen className="h-3.5 w-3.5" /> Reference Sources
                    </h3>
                    <ul className="mt-3 space-y-2 text-sm">
                      {selected.sources.map((s, idx) => (
                        <li key={idx} className="flex items-center justify-between gap-2 text-ink">
                          <span><strong>{s.organization}:</strong> {s.title}</span>
                          {s.url && (
                            <a href={s.url} target="_blank" rel="noreferrer" className="inline-flex items-center gap-1 text-xs text-forest hover:underline">
                              Visit <ExternalLink className="h-3 w-3" />
                            </a>
                          )}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </article>
            ) : (
              <div className="surface-card p-10 text-center text-sm text-ink-secondary">Select an article to read.</div>
            )}
          </div>
        </div>
      </main>
      <PublicFooter />
    </div>
  );
}
