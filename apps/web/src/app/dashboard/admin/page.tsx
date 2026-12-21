'use client';

import React, { useEffect, useState } from 'react';
import { Shield } from 'lucide-react';
import { apiFetch } from '@/lib/api';
import { formatIndianDate } from '@/lib/utils';

interface AdminOverview {
  privacy_boundary: string;
  counts: Record<string, number>;
  reports: { id: string; post_id: string; reason: string; status: string }[];
  audit_logs: { id: string; action: string; resource_type: string; created_at: string }[];
  integrations: {
    database: string;
    supabase_auth_storage: boolean;
    google_oauth: boolean;
    smtp_email: boolean;
    telemedicine_enabled: boolean;
    abdm_abha_integrated: boolean;
    ai: { active_provider: string; live_llm_enabled: boolean };
  };
}

export default function AdminPortalPage() {
  const [data, setData] = useState<AdminOverview | null>(null);
  const [err, setErr] = useState('');

  const load = () => {
    apiFetch<AdminOverview>('/admin/overview')
      .then(setData)
      .catch((e) => setErr(e instanceof Error ? e.message : 'Access denied.'));
  };

  useEffect(() => {
    load();
  }, []);

  const resolve = async (id: string) => {
    await apiFetch(`/admin/reports/${id}/resolve?hide_post=false`, { method: 'POST' });
    load();
  };

  if (err) {
    return (
      <div className="surface-card p-8 text-sm text-status-error">
        {err} — Administrator, moderator, or content editor role required.
      </div>
    );
  }
  if (!data) return <div className="text-sm text-ink-secondary">Loading admin overview...</div>;

  return (
    <div className="space-y-7">
      <div className="border-b border-line pb-5">
        <p className="inline-flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wider text-forest">
          <Shield className="h-3.5 w-3.5" /> Least-Privilege Administration
        </p>
        <h1 className="mt-1 font-serif text-3xl font-semibold text-ink">Admin Portal</h1>
        <p className="mt-1 text-xs text-ink-secondary">{data.privacy_boundary}</p>
      </div>

      <div className="grid grid-cols-2 gap-4 sm:grid-cols-3 lg:grid-cols-6">
        {Object.entries(data.counts).map(([k, v]) => (
          <div key={k} className="surface-card p-4">
            <p className="text-[11px] capitalize text-ink-secondary">{k.replace(/_/g, ' ')}</p>
            <p className="mt-1 font-serif text-2xl text-ink">{v}</p>
          </div>
        ))}
      </div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <section className="surface-card p-6">
          <h2 className="font-serif text-xl text-ink">Integration Status</h2>
          <ul className="mt-3 divide-y divide-line text-xs">
            <li className="flex justify-between py-2.5"><span>Database Engine</span><strong className="text-ink">{data.integrations.database}</strong></li>
            <li className="flex justify-between py-2.5"><span>AI Provider</span><strong className="text-ink">{data.integrations.ai.active_provider}</strong></li>
            <li className="flex justify-between py-2.5"><span>Supabase Auth &amp; Storage</span><strong>{data.integrations.supabase_auth_storage ? 'Configured' : 'Local fallback'}</strong></li>
            <li className="flex justify-between py-2.5"><span>Google OAuth</span><strong>{data.integrations.google_oauth ? 'Configured' : 'Unconfigured'}</strong></li>
            <li className="flex justify-between py-2.5"><span>SMTP Email</span><strong>{data.integrations.smtp_email ? 'Configured' : 'Unconfigured'}</strong></li>
            <li className="flex justify-between py-2.5"><span>Telemedicine / ABDM</span><strong>Disabled (pending verification)</strong></li>
          </ul>
        </section>

        <section className="surface-card p-6">
          <h2 className="font-serif text-xl text-ink">Moderation Queue</h2>
          {data.reports.length === 0 ? (
            <p className="mt-3 text-xs text-ink-secondary">No open community reports.</p>
          ) : (
            <ul className="mt-3 divide-y divide-line text-xs">
              {data.reports.map((r) => (
                <li key={r.id} className="flex items-center justify-between py-2.5">
                  <span>{r.reason}</span>
                  <button type="button" onClick={() => resolve(r.id)} className="text-forest hover:underline">Mark resolved</button>
                </li>
              ))}
            </ul>
          )}
        </section>
      </div>

      <section className="surface-card p-6">
        <h2 className="font-serif text-xl text-ink">Recent Security Audit Events</h2>
        <p className="text-xs text-ink-secondary">Metadata only — zero sensitive health record payloads logged.</p>
        <div className="mt-3 overflow-x-auto">
          <table className="w-full text-left text-xs">
            <thead className="border-b border-line text-ink-secondary">
              <tr>
                <th className="py-2 pr-4">Action</th>
                <th className="py-2 pr-4">Resource</th>
                <th className="py-2">Date</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-line">
              {data.audit_logs.map((l) => (
                <tr key={l.id}>
                  <td className="py-2 pr-4 font-mono text-ink">{l.action}</td>
                  <td className="py-2 pr-4 text-ink-secondary">{l.resource_type}</td>
                  <td className="py-2 text-ink-secondary">{formatIndianDate(l.created_at)}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
