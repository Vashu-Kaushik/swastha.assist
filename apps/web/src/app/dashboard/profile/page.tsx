'use client';

import React, { useCallback, useEffect, useRef, useState } from 'react';
import Link from 'next/link';
import {
  Camera,
  Check,
  Edit3,
  FileHeart,
  MapPin,
  Trash2,
  Upload,
  X,
} from 'lucide-react';
import { useAuth } from '@/components/AuthProvider';
import { UserAvatar } from '@/components/UserAvatar';
import { apiFetch } from '@/lib/api';

interface SummarySnapshot {
  routine: { completed_count: number; total_count: number };
  hydration: { today_ml: number; goal_ml: number };
  latest_sleep: { duration_hours: number } | null;
  habit_consistency: { percentage: number | null };
}

interface CardSnapshot {
  profile: { blood_group: string | null; emergency_contact_name: string | null };
  allergies: { id: string; allergen: string }[];
  medications: { id: string; name: string }[];
}

const GOAL_OPTIONS = [
  'Improve daily routine',
  'Improve sleep',
  'Improve nutrition',
  'Improve fitness',
  'Manage stress',
  'Build healthy habits',
  'Maintain health records',
  'General wellness',
];

export default function InteractiveProfilePage() {
  const { user, refreshUser } = useAuth();
  const fileRef = useRef<HTMLInputElement>(null);
  const [dragging, setDragging] = useState(false);
  const [uploading, setUploading] = useState(false);
  const [editing, setEditing] = useState(false);
  const [saving, setSaving] = useState(false);
  const [msg, setMsg] = useState('');
  const [err, setErr] = useState('');
  const [summary, setSummary] = useState<SummarySnapshot | null>(null);
  const [card, setCard] = useState<CardSnapshot | null>(null);

  const [form, setForm] = useState({
    full_name: user?.full_name || '',
    age_years: user?.profile.age_years ? String(user.profile.age_years) : '',
    gender: user?.profile.gender || '',
    region: user?.profile.region || '',
    profession: user?.profile.profession || '',
    dietary_preference: user?.profile.dietary_preference || 'vegetarian',
    regional_cuisine: user?.profile.regional_cuisine || '',
    fitness_experience: user?.profile.fitness_experience || 'beginner',
    wake_time: user?.profile.wake_time || '06:30',
    bedtime: user?.profile.bedtime || '22:30',
    bio: user?.profile.bio || '',
    wellness_goals_json: user?.profile.wellness_goals_json || ([] as string[]),
  });

  const loadSnapshots = useCallback(async () => {
    try {
      const [s, c] = await Promise.all([
        apiFetch<SummarySnapshot>('/dashboard/summary'),
        apiFetch<CardSnapshot>('/health-records/card'),
      ]);
      setSummary(s);
      setCard(c);
    } catch {
      // ignore non-critical snapshot failure
    }
  }, []);

  useEffect(() => {
    loadSnapshots();
  }, [loadSnapshots]);

  useEffect(() => {
    if (!user) return;
    setForm({
      full_name: user.full_name || '',
      age_years: user.profile.age_years ? String(user.profile.age_years) : '',
      gender: user.profile.gender || '',
      region: user.profile.region || '',
      profession: user.profile.profession || '',
      dietary_preference: user.profile.dietary_preference || 'vegetarian',
      regional_cuisine: user.profile.regional_cuisine || '',
      fitness_experience: user.profile.fitness_experience || 'beginner',
      wake_time: user.profile.wake_time || '06:30',
      bedtime: user.profile.bedtime || '22:30',
      bio: user.profile.bio || '',
      wellness_goals_json: user.profile.wellness_goals_json || [],
    });
  }, [user]);

  const uploadPhoto = async (file: File) => {
    setErr('');
    setMsg('');
    if (!['image/png', 'image/jpeg', 'image/webp'].includes(file.type)) {
      setErr('Please select a PNG, JPG, JPEG, or WEBP image.');
      return;
    }
    if (file.size > 5 * 1024 * 1024) {
      setErr('Profile photo must be smaller than 5 MB.');
      return;
    }
    const fd = new FormData();
    fd.append('file', file);
    setUploading(true);
    try {
      await apiFetch('/profile/avatar', { method: 'POST', body: fd });
      await refreshUser();
      setMsg('Profile photo updated! It now appears across your dashboard and Digital Health Card.');
    } catch (e) {
      setErr(e instanceof Error ? e.message : 'Unable to upload photo.');
    } finally {
      setUploading(false);
    }
  };

  const removePhoto = async () => {
    setErr('');
    setMsg('');
    try {
      await apiFetch('/profile/avatar', { method: 'DELETE' });
      await refreshUser();
      setMsg('Profile photo removed.');
    } catch (e) {
      setErr(e instanceof Error ? e.message : 'Unable to remove photo.');
    }
  };

  const saveProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    setErr('');
    setMsg('');
    setSaving(true);
    try {
      await apiFetch('/profile', {
        method: 'PUT',
        body: JSON.stringify({
          full_name: form.full_name.trim() || undefined,
          age_years: form.age_years ? Number(form.age_years) : undefined,
          gender: form.gender || undefined,
          region: form.region.trim() || undefined,
          profession: form.profession.trim() || undefined,
          dietary_preference: form.dietary_preference || undefined,
          regional_cuisine: form.regional_cuisine.trim() || undefined,
          fitness_experience: form.fitness_experience || undefined,
          wake_time: form.wake_time || undefined,
          bedtime: form.bedtime || undefined,
          bio: form.bio.trim() || undefined,
          wellness_goals_json: form.wellness_goals_json,
        }),
      });
      await refreshUser();
      setEditing(false);
      setMsg('Profile details saved successfully.');
    } catch (e) {
      setErr(e instanceof Error ? e.message : 'Unable to save profile.');
    } finally {
      setSaving(false);
    }
  };

  const toggleGoal = (goal: string) => {
    setForm((prev) => ({
      ...prev,
      wellness_goals_json: prev.wellness_goals_json.includes(goal)
        ? prev.wellness_goals_json.filter((g) => g !== goal)
        : [...prev.wellness_goals_json, goal],
    }));
  };

  if (!user) return null;

  return (
    <div className="space-y-7">
      <div className="flex flex-col justify-between gap-4 border-b border-line pb-5 sm:flex-row sm:items-end">
        <div>
          <p className="text-xs font-semibold uppercase tracking-wider text-forest">Personal Identity</p>
          <h1 className="mt-1 font-serif text-3xl font-semibold text-ink">My Profile</h1>
          <p className="mt-1 text-sm text-ink-secondary">
            Upload your photo, personalize your bio and lifestyle details, and view your linked Health Card summary.
          </p>
        </div>
        <div className="flex flex-wrap gap-2">
          <Link href="/dashboard/health-card" className="btn-secondary py-2 px-3.5 text-xs">
            <FileHeart className="h-3.5 w-3.5" /> Open Health Card
          </Link>
          <button
            type="button"
            onClick={() => setEditing((v) => !v)}
            className={editing ? 'btn-secondary py-2 px-3.5 text-xs' : 'btn-primary py-2 px-3.5 text-xs'}
          >
            {editing ? <><X className="h-3.5 w-3.5" /> Cancel Edit</> : <><Edit3 className="h-3.5 w-3.5" /> Edit Profile</>}
          </button>
        </div>
      </div>

      {msg && <div className="rounded-md border border-status-success/30 bg-sage-light px-4 py-2.5 text-xs text-forest">{msg}</div>}
      {err && <div role="alert" className="rounded-md border border-status-error/30 bg-red-50 px-4 py-2.5 text-xs text-status-error">{err}</div>}

      {/* Interactive Profile Identity Card + Drag-and-Drop Photo */}
      <section className="surface-card overflow-hidden">
        <div className="h-24 bg-gradient-to-r from-forest via-forest-muted to-sage/80" />
        <div className="px-6 pb-6 sm:px-8">
          <div className="flex flex-col gap-5 sm:flex-row sm:items-end sm:justify-between">
            <div className="flex flex-col items-start gap-4 sm:flex-row sm:items-start">
              <div
                onDragOver={(e) => { e.preventDefault(); setDragging(true); }}
                onDragLeave={() => setDragging(false)}
                onDrop={(e) => {
                  e.preventDefault();
                  setDragging(false);
                  const f = e.dataTransfer.files?.[0];
                  if (f) uploadPhoto(f);
                }}
                className={`relative -mt-12 rounded-full p-1 transition-all ${
                  dragging ? 'bg-terracotta/30 ring-2 ring-terracotta' : 'bg-white'
                }`}
              >
                <UserAvatar name={user.full_name} avatarUrl={user.profile.avatar_url} size="xl" />
                <button
                  type="button"
                  onClick={() => fileRef.current?.click()}
                  disabled={uploading}
                  title="Upload profile photo"
                  className="absolute bottom-1 right-1 flex h-9 w-9 items-center justify-center rounded-full border-2 border-white bg-forest text-white transition-colors hover:bg-forest-hover"
                  aria-label="Upload profile photo"
                >
                  <Camera className="h-4 w-4" />
                </button>
                <input
                  ref={fileRef}
                  type="file"
                  accept="image/png,image/jpeg,image/webp"
                  className="hidden"
                  onChange={(e) => {
                    const f = e.target.files?.[0];
                    if (f) uploadPhoto(f);
                    e.target.value = '';
                  }}
                />
              </div>

              <div className="pt-3 sm:pt-4">
                <div className="flex flex-wrap items-center gap-2.5">
                  <h2 className="font-serif text-3xl font-semibold text-ink">{user.full_name}</h2>
                  {card?.profile.blood_group && (
                    <span className="rounded border border-terracotta/40 bg-terracotta-light px-2 py-0.5 text-xs font-semibold text-terracotta">
                      Blood Group {card.profile.blood_group}
                    </span>
                  )}
                </div>
                <p className="mt-1 flex flex-wrap items-center gap-x-3 gap-y-1 text-sm text-ink-secondary">
                  {user.profile.profession && <span>{user.profile.profession}</span>}
                  {user.profile.age_years && <span>· {user.profile.age_years} yrs</span>}
                  {user.profile.region && (
                    <span className="inline-flex items-center gap-1">
                      · <MapPin className="h-3.5 w-3.5" /> {user.profile.region}
                    </span>
                  )}
                </p>
              </div>
            </div>

            <div className="flex flex-wrap gap-2">
              <button
                type="button"
                onClick={() => fileRef.current?.click()}
                disabled={uploading}
                className="btn-secondary whitespace-nowrap py-2 px-3.5 text-xs"
              >
                <Upload className="h-3.5 w-3.5 shrink-0" /> {uploading ? 'Uploading...' : user.profile.avatar_url ? 'Change Photo' : 'Upload Photo'}
              </button>
              {user.profile.avatar_url && (
                <button
                  type="button"
                  onClick={removePhoto}
                  className="inline-flex items-center gap-1.5 rounded-md border border-status-error/30 bg-white px-3 py-2 text-xs font-medium text-status-error hover:bg-red-50"
                >
                  <Trash2 className="h-3.5 w-3.5" /> Remove
                </button>
              )}
            </div>
          </div>

          <p className="mt-5 max-w-2xl text-sm leading-relaxed text-ink-secondary">
            {user.profile.bio || 'Add a short personal wellness bio or intention using Edit Profile. Your photo is stored privately and only visible to your account.'}
          </p>
          <p className="mt-2 text-[11px] text-ink-secondary">
            Tip: You can drag and drop a photo directly onto your avatar circle. Accepted formats: PNG, JPG, JPEG, WEBP (max 5 MB).
          </p>
        </div>
      </section>

      {/* Edit Profile Form */}
      {editing && (
        <form onSubmit={saveProfile} className="surface-card space-y-5 p-6 lg:p-8">
          <h3 className="font-serif text-2xl text-ink">Update Profile Details</h3>
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
            <div>
              <label className="label-text">Full name</label>
              <input required value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} className="input-field" />
            </div>
            <div>
              <label className="label-text">Age (years)</label>
              <input type="number" min={5} max={120} value={form.age_years} onChange={(e) => setForm({ ...form, age_years: e.target.value })} className="input-field" />
            </div>
            <div>
              <label className="label-text">Gender (optional)</label>
              <select value={form.gender} onChange={(e) => setForm({ ...form, gender: e.target.value })} className="input-field">
                <option value="">Prefer not to say</option>
                <option value="female">Female</option>
                <option value="male">Male</option>
                <option value="other">Other</option>
              </select>
            </div>
            <div>
              <label className="label-text">Profession / Status</label>
              <input value={form.profession} onChange={(e) => setForm({ ...form, profession: e.target.value })} className="input-field" placeholder="e.g. Student, Engineer" />
            </div>
            <div>
              <label className="label-text">Region</label>
              <input value={form.region} onChange={(e) => setForm({ ...form, region: e.target.value })} className="input-field" placeholder="e.g. Delhi NCR, Pune" />
            </div>
            <div>
              <label className="label-text">Dietary preference</label>
              <select value={form.dietary_preference} onChange={(e) => setForm({ ...form, dietary_preference: e.target.value })} className="input-field">
                <option value="vegetarian">Vegetarian</option>
                <option value="vegan">Vegan</option>
                <option value="eggetarian">Eggetarian</option>
                <option value="non_vegetarian">Non-vegetarian</option>
                <option value="jain">Jain food</option>
                <option value="other">Other</option>
              </select>
            </div>
            <div>
              <label className="label-text">Fitness level</label>
              <select value={form.fitness_experience} onChange={(e) => setForm({ ...form, fitness_experience: e.target.value })} className="input-field">
                <option value="beginner">Beginner</option>
                <option value="intermediate">Intermediate</option>
                <option value="advanced">Advanced</option>
              </select>
            </div>
            <div>
              <label className="label-text">Wake-up time</label>
              <input type="time" value={form.wake_time} onChange={(e) => setForm({ ...form, wake_time: e.target.value })} className="input-field" />
            </div>
            <div>
              <label className="label-text">Bedtime</label>
              <input type="time" value={form.bedtime} onChange={(e) => setForm({ ...form, bedtime: e.target.value })} className="input-field" />
            </div>
          </div>

          <div>
            <label className="label-text">Personal wellness bio / intention</label>
            <textarea
              rows={3}
              maxLength={600}
              value={form.bio}
              onChange={(e) => setForm({ ...form, bio: e.target.value })}
              className="input-field"
              placeholder="e.g. Focused on calmer mornings, consistent home-cooked meals, and daily evening walks."
            />
          </div>

          <div>
            <p className="label-text">Active wellness goals</p>
            <div className="flex flex-wrap gap-2">
              {GOAL_OPTIONS.map((g) => {
                const selected = form.wellness_goals_json.includes(g);
                return (
                  <button
                    key={g}
                    type="button"
                    onClick={() => toggleGoal(g)}
                    className={`rounded-md border px-3 py-1.5 text-xs font-medium transition-colors ${
                      selected ? 'border-forest bg-forest-light text-forest' : 'border-line bg-white text-ink-secondary hover:text-ink'
                    }`}
                  >
                    {selected && <Check className="mr-1 inline h-3 w-3" />}
                    {g}
                  </button>
                );
              })}
            </div>
          </div>

          <div className="flex justify-end gap-2 border-t border-line pt-4">
            <button type="button" onClick={() => setEditing(false)} className="btn-secondary text-xs">Cancel</button>
            <button type="submit" disabled={saving} className="btn-primary text-xs">
              {saving ? 'Saving...' : 'Save Changes'}
            </button>
          </div>
        </form>
      )}

      {/* Live Wellness Snapshot + Preferences Grid */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <section className="surface-card p-6 lg:col-span-7">
          <h3 className="font-serif text-xl text-ink">Wellness Focus &amp; Lifestyle</h3>
          <dl className="mt-4 grid grid-cols-2 gap-4 text-sm sm:grid-cols-3">
            <div>
              <dt className="text-xs text-ink-secondary">Dietary preference</dt>
              <dd className="mt-0.5 font-medium capitalize text-ink">{user.profile.dietary_preference || 'Not set'}</dd>
            </div>
            <div>
              <dt className="text-xs text-ink-secondary">Fitness level</dt>
              <dd className="mt-0.5 font-medium capitalize text-ink">{user.profile.fitness_experience || 'Beginner'}</dd>
            </div>
            <div>
              <dt className="text-xs text-ink-secondary">Daily rhythm</dt>
              <dd className="mt-0.5 font-medium text-ink">
                {user.profile.wake_time && user.profile.bedtime ? `${user.profile.wake_time} – ${user.profile.bedtime}` : 'Not set'}
              </dd>
            </div>
          </dl>

          <div className="mt-5 border-t border-line pt-4">
            <p className="text-xs font-medium text-ink-secondary">Selected wellness goals</p>
            <div className="mt-2 flex flex-wrap gap-2">
              {(user.profile.wellness_goals_json || []).length === 0 ? (
                <p className="text-xs text-ink-secondary">No goals selected yet.</p>
              ) : (
                user.profile.wellness_goals_json?.map((g) => (
                  <span key={g} className="rounded bg-sage-light px-2.5 py-1 text-xs font-medium text-forest">{g}</span>
                ))
              )}
            </div>
          </div>
        </section>

        <section className="surface-card p-6 lg:col-span-5">
          <h3 className="font-serif text-xl text-ink">At a Glance (Real Logs)</h3>
          <div className="mt-4 grid grid-cols-2 gap-3 text-xs">
            <div className="rounded-md border border-line bg-ivory p-3.5">
              <p className="text-ink-secondary">Routine today</p>
              <p className="mt-1 font-serif text-xl text-ink">
                {summary ? `${summary.routine.completed_count}/${summary.routine.total_count}` : '—'}
              </p>
            </div>
            <div className="rounded-md border border-line bg-ivory p-3.5">
              <p className="text-ink-secondary">Habit consistency</p>
              <p className="mt-1 font-serif text-xl text-ink">
                {summary?.habit_consistency.percentage !== null && summary?.habit_consistency.percentage !== undefined
                  ? `${summary.habit_consistency.percentage}%`
                  : '—'}
              </p>
            </div>
            <div className="rounded-md border border-line bg-ivory p-3.5">
              <p className="text-ink-secondary">Allergies recorded</p>
              <p className="mt-1 font-serif text-xl text-ink">{card ? card.allergies.length : '—'}</p>
            </div>
            <div className="rounded-md border border-line bg-ivory p-3.5">
              <p className="text-ink-secondary">Medications listed</p>
              <p className="mt-1 font-serif text-xl text-ink">{card ? card.medications.length : '—'}</p>
            </div>
          </div>
          <p className="mt-4 text-[11px] text-ink-secondary">
            Account: {user.email} · {user.role}
          </p>
        </section>
      </div>
    </div>
  );
}
