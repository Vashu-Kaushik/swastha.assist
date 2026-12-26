'use client';

import React, { useCallback, useEffect, useRef, useState } from 'react';
import { useRouter } from 'next/navigation';
import { BookOpen, CheckCircle2, Plus, Search, Send, ShieldAlert, ThumbsDown, ThumbsUp, Trash2 } from 'lucide-react';
import { apiFetch } from '@/lib/api';

interface AIStatus {
  active_provider: string;
  live_llm_enabled: boolean;
  rag_mode: string;
}

interface ChatMessage {
  id: string;
  role: 'user' | 'assistant';
  content: string;
  provider_used?: string;
  is_safety_escalation?: boolean;
  sources?: { title: string; source_org: string }[];
  proposed_action?: { action_type: string; label: string; description: string; requires_confirmation: boolean; payload: Record<string, unknown> } | null;
  feedback?: string | null;
}

interface Conversation {
  id: string;
  title: string;
  messages: ChatMessage[];
}

const SUGGESTIONS = [
  'Suggest a Satvic smoothie or soup recipe I can log',
  'Give me a summary of my wellness progress today',
  'Please log 250 ml water for me',
  'Build a university student daily routine',
  'How can I improve my sleep habits?',
  'How do Satvik, Rajsik, and Tamsik differ from nutrition science?',
  'What does Charaka Samhita suggest for the current season (Ritucharya)?',
  'Tell me about Viruddha Ahara food pairings like milk and sour fruit',
];

