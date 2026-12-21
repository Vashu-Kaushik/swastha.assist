'use client';

import React, { useCallback, useEffect, useState } from 'react';
import { useRouter } from 'next/navigation';
import { Download, Trash2, Users } from 'lucide-react';
import { useAuth } from '@/components/AuthProvider';
import { apiFetch } from '@/lib/api';

interface FamilyMember {
  id: string;
  member_name: string;
  relationship_label: string;
  age_group: string;
  status: string;
}

export default function SettingsPage() {
  const router = useRouter();
  const { user, refreshUser, logout, locale, setLocale, seniorMode, toggleSeniorMode } = useAuth();
  const [family, setFamily] = useState<FamilyMember[]>([]);
  const [familyForm, setFamilyForm] = useState({ member_name: '', relationship_label: 'Parent', member_email: '', is_dependent: false, age_group: 'adult' });
  const [aiConsent, setAiConsent] = useState(user?.preferences.ai_context_consent || false);
  const [hydrationGoal, setHydrationGoal] = useState(String(user?.preferences.daily_hydration_goal_ml || 2200));
  const [notice, setNotice] = useState('');

  const loadFamily = useCallback(async () => {
    const res = await apiFetch<{ members: FamilyMember[] }>('/family');
    setFamily(res.members);
  }, []);

  useEffect(() => {
    loadFamily().catch(() => {});
  }, [loadFamily]);

  const savePrefs = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiFetch('/profile', {
      method: 'PUT',
      body: JSON.stringify({ ai_context_consent: aiConsent, daily_hydration_goal_ml: Number(hydrationGoal) }),
    });
    await refreshUser();
    setNotice('Preferences updated.');
  };

  const addFamily = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiFetch('/family', { method: 'POST', body: JSON.stringify(familyForm) });
    setFamilyForm({ member_name: '', relationship_label: 'Parent', member_email: '', is_dependent: false, age_group: 'adult' });
    loadFamily();
  };

  const exportAccount = async () => {
    const data = await apiFetch('/auth/export-data');
    const blob = new Blob([JSON.stringify(data, null, 2)], { type: 'application/json' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'swastha-assist-account-export.json';
    a.click();
    URL.revokeObjectURL(url);
  };

  const deleteAccount = async () => {
    if (!confirm('Permanently delete your account and all associated records? This cannot be undone.')) return;
    await apiFetch('/auth/account', { method: 'DELETE' });
    await logout();
    router.push('/');
  };

  return (
    <div className="space-y-8">
      <div className="border-b border-line pb-5">
        <p className="text-xs font-semibold uppercase tracking-wider text-forest">Account &amp; Privacy</p>
        <h1 className="mt-1 font-serif text-3xl font-semibold text-ink">Settings</h1>
      </div>

      {notice && <div className="rounded-md border border-status-success/30 bg-sage-light px-4 py-2.5 text-xs text-forest">{notice}</div>}

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-2">
        <form onSubmit={savePrefs} className="surface-card space-y-4 p-6">
          <h2 className="font-serif text-xl text-ink">Accessibility &amp; Wellness Preferences</h2>
          <div className="flex items-center justify-between border-b border-line py-2 text-sm">
            <span>Display language</span>
            <button type="button" onClick={() => setLocale(locale === 'en' ? 'hi' : 'en')} className="btn-secondary py-1 px-3 text-xs">
              {locale === 'en' ? 'English → हिंदी' : 'हिंदी → English'}
            </button>
          </div>
          <label className="flex items-center justify-between border-b border-line py-2 text-sm">
            <span>Senior-friendly larger typography (A+)</span>
            <input type="checkbox" checked={seniorMode} onChange={toggleSeniorMode} />
          </label>
          <label className="flex items-center justify-between border-b border-line py-2 text-sm">
            <span>Allow Swastha AI to read my basic profile preferences</span>
            <input type="checkbox" checked={aiConsent} onChange={(e) => setAiConsent(e.target.checked)} />
          </label>
          <div>
            <label className="label-text">Daily hydration goal (ml)</label>
            <input type="number" min={500} max={6000} step={100} value={hydrationGoal} onChange={(e) => setHydrationGoal(e.target.value)} className="input-field max-w-xs" />
          </div>
          <button type="submit" className="btn-primary py-2 px-4 text-xs">Save Preferences</button>
        </form>

        {/* Family & Caregiver Access */}
        <section id="family" className="surface-card space-y-4 p-6">
          <h2 className="flex items-center gap-2 font-serif text-xl text-ink"><Users className="h-5 w-5 text-forest" /> Family &amp; Caregivers</h2>
          <p className="text-xs text-ink-secondary">Adult family members retain full control over their private records and mental wellness journals.</p>
          <form onSubmit={addFamily} className="grid grid-cols-1 gap-2 sm:grid-cols-2">
            <input required placeholder="Member name" value={familyForm.member_name} onChange={(e) => setFamilyForm({ ...familyForm, member_name: e.target.value })} className="input-field text-xs" />
            <input required placeholder="Relationship (e.g. Mother)" value={familyForm.relationship_label} onChange={(e) => setFamilyForm({ ...familyForm, relationship_label: e.target.value })} className="input-field text-xs" />
            <button type="submit" className="btn-secondary sm:col-span-2 py-2 text-xs">Invite / Add Family Member</button>
          </form>
          <ul className="divide-y divide-line text-xs">
            {family.map((m) => (
              <li key={m.id} className="flex items-center justify-between py-2.5">
                <span><strong className="text-ink">{m.member_name}</strong> ({m.relationship_label}) · {m.status}</span>
                <button type="button" onClick={() => apiFetch(`/family/${m.id}`, { method: 'DELETE' }).then(loadFamily)} className="text-status-error hover:underline">Revoke</button>
              </li>
            ))}
          </ul>
        </section>
      </div>

      {/* Data Export & Account Deletion */}
      <section className="surface-card flex flex-col justify-between gap-4 p-6 sm:flex-row sm:items-center">
        <div>
          <h2 className="font-serif text-xl text-ink">Your Data &amp; Account Control</h2>
          <p className="text-xs text-ink-secondary">Export all records stored under {user?.email} as JSON, or permanently delete your account.</p>
        </div>
        <div className="flex flex-wrap gap-3">
          <button type="button" onClick={exportAccount} className="btn-secondary text-xs">
            <Download className="h-3.5 w-3.5" /> Export My Data (JSON)
          </button>
          <button type="button" onClick={deleteAccount} className="inline-flex items-center gap-1.5 rounded-md border border-status-error/40 bg-red-50 px-4 py-2 text-xs font-medium text-status-error hover:bg-red-100">
            <Trash2 className="h-3.5 w-3.5" /> Delete Account
          </button>
        </div>
      </section>
    </div>
  );
}
