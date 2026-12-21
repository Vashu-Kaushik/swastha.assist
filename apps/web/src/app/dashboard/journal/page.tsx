'use client';

import React, { useCallback, useEffect, useState } from 'react';
import { Search, Trash2 } from 'lucide-react';
import { apiFetch } from '@/lib/api';
import { formatIndianDate } from '@/lib/utils';

interface JournalEntry {
  id: string;
  entry_date: string;
  title: string;
  content: string;
  symptoms: string | null;
  meals_note: string | null;
  activity_note: string | null;
  mood_label: string | null;
  sleep_hours: number | null;
  tags: string[];
}

export default function PersonalJournalPage() {
  const [entries, setEntries] = useState<JournalEntry[]>([]);
  const [search, setSearch] = useState('');
  const [form, setForm] = useState({ title: '', content: '', symptoms: '', meals_note: '', activity_note: '', mood_label: '', sleep_hours: '', tagsText: '' });

  const load = useCallback(async () => {
    const res = await apiFetch<JournalEntry[]>(`/journal${search ? `?search=${encodeURIComponent(search)}` : ''}`);
    setEntries(res);
  }, [search]);

  useEffect(() => {
    load().catch(() => {});
  }, [load]);

  const submit = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiFetch('/journal', {
      method: 'POST',
      body: JSON.stringify({
        title: form.title,
        content: form.content,
        symptoms: form.symptoms || undefined,
        meals_note: form.meals_note || undefined,
        activity_note: form.activity_note || undefined,
        mood_label: form.mood_label || undefined,
        sleep_hours: form.sleep_hours ? Number(form.sleep_hours) : undefined,
        tags: form.tagsText.split(',').map((t) => t.trim()).filter(Boolean),
      }),
    });
    setForm({ title: '', content: '', symptoms: '', meals_note: '', activity_note: '', mood_label: '', sleep_hours: '', tagsText: '' });
    load();
  };

  return (
    <div className="space-y-8">
      <div className="border-b border-line pb-5">
        <p className="text-xs font-semibold uppercase tracking-wider text-forest">Private Log</p>
        <h1 className="mt-1 font-serif text-3xl font-semibold text-ink">Personal Health Journal</h1>
        <p className="mt-1 text-sm text-ink-secondary">Record daily experiences, symptoms, meals, sleep, and observations privately.</p>
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <form onSubmit={submit} className="surface-card space-y-4 p-6 lg:col-span-5">
          <h2 className="font-serif text-xl text-ink">New Entry</h2>
          <input required placeholder="Entry title" value={form.title} onChange={(e) => setForm({ ...form, title: e.target.value })} className="input-field" />
          <textarea required rows={4} placeholder="How did your day feel?" value={form.content} onChange={(e) => setForm({ ...form, content: e.target.value })} className="input-field" />
          <div className="grid grid-cols-2 gap-3">
            <input placeholder="Symptoms (optional)" value={form.symptoms} onChange={(e) => setForm({ ...form, symptoms: e.target.value })} className="input-field text-xs" />
            <input type="number" step="0.5" placeholder="Sleep hrs" value={form.sleep_hours} onChange={(e) => setForm({ ...form, sleep_hours: e.target.value })} className="input-field text-xs" />
            <input placeholder="Meals note" value={form.meals_note} onChange={(e) => setForm({ ...form, meals_note: e.target.value })} className="input-field text-xs" />
            <input placeholder="Activity note" value={form.activity_note} onChange={(e) => setForm({ ...form, activity_note: e.target.value })} className="input-field text-xs" />
          </div>
          <input placeholder="Tags (comma-separated, e.g. sleep, digestion)" value={form.tagsText} onChange={(e) => setForm({ ...form, tagsText: e.target.value })} className="input-field text-xs" />
          <button type="submit" className="btn-primary w-full">Save Entry</button>
        </form>

        <div className="space-y-4 lg:col-span-7">
          <div className="relative">
            <Search className="pointer-events-none absolute left-3 top-3 h-4 w-4 text-ink-secondary" />
            <input type="search" value={search} onChange={(e) => setSearch(e.target.value)} placeholder="Search private journal..." className="input-field !pl-10" />
          </div>
          {entries.length === 0 ? (
            <div className="surface-card p-8 text-center text-sm text-ink-secondary">No journal entries yet.</div>
          ) : (
            entries.map((j) => (
              <article key={j.id} className="surface-card p-5">
                <div className="flex items-start justify-between gap-2">
                  <div>
                    <p className="text-xs text-ink-secondary">{formatIndianDate(j.entry_date)}</p>
                    <h3 className="mt-0.5 font-serif text-xl text-ink">{j.title}</h3>
                  </div>
                  <button type="button" onClick={() => apiFetch(`/journal/${j.id}`, { method: 'DELETE' }).then(load)} className="text-ink-secondary hover:text-status-error">
                    <Trash2 className="h-4 w-4" />
                  </button>
                </div>
                <p className="mt-2 text-sm leading-relaxed text-ink-secondary whitespace-pre-line">{j.content}</p>
                {j.tags.length > 0 && (
                  <div className="mt-3 flex flex-wrap gap-1.5">
                    {j.tags.map((t) => <span key={t} className="rounded bg-sage-light px-2 py-0.5 text-[11px] text-forest">#{t}</span>)}
                  </div>
                )}
              </article>
            ))
          )}
        </div>
      </div>
    </div>
  );
}