export default function SwasthaAIPage() {
  const router = useRouter();
  const [status, setStatus] = useState<AIStatus | null>(null);
  const [conversations, setConversations] = useState<Conversation[]>([]);
  const [activeId, setActiveId] = useState<string | null>(null);
  const [input, setInput] = useState('');
  const [searchConv, setSearchConv] = useState('');
  const [useContext, setUseContext] = useState(false);
  const [sending, setSending] = useState(false);
  const [notice, setNotice] = useState('');
  const [error, setError] = useState('');
  const [appliedActions, setAppliedActions] = useState<Record<string, { message: string; href?: string }>>({});
  const initializedRef = useRef(false);

  const load = useCallback(async () => {
    const [st, convs] = await Promise.all([
      apiFetch<AIStatus>('/assistant/status'),
      apiFetch<Conversation[]>('/assistant/conversations'),
    ]);
    setStatus(st);
    setConversations(convs);
    if (!initializedRef.current) {
      initializedRef.current = true;
      if (convs.length > 0) setActiveId(convs[0].id);
    }
  }, []);

  useEffect(() => {
    load().catch(() => {});
  }, [load]);

  const active = conversations.find((c) => c.id === activeId) || null;
  const visibleConversations = conversations.filter((c) =>
    !searchConv.trim() || c.title.toLowerCase().includes(searchConv.trim().toLowerCase())
  );

  const sendMessage = async (textToSend?: string) => {
    const msg = (textToSend ?? input).trim();
    if (!msg) return;
    setSending(true);
    setError('');
    setInput('');
    try {
      const res = await apiFetch<{ conversation_id: string }>('/assistant/chat', {
        method: 'POST',
        body: JSON.stringify({ conversation_id: activeId, message: msg, use_personal_context: useContext }),
      });
      setActiveId(res.conversation_id);
      await load();
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not send message right now.');
    } finally {
      setSending(false);
    }
  };

  const confirmAction = async (msgId: string, action: NonNullable<ChatMessage['proposed_action']>) => {
    if (action.action_type === 'navigate' && typeof action.payload?.href === 'string') {
      router.push(action.payload.href);
      return;
    }
    setError('');
    try {
      const res = await apiFetch<{ message: string; href?: string }>('/assistant/confirm-action', {
        method: 'POST',
        body: JSON.stringify({ action_type: action.action_type, payload: action.payload }),
      });
      setNotice(res.message);
      setAppliedActions((prev) => ({ ...prev, [msgId]: res }));
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Could not apply action.');
    }
  };

  const sendFeedback = async (msgId: string, fb: 'helpful' | 'not_helpful') => {
    await apiFetch(`/assistant/messages/${msgId}/feedback`, { method: 'POST', body: JSON.stringify({ feedback: fb }) });
    load();
  };

  const deleteConv = async (id: string) => {
    await apiFetch(`/assistant/conversations/${id}`, { method: 'DELETE' });
    if (activeId === id) setActiveId(null);
    load();
  };

  return (
    <div className="space-y-5">
      <div className="flex flex-col justify-between gap-3 border-b border-line pb-4 sm:flex-row sm:items-end">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-forest">Grounded Wellness Guide</p>
          <h1 className="mt-1 font-serif text-3xl font-semibold text-ink">Swastha AI</h1>
        </div>
        {status && (
          <div className="rounded-md border border-line bg-white px-3 py-1.5 text-xs text-ink-secondary">
            Engine:{' '}
            <strong className="text-ink">
              {status.live_llm_enabled ? status.active_provider : 'Deterministic Rule-Based Fallback (No LLM Key Configured)'}
            </strong>
          </div>
        )}
      </div>

      {notice && <div className="rounded-md border border-status-success/30 bg-sage-light px-4 py-2 text-xs text-forest">{notice}</div>}
      {error && <div className="rounded-md border border-status-error/30 bg-red-50 px-4 py-2 text-xs text-status-error">{error}</div>}

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        {/* Conversation Sidebar */}
        <aside className="surface-card flex flex-col p-4 lg:col-span-3">
          <button type="button" onClick={() => setActiveId(null)} className="btn-secondary w-full whitespace-nowrap py-2 px-3 text-xs">
            <Plus className="h-3.5 w-3.5 shrink-0" /> New Chat
          </button>
          <div className="relative mt-3">
            <Search className="pointer-events-none absolute left-2.5 top-2 h-3.5 w-3.5 text-ink-secondary" />
            <input
              value={searchConv}
              onChange={(e) => setSearchConv(e.target.value)}
              placeholder="Search chats..."
              className="input-field !pl-8 py-1.5 text-xs"
            />
          </div>
          <div className="mt-3 space-y-1.5 flex-1">
            {visibleConversations.length === 0 ? (
              <p className="text-xs text-ink-secondary px-1">No conversations yet.</p>
            ) : (
              visibleConversations.map((c) => (
                <div
                  key={c.id}
                  className={`flex items-center justify-between gap-1 rounded-md px-2.5 py-2 text-xs ${
                    activeId === c.id ? 'bg-forest-light text-forest font-medium' : 'hover:bg-ivory text-ink-secondary'
                  }`}
                >
                  <button type="button" onClick={() => setActiveId(c.id)} className="truncate flex-1 text-left">
                    {c.title}
                  </button>
                  <button type="button" onClick={() => deleteConv(c.id)} className="hover:text-status-error" aria-label="Delete conversation">
                    <Trash2 className="h-3 w-3" />
                  </button>
                </div>
              ))
            )}
          </div>
          <label className="mt-4 flex items-start gap-2 border-t border-line pt-3 text-[11px] text-ink-secondary">
            <input type="checkbox" checked={useContext} onChange={(e) => setUseContext(e.target.checked)} className="mt-0.5" />
            <span>Share my basic preferences (requires consent in Settings)</span>
          </label>
        </aside>

        {/* Main Chat Area */}
        <section className="surface-card flex min-h-[520px] flex-col p-5 lg:col-span-9">
          <div className="flex-1 space-y-4 overflow-y-auto pb-4">
            {!active || active.messages.length === 0 ? (
              <div className="py-10">
                <p className="font-serif text-2xl text-ink">How can I help with your wellness today?</p>
                <p className="mt-1 text-xs text-ink-secondary">
                  Educational wellness support grounded in Swastha Assist&apos;s library. Cannot diagnose or prescribe.
                </p>
                <div className="mt-6 grid grid-cols-1 gap-2.5 sm:grid-cols-2">
                  {SUGGESTIONS.map((s) => (
                    <button
                      key={s}
                      type="button"
                      onClick={() => sendMessage(s)}
                      className="rounded-md border border-line bg-ivory/70 px-4 py-3 text-left text-xs text-ink hover:border-forest hover:bg-white"
                    >
                      {s}
                    </button>
                  ))}
                </div>
              </div>
            ) : (
              active.messages.map((m) => (
                <div key={m.id} className={`flex flex-col ${m.role === 'user' ? 'items-end' : 'items-start'}`}>
                  <div
                    className={`max-w-2xl rounded-lg border px-4 py-3 text-sm leading-relaxed whitespace-pre-line ${
                      m.role === 'user'
                        ? 'border-forest bg-forest text-white'
                        : m.is_safety_escalation
                        ? 'border-status-error/40 bg-red-50 text-ink'
                        : 'border-line bg-ivory/60 text-ink'
                    }`}
                  >
                    {m.is_safety_escalation && (
                      <p className="mb-1.5 flex items-center gap-1.5 text-xs font-semibold text-status-error">
                        <ShieldAlert className="h-4 w-4" /> Safety Escalation
                      </p>
                    )}
                    {m.content.replace(/\*\*/g, '').replace(/\*/g, '')}

                    {m.sources && m.sources.length > 0 && (
                      <div className="mt-3 border-t border-line pt-2 text-[11px] text-ink-secondary">
                        <p className="flex items-center gap-1 font-medium"><BookOpen className="h-3 w-3" /> Retrieved Sources:</p>
                        {m.sources.map((s, idx) => (
                          <p key={idx}>• {s.title} ({s.source_org})</p>
                        ))}
                      </div>
                    )}

                    {m.proposed_action && (
                      <div className="mt-3 rounded border border-forest/30 bg-white p-3 text-xs">
                        <p className="font-semibold text-forest">{m.proposed_action.label}</p>
                        <p className="mt-0.5 text-ink-secondary">{m.proposed_action.description}</p>
                        {appliedActions[m.id] ? (
                          <div className="mt-2 flex flex-wrap items-center gap-3">
                            <span className="inline-flex items-center gap-1 font-semibold text-status-success">
                              <CheckCircle2 className="h-3.5 w-3.5" /> Applied
                            </span>
                            {appliedActions[m.id].href && (
                              <button
                                type="button"
                                onClick={() => router.push(appliedActions[m.id].href!)}
                                className="font-semibold text-forest underline"
                              >
                                Open →
                              </button>
                            )}
                          </div>
                        ) : (
                          <button
                            type="button"
                            onClick={() => confirmAction(m.id, m.proposed_action!)}
                            className="btn-primary mt-2 py-1.5 px-3 text-xs"
                          >
                            {m.proposed_action.action_type === 'navigate' ? 'Open →' : 'Confirm & Apply'}
                          </button>
                        )}
                      </div>
                    )}
                  </div>

                  {m.role === 'assistant' && (
                    <div className="mt-1 flex items-center gap-3 text-[11px] text-ink-secondary px-1">
                      <span>{m.provider_used || 'assistant'}</span>
                      <button type="button" onClick={() => sendFeedback(m.id, 'helpful')} className={m.feedback === 'helpful' ? 'text-forest' : ''} aria-label="Mark helpful">
                        <ThumbsUp className="h-3 w-3" />
                      </button>
                      <button type="button" onClick={() => sendFeedback(m.id, 'not_helpful')} className={m.feedback === 'not_helpful' ? 'text-status-error' : ''} aria-label="Mark not helpful">
                        <ThumbsDown className="h-3 w-3" />
                      </button>
                    </div>
                  )}
                </div>
              ))
            )}
          </div>

          <form
            onSubmit={(e) => {
              e.preventDefault();
              sendMessage();
            }}
            className="flex gap-2 border-t border-line pt-4"
          >
            <input
              value={input}
              onChange={(e) => setInput(e.target.value)}
              placeholder="Ask about routines, Indian nutrition, sleep habits, or navigating the app..."
              className="input-field flex-1"
            />
            <button type="submit" disabled={sending || !input.trim()} className="btn-primary px-4">
              <Send className="h-4 w-4" />
            </button>
          </form>
        </section>
      </div>
    </div>
  );
}
