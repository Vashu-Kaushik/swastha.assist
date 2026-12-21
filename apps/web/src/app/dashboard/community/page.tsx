'use client';

import React, { useCallback, useEffect, useState } from 'react';
import { Flag, MessageCircle, Stethoscope } from 'lucide-react';
import { apiFetch } from '@/lib/api';
import { formatIndianDate } from '@/lib/utils';

interface Post {
  id: string;
  author_display_name: string;
  category: string;
  title: string;
  body: string;
  created_at: string;
  comments: { id: string; author_display_name: string; body: string; created_at: string }[];
}

interface ProfResponse {
  telemedicine_enabled: boolean;
  notice: string;
  professionals: { id: string; display_name: string; specialization: string }[];
}

export default function CommunityPage() {
  const [posts, setPosts] = useState<Post[]>([]);
  const [profs, setProfs] = useState<ProfResponse | null>(null);
  const [postForm, setPostForm] = useState({ category: 'routine', title: '', body: '' });
  const [commentText, setCommentText] = useState<Record<string, string>>({});
  const [notice, setNotice] = useState('');

  const load = useCallback(async () => {
    const [p, pr] = await Promise.all([
      apiFetch<Post[]>('/community/posts'),
      apiFetch<ProfResponse>('/professionals'),
    ]);
    setPosts(p);
    setProfs(pr);
  }, []);

  useEffect(() => {
    load().catch(() => {});
  }, [load]);

  const createPost = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiFetch('/community/posts', { method: 'POST', body: JSON.stringify(postForm) });
    setPostForm({ category: 'routine', title: '', body: '' });
    setNotice('Discussion posted. Please avoid sharing sensitive personal medical data publicly.');
    load();
  };

  const addComment = async (postId: string) => {
    const body = (commentText[postId] || '').trim();
    if (!body) return;
    await apiFetch(`/community/posts/${postId}/comments`, { method: 'POST', body: JSON.stringify({ body }) });
    setCommentText({ ...commentText, [postId]: '' });
    load();
  };

  const reportPost = async (postId: string) => {
    await apiFetch(`/community/posts/${postId}/report`, {
      method: 'POST',
      body: JSON.stringify({ reason: 'Potential misinformation or guideline concern' }),
    });
    setNotice('Reported to moderators for review.');
  };

  return (
    <div className="space-y-8">
      <div className="border-b border-line pb-5">
        <p className="text-xs font-semibold uppercase tracking-wider text-forest">Moderated Wellness Ecosystem</p>
        <h1 className="mt-1 font-serif text-3xl font-semibold text-ink">Community &amp; Professional Support</h1>
        <p className="mt-1 text-sm text-ink-secondary">
          Public discussions are strictly isolated from your private Digital Health Card and journal entries.
        </p>
      </div>

      {notice && <div className="rounded-md border border-status-success/30 bg-sage-light px-4 py-2.5 text-xs text-forest">{notice}</div>}

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <div className="space-y-6 lg:col-span-8">
          <form onSubmit={createPost} className="surface-card space-y-3 p-6">
            <h2 className="font-serif text-xl text-ink">Start a Wellness Discussion</h2>
            <div className="grid grid-cols-1 gap-3 sm:grid-cols-4">
              <select value={postForm.category} onChange={(e) => setPostForm({ ...postForm, category: e.target.value })} className="input-field text-xs">
                <option value="routine">Daily Routine</option>
                <option value="nutrition">Nutrition</option>
                <option value="fitness">Fitness &amp; Yoga</option>
                <option value="sleep">Sleep Habits</option>
                <option value="general">General Wellness</option>
              </select>
              <input required minLength={4} placeholder="Discussion title" value={postForm.title} onChange={(e) => setPostForm({ ...postForm, title: e.target.value })} className="input-field sm:col-span-3" />
            </div>
            <textarea required minLength={8} rows={3} placeholder="Share a habit tip or question (do not post private medical records or diagnoses)..." value={postForm.body} onChange={(e) => setPostForm({ ...postForm, body: e.target.value })} className="input-field" />
            <button type="submit" className="btn-primary py-2 px-4 text-xs">Publish Discussion</button>
          </form>

          {posts.map((p) => (
            <article key={p.id} className="surface-card p-6">
              <div className="flex items-start justify-between gap-2 text-xs text-ink-secondary">
                <span><strong className="text-ink">{p.author_display_name}</strong> · <span className="capitalize text-terracotta">{p.category}</span> · {formatIndianDate(p.created_at)}</span>
                <button type="button" onClick={() => reportPost(p.id)} className="inline-flex items-center gap-1 hover:text-status-error">
                  <Flag className="h-3 w-3" /> Report
                </button>
              </div>
              <h3 className="mt-2 font-serif text-xl text-ink">{p.title}</h3>
              <p className="mt-1.5 text-sm leading-relaxed text-ink-secondary">{p.body}</p>

              <div className="mt-4 space-y-2 border-t border-line pt-4">
                <p className="flex items-center gap-1.5 text-xs text-ink-secondary"><MessageCircle className="h-3.5 w-3.5" /> {p.comments.length} comment(s)</p>
                {p.comments.map((c) => (
                  <div key={c.id} className="rounded bg-ivory px-3 py-2 text-xs">
                    <strong className="text-ink">{c.author_display_name}:</strong> <span className="text-ink-secondary">{c.body}</span>
                  </div>
                ))}
                <div className="flex gap-2 pt-1">
                  <input
                    value={commentText[p.id] || ''}
                    onChange={(e) => setCommentText({ ...commentText, [p.id]: e.target.value })}
                    placeholder="Add a supportive reply..."
                    className="input-field py-1.5 text-xs"
                  />
                  <button type="button" onClick={() => addComment(p.id)} className="btn-secondary py-1.5 px-3 text-xs">Reply</button>
                </div>
              </div>
            </article>
          ))}
        </div>

        <aside id="professionals" className="lg:col-span-4">
          <section className="surface-card p-6">
            <div className="flex items-center gap-2 text-forest">
              <Stethoscope className="h-5 w-5" />
              <h2 className="font-serif text-xl text-ink">Professional Directory</h2>
            </div>
            <p className="mt-2 text-xs leading-relaxed text-ink-secondary">
              {profs?.notice || 'Telemedicine and payments remain disabled until healthcare professionals are verified.'}
            </p>
            {profs && profs.professionals.length === 0 ? (
              <div className="mt-4 rounded-md border border-dashed border-line bg-ivory p-4 text-xs text-ink-secondary">
                No verified healthcare professionals are listed yet. We never populate the platform with invented doctors.
              </div>
            ) : null}
          </section>
        </aside>
      </div>
    </div>
  );
}
