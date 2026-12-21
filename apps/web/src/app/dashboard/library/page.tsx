'use client';

import React, { useEffect, useState } from 'react';
import { BookOpen, Bookmark, Search } from 'lucide-react';
import { apiFetch } from '@/lib/api';

interface ArticleItem {
  id: string;
  title: string;
  category: string;
  summary: string;
  body_markdown: string;
  reading_minutes: number;
  sources: { organization: string; title: string; url: string | null }[];
  bookmarked: boolean;
}

export default function DashboardLibraryPage() {
  const [articles, setArticles] = useState<ArticleItem[]>([]);
  const [search, setSearch] = useState('');
  const [selected, setSelected] = useState<ArticleItem | null>(null);

  useEffect(() => {
    apiFetch<ArticleItem[]>(`/articles${search ? `?search=${encodeURIComponent(search)}` : ''}`)
      .then((data) => {
        setArticles(data);
        if (data.length > 0 && !selected) setSelected(data[0]);
      })
      .catch(() => {});
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [search]);

  const toggleBm = async (art: ArticleItem) => {
    const res = await apiFetch<{ bookmarked: boolean }>(`/articles/${art.id}/bookmark`, { method: 'POST' });
    setArticles((p) => p.map((a) => (a.id === art.id ? { ...a, bookmarked: res.bookmarked } : a)));
    if (selected?.id === art.id) setSelected({ ...art, bookmarked: res.bookmarked });
  };

  return (
    <div className="space-y-6">
      <div className="border-b border-line pb-5">
        <p className="text-xs font-semibold uppercase tracking-wider text-forest">Educational Knowledge</p>
        <h1 className="mt-1 font-serif text-3xl font-semibold text-ink">Health Library</h1>
      </div>

      <div className="relative max-w-md">
        <Search className="pointer-events-none absolute left-3 top-3 h-4 w-4 text-ink-secondary" />
        <input type="search" value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Search articles..." className="input-field !pl-10" />
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <div className="space-y-2.5 lg:col-span-5">
          {articles.map((a) => (
            <button
              key={a.id}
              type="button"
              onClick={() => setSelected(a)}
              className={`w-full rounded-lg border p-4 text-left ${
                selected?.id === a.id ? 'border-forest bg-white' : 'border-line bg-white/70 hover:bg-white'
              }`}
            >
              <p className="text-[11px] capitalize text-terracotta font-medium">{a.category.replace(/_/g, ' ')} · {a.reading_minutes} min</p>
              <h2 className="mt-1 font-serif text-lg text-ink">{a.title}</h2>
            </button>
          ))}
        </div>

        <div className="lg:col-span-7">
          {selected && (
            <article className="surface-card p-6 lg:p-8">
              <div className="flex items-center justify-between border-b border-line pb-3">
                <span className="text-xs text-status-warning font-medium">Awaiting Clinical Review</span>
                <button type="button" onClick={() => toggleBm(selected)} className="inline-flex items-center gap-1.5 text-xs text-ink">
                  <Bookmark className={`h-3.5 w-3.5 ${selected.bookmarked ? 'fill-forest text-forest' : ''}`} />
                  {selected.bookmarked ? 'Saved' : 'Save'}
                </button>
              </div>
              <h2 className="mt-4 font-serif text-2xl text-ink">{selected.title}</h2>
              <div className="mt-4 space-y-3 text-sm leading-7 text-ink-secondary">
                {selected.body_markdown.split('\n\n').map((p, i) => <p key={i} className="whitespace-pre-line">{p.replace(/\*\*/g, '')}</p>)}
              </div>
              {selected.sources[0] && (
                <p className="mt-6 flex items-center gap-2 border-t border-line pt-4 text-xs text-ink-secondary">
                  <BookOpen className="h-3.5 w-3.5" /> {selected.sources[0].organization}: {selected.sources[0].title}
                </p>
              )}
            </article>
          )}
        </div>
      </div>
    </div>
  );
}
