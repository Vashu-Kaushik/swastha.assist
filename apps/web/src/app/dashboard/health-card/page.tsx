'use client';

import React, { useCallback, useEffect, useRef, useState } from 'react';
import { Camera, Download, FileUp, Lock, Printer, Share2, Trash2 } from 'lucide-react';
import { API_BASE, apiFetch } from '@/lib/api';
import { formatIndianDate } from '@/lib/utils';
import { UserAvatar } from '@/components/UserAvatar';
import { useAuth } from '@/components/AuthProvider';
import { AIRecommendationCard } from '@/components/AIRecommendationCard';

interface HealthCardData {
  abdm_notice: string;
  profile: {
    full_name: string;
    age_years: number | null;
    gender: string | null;
    avatar_url: string | null;
    blood_group: string | null;
    height_cm: number | null;
    weight_kg: number | null;
    emergency_contact_name: string | null;
    emergency_contact_relation: string | null;
    emergency_contact_phone: string | null;
  };
  allergies: { id: string; allergen: string; severity: string }[];
  conditions: { id: string; condition_name: string; status: string }[];
  medications: { id: string; name: string; dosage_note: string | null; schedule_note: string | null }[];
  measurements: {
    id: string;
    measurement_type: string;
    value_primary: number;
    value_secondary: number | null;
    unit: string;
    verified_clinically: boolean;
    measured_at: string;
  }[];
  documents: {
    id: string;
    title: string;
    category: string;
    original_filename: string;
    file_size_bytes: number;
    created_at: string;
  }[];
  shares: {
    id: string;
    recipient_label: string;
    expires_at: string;
    revoked_at: string | null;
  }[];
  timeline: { kind: string; date: string; title: string; meta: string }[];
}

export default function HealthCardPage() {
  const { refreshUser } = useAuth();
  const photoInputRef = useRef<HTMLInputElement>(null);
  const [uploadingPhoto, setUploadingPhoto] = useState(false);
  const [data, setData] = useState<HealthCardData | null>(null);
  const [profileForm, setProfileForm] = useState({ blood_group: '', height_cm: '', weight_kg: '', emergency_contact_name: '', emergency_contact_phone: '' });
  const [measForm, setMeasForm] = useState({ measurement_type: 'blood_pressure', value_primary: '', value_secondary: '', unit: 'mmHg' });
  const [medName, setMedName] = useState('');
  const [allergyName, setAllergyName] = useState('');
  const [docFile, setDocFile] = useState<File | null>(null);
  const [docTitle, setDocTitle] = useState('');
  const [docCategory, setDocCategory] = useState('lab_report');
  const [shareRecipient, setShareRecipient] = useState('');
  const [shareTokenOnce, setShareTokenOnce] = useState('');
  const [statusMsg, setStatusMsg] = useState('');
  const [errMsg, setErrMsg] = useState('');

  const load = useCallback(async () => {
    const res = await apiFetch<HealthCardData>('/health-records/card');
    setData(res);
    setProfileForm({
      blood_group: res.profile.blood_group || '',
      height_cm: res.profile.height_cm ? String(res.profile.height_cm) : '',
      weight_kg: res.profile.weight_kg ? String(res.profile.weight_kg) : '',
      emergency_contact_name: res.profile.emergency_contact_name || '',
      emergency_contact_phone: res.profile.emergency_contact_phone || '',
    });
  }, []);

  useEffect(() => {
    load().catch(() => {});
  }, [load]);

  const saveProfile = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiFetch('/health-records/profile', {
      method: 'PUT',
      body: JSON.stringify({
        blood_group: profileForm.blood_group || undefined,
        height_cm: profileForm.height_cm ? Number(profileForm.height_cm) : undefined,
        weight_kg: profileForm.weight_kg ? Number(profileForm.weight_kg) : undefined,
        emergency_contact_name: profileForm.emergency_contact_name || undefined,
        emergency_contact_phone: profileForm.emergency_contact_phone || undefined,
      }),
    });
    setStatusMsg('Health card profile saved.');
    load();
  };

  const addMeasurement = async (e: React.FormEvent) => {
    e.preventDefault();
    await apiFetch('/health-records/measurements', {
      method: 'POST',
      body: JSON.stringify({
        measurement_type: measForm.measurement_type,
        value_primary: Number(measForm.value_primary),
        value_secondary: measForm.value_secondary ? Number(measForm.value_secondary) : undefined,
        unit: measForm.unit,
      }),
    });
    setMeasForm({ ...measForm, value_primary: '', value_secondary: '' });
    setStatusMsg('Measurement recorded (labeled user-entered).');
    load();
  };

  const uploadDoc = async (e: React.FormEvent) => {
    e.preventDefault();
    setErrMsg('');
    if (!docFile || !docTitle.trim()) return;
    const fd = new FormData();
    fd.append('file', docFile);
    fd.append('title', docTitle.trim());
    fd.append('category', docCategory);
    try {
      await apiFetch('/documents/upload', { method: 'POST', body: fd });
      setDocTitle('');
      setDocFile(null);
      setStatusMsg('Document securely uploaded to your private vault.');
      load();
    } catch (err) {
      setErrMsg(err instanceof Error ? err.message : 'Upload failed.');
    }
  };

  const downloadDoc = async (docId: string) => {
    const res = await apiFetch<{ download_path: string }>(`/documents/${docId}/signed-url`);
    const origin = API_BASE.replace(/\/api\/v1\/?$/, '');
    window.open(`${origin}${res.download_path}`, '_blank', 'noopener,noreferrer');
  };

  const deleteDoc = async (docId: string) => {
    await apiFetch(`/documents/${docId}`, { method: 'DELETE' });
    load();
  };

  const createShare = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!shareRecipient.trim()) return;
    const res = await apiFetch<{ share_token_once: string }>('/sharing', {
      method: 'POST',
      body: JSON.stringify({
        recipient_label: shareRecipient.trim(),
        selected_document_ids: data?.documents.map((d) => d.id) || [],
        include_profile_summary: true,
        include_measurements: true,
        consent_confirmed: true,
        expires_in_hours: 24,
      }),
    });
    setShareTokenOnce(res.share_token_once);
    setShareRecipient('');
    load();
  };

  const uploadCardPhoto = async (file: File) => {
    setErrMsg('');
    if (!['image/png', 'image/jpeg', 'image/webp'].includes(file.type)) {
      setErrMsg('Please choose a PNG, JPG, JPEG, or WEBP image.');
      return;
    }
    if (file.size > 5 * 1024 * 1024) {
      setErrMsg('Profile photo must be under 5 MB.');
      return;
    }
    const fd = new FormData();
    fd.append('file', file);
    setUploadingPhoto(true);
    try {
      await apiFetch('/profile/avatar', { method: 'POST', body: fd });
      await Promise.all([load(), refreshUser()]);
      setStatusMsg('Health Card photo updated.');
    } catch (err) {
      setErrMsg(err instanceof Error ? err.message : 'Unable to upload photo.');
    } finally {
      setUploadingPhoto(false);
    }
  };

  const revokeShare = async (shareId: string) => {
    await apiFetch(`/sharing/${shareId}/revoke`, { method: 'POST' });
    load();
  };

  if (!data) return <div className="text-sm text-ink-secondary">Loading Digital Health Card...</div>;

  return (
    <div className="space-y-8">
      <div className="flex flex-col justify-between gap-4 border-b border-line pb-5 sm:flex-row sm:items-end">
        <div>
          <p className="inline-flex items-center gap-1.5 text-xs font-semibold uppercase tracking-wider text-forest">
            <Lock className="h-3.5 w-3.5" /> Private Vault · No Public QR Codes
          </p>
          <h1 className="mt-1 font-serif text-3xl font-semibold text-ink">Digital Health Card</h1>
          <p className="mt-1 text-xs text-ink-secondary">{data.abdm_notice}</p>
        </div>
        <button type="button" onClick={() => window.print()} className="no-print btn-secondary py-2 px-3.5 text-xs">
          <Printer className="h-3.5 w-3.5" /> Print / Save PDF
        </button>
      </div>

      {statusMsg && <div className="no-print rounded-md border border-status-success/30 bg-sage-light px-4 py-2.5 text-xs text-forest">{statusMsg}</div>}
      {errMsg && <div className="no-print rounded-md border border-status-error/30 bg-red-50 px-4 py-2.5 text-xs text-status-error">{errMsg}</div>}

      {/* AI Health Profile Summary (Non-Clinical) */}
      <AIRecommendationCard
        domain="health_card"
        heading="Swastha AI · Personal Health Summary (Non-Clinical)"
        className="no-print"
      />

      {/* Printable Digital Health Card Identity Banner with Photo */}
      <section className="surface-card overflow-hidden border-forest/25">
        <div className="flex flex-col gap-6 bg-forest p-6 text-ivory sm:flex-row sm:items-center sm:justify-between sm:p-7">
          <div className="flex flex-col items-start gap-5 sm:flex-row sm:items-center">
            <div className="relative">
              <UserAvatar
                name={data.profile.full_name}
                avatarUrl={data.profile.avatar_url}
                size="lg"
                shape="rounded"
                className="border-ivory/30 bg-ivory/15 text-ivory"
              />
              <button
                type="button"
                onClick={() => photoInputRef.current?.click()}
                disabled={uploadingPhoto}
                title="Upload Health Card photo"
                className="no-print absolute -bottom-2 -right-2 flex h-8 w-8 items-center justify-center rounded-full border-2 border-forest bg-terracotta text-white hover:opacity-90"
                aria-label="Upload Health Card photo"
              >
                <Camera className="h-3.5 w-3.5" />
              </button>
              <input
                ref={photoInputRef}
                type="file"
                accept="image/png,image/jpeg,image/webp"
                className="hidden"
                onChange={(e) => {
                  const f = e.target.files?.[0];
                  if (f) uploadCardPhoto(f);
                  e.target.value = '';
                }}
              />
            </div>

            <div>
              <p className="text-[11px] font-semibold uppercase tracking-[0.14em] text-ivory/70">
                Swastha Assist · Digital Health Card
              </p>
              <h2 className="mt-1 font-serif text-2xl font-semibold text-ivory sm:text-3xl">
                {data.profile.full_name}
              </h2>
              <p className="mt-1 text-xs text-ivory/80">
                {data.profile.age_years ? `${data.profile.age_years} yrs` : 'Age not set'}
                {data.profile.gender ? ` · ${data.profile.gender}` : ''}
                {data.profile.height_cm ? ` · ${data.profile.height_cm} cm` : ''}
                {data.profile.weight_kg ? ` · ${data.profile.weight_kg} kg` : ''}
              </p>
              <button
                type="button"
                onClick={() => photoInputRef.current?.click()}
                disabled={uploadingPhoto}
                className="no-print mt-2.5 text-xs font-medium text-ivory underline underline-offset-2 hover:text-white"
              >
                {uploadingPhoto ? 'Uploading photo...' : data.profile.avatar_url ? 'Change photo' : 'Upload profile photo'}
              </button>
            </div>
          </div>

          <div className="flex flex-wrap gap-3 sm:flex-col sm:items-end">
            <div className="rounded-md border border-ivory/25 bg-ivory/10 px-4 py-2 text-center">
              <p className="text-[10px] uppercase tracking-wider text-ivory/70">Blood Group</p>
              <p className="font-serif text-2xl text-ivory">{data.profile.blood_group || '—'}</p>
            </div>
            {data.profile.emergency_contact_name && (
              <p className="text-right text-xs text-ivory/80">
                Emergency: <strong className="text-ivory">{data.profile.emergency_contact_name}</strong>
                {data.profile.emergency_contact_phone ? ` (${data.profile.emergency_contact_phone})` : ''}
              </p>
            )}
          </div>
        </div>
      </section>

      {/* Core Profile Summary + Quick Edit */}
      <div className="grid grid-cols-1 gap-6 lg:grid-cols-12">
        <form onSubmit={saveProfile} className="surface-card space-y-4 p-6 lg:col-span-6">
          <h2 className="font-serif text-xl text-ink">Personal Health Profile</h2>
          <div className="grid grid-cols-2 gap-3 sm:grid-cols-3">
            <div>
              <label className="label-text">Blood group</label>
              <input value={profileForm.blood_group} onChange={(e) => setProfileForm({ ...profileForm, blood_group: e.target.value })} className="input-field" placeholder="e.g. B+" />
            </div>
            <div>
              <label className="label-text">Height (cm)</label>
              <input type="number" value={profileForm.height_cm} onChange={(e) => setProfileForm({ ...profileForm, height_cm: e.target.value })} className="input-field" />
            </div>
            <div>
              <label className="label-text">Weight (kg)</label>
              <input type="number" value={profileForm.weight_kg} onChange={(e) => setProfileForm({ ...profileForm, weight_kg: e.target.value })} className="input-field" />
            </div>
          </div>
          <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
            <div>
              <label className="label-text">Emergency contact</label>
              <input value={profileForm.emergency_contact_name} onChange={(e) => setProfileForm({ ...profileForm, emergency_contact_name: e.target.value })} className="input-field" placeholder="Name" />
            </div>
            <div>
              <label className="label-text">Emergency phone</label>
              <input value={profileForm.emergency_contact_phone} onChange={(e) => setProfileForm({ ...profileForm, emergency_contact_phone: e.target.value })} className="input-field" placeholder="+91..." />
            </div>
          </div>
          <button type="submit" className="no-print btn-primary py-2 px-4 text-xs">Update Health Profile</button>
        </form>

        {/* Allergies & Medications */}
        <div className="surface-card space-y-5 p-6 lg:col-span-6">
          <div>
            <h2 className="font-serif text-xl text-ink">Allergies &amp; Medications</h2>
            <div className="mt-3 flex flex-wrap gap-2">
              {data.allergies.map((a) => (
                <span key={a.id} className="inline-flex items-center gap-1.5 rounded border border-status-warning/30 bg-terracotta-light px-2.5 py-1 text-xs text-ink">
                  {a.allergen}
                  <button type="button" onClick={() => apiFetch(`/health-records/allergies/${a.id}`, { method: 'DELETE' }).then(load)} className="no-print text-ink-secondary hover:text-status-error">×</button>
                </span>
              ))}
              {data.allergies.length === 0 && <p className="text-xs text-ink-secondary">No allergies listed.</p>}
            </div>
            <div className="no-print mt-2.5 flex gap-2">
              <input value={allergyName} onChange={(e) => setAllergyName(e.target.value)} placeholder="Add allergy..." className="input-field py-1.5 text-xs" />
              <button
                type="button"
                onClick={() => {
                  if (!allergyName.trim()) return;
                  apiFetch('/health-records/allergies', { method: 'POST', body: JSON.stringify({ name: allergyName }) }).then(() => { setAllergyName(''); load(); });
                }}
                className="btn-secondary py-1.5 px-3 text-xs"
              >
                Add
              </button>
            </div>
          </div>

          <div className="border-t border-line pt-4">
            <p className="text-xs font-semibold uppercase tracking-wider text-ink-secondary">Current Medications</p>
            <ul className="mt-2 space-y-1.5 text-xs">
              {data.medications.map((m) => (
                <li key={m.id} className="flex items-center justify-between rounded border border-line bg-ivory px-3 py-2">
                  <span>{m.name} {m.dosage_note ? `— ${m.dosage_note}` : ''}</span>
                  <button type="button" onClick={() => apiFetch(`/health-records/medications/${m.id}`, { method: 'DELETE' }).then(load)} className="no-print text-ink-secondary hover:text-status-error">×</button>
                </li>
              ))}
            </ul>
            <div className="no-print mt-2.5 flex gap-2">
              <input value={medName} onChange={(e) => setMedName(e.target.value)} placeholder="Add medication note..." className="input-field py-1.5 text-xs" />
              <button
                type="button"
                onClick={() => {
                  if (!medName.trim()) return;
                  apiFetch('/health-records/medications', { method: 'POST', body: JSON.stringify({ name: medName }) }).then(() => { setMedName(''); load(); });
                }}
                className="btn-secondary py-1.5 px-3 text-xs"
              >
                Add
              </button>
            </div>
          </div>
        </div>
      </div>

      {/* Log Measurements */}
      <section className="surface-card p-6">
        <h2 className="font-serif text-xl text-ink">Health Measurements</h2>
        <p className="text-xs text-ink-secondary">All entries below are self-reported and clearly labeled as not clinically verified.</p>
        <form onSubmit={addMeasurement} className="no-print mt-4 grid grid-cols-1 gap-3 sm:grid-cols-12">
          <select
            value={measForm.measurement_type}
            onChange={(e) => {
              const t = e.target.value;
              const unitMap: Record<string, string> = {
                blood_pressure: 'mmHg', blood_glucose: 'mg/dL', heart_rate: 'bpm',
                temperature: '°C', spo2: '%', weight: 'kg', height: 'cm',
              };
              setMeasForm({ ...measForm, measurement_type: t, unit: unitMap[t] || '' });
            }}
            className="input-field sm:col-span-3"
          >
            <option value="blood_pressure">Blood Pressure</option>
            <option value="blood_glucose">Blood Glucose</option>
            <option value="heart_rate">Heart Rate</option>
            <option value="spo2">Oxygen Saturation (SpO₂)</option>
            <option value="temperature">Body Temperature</option>
            <option value="weight">Weight</option>
          </select>
          <input required type="number" step="0.1" placeholder="Value (e.g. 120)" value={measForm.value_primary} onChange={(e) => setMeasForm({ ...measForm, value_primary: e.target.value })} className="input-field sm:col-span-2" />
          <input type="number" step="0.1" placeholder="Secondary" value={measForm.value_secondary} onChange={(e) => setMeasForm({ ...measForm, value_secondary: e.target.value })} className="input-field sm:col-span-3" />
          <input required value={measForm.unit} onChange={(e) => setMeasForm({ ...measForm, unit: e.target.value })} className="input-field sm:col-span-2" />
          <button type="submit" className="btn-primary sm:col-span-2 text-xs">Log</button>
        </form>

        <div className="mt-5 grid grid-cols-1 gap-3 sm:grid-cols-2 lg:grid-cols-4">
          {data.measurements.slice(0, 8).map((m) => (
            <div key={m.id} className="rounded-md border border-line bg-ivory p-4 text-xs">
              <div className="flex items-center justify-between">
                <span className="capitalize text-ink-secondary">{m.measurement_type.replace(/_/g, ' ')}</span>
                <button type="button" onClick={() => apiFetch(`/health-records/measurements/${m.id}`, { method: 'DELETE' }).then(load)} className="no-print text-ink-secondary hover:text-status-error">×</button>
              </div>
              <p className="mt-1 font-serif text-xl text-ink">
                {m.value_primary}{m.value_secondary ? `/${m.value_secondary}` : ''} <span className="text-xs font-sans text-ink-secondary">{m.unit}</span>
              </p>
              <p className="mt-1 text-[11px] text-ink-secondary">{formatIndianDate(m.measured_at)} · User-entered</p>
            </div>
          ))}
        </div>
      </section>

      {/* Private Medical Documents Vault + Time-Limited Sharing */}
      <div className="no-print grid grid-cols-1 gap-6 lg:grid-cols-12">
        <section className="surface-card p-6 lg:col-span-7">
          <h2 className="font-serif text-xl text-ink">Private Medical Documents</h2>
          <p className="text-xs text-ink-secondary">Allowed: PDF, PNG, JPG, WEBP (max 10 MB). Served only via expiring signed tokens.</p>

          <form onSubmit={uploadDoc} className="mt-4 grid grid-cols-1 gap-3 sm:grid-cols-12">
            <input required placeholder="Document title (e.g. Lipid Panel)" value={docTitle} onChange={(e) => setDocTitle(e.target.value)} className="input-field sm:col-span-5" />
            <select value={docCategory} onChange={(e) => setDocCategory(e.target.value)} className="input-field sm:col-span-3">
              <option value="lab_report">Lab Report</option>
              <option value="prescription">Prescription</option>
              <option value="vaccination">Vaccination</option>
              <option value="discharge_summary">Discharge Summary</option>
              <option value="other">Other</option>
            </select>
            <input required type="file" accept=".pdf,.png,.jpg,.jpeg,.webp" onChange={(e) => setDocFile(e.target.files?.[0] || null)} className="text-xs sm:col-span-4 self-center" />
            <button type="submit" className="btn-primary sm:col-span-12 text-xs">
              <FileUp className="h-3.5 w-3.5" /> Upload to Private Vault
            </button>
          </form>

          <ul className="mt-5 divide-y divide-line text-sm">
            {data.documents.length === 0 ? (
              <li className="py-4 text-xs text-ink-secondary">No documents uploaded yet.</li>
            ) : (
              data.documents.map((d) => (
                <li key={d.id} className="flex items-center justify-between gap-3 py-3">
                  <div className="min-w-0">
                    <p className="truncate font-medium text-ink">{d.title}</p>
                    <p className="text-xs text-ink-secondary capitalize">{d.category.replace(/_/g, ' ')} · {(d.file_size_bytes / 1024).toFixed(0)} KB · {formatIndianDate(d.created_at)}</p>
                  </div>
                  <div className="flex shrink-0 gap-2">
                    <button type="button" onClick={() => downloadDoc(d.id)} className="btn-secondary py-1.5 px-2.5 text-xs"><Download className="h-3.5 w-3.5" /></button>
                    <button type="button" onClick={() => deleteDoc(d.id)} className="btn-secondary py-1.5 px-2.5 text-xs text-status-error"><Trash2 className="h-3.5 w-3.5" /></button>
                  </div>
                </li>
              ))
            )}
          </ul>
        </section>

        <section className="surface-card p-6 lg:col-span-5">
          <h2 className="flex items-center gap-2 font-serif text-xl text-ink"><Share2 className="h-4 w-4 text-forest" /> Revocable Sharing</h2>
          <p className="mt-1 text-xs text-ink-secondary">Share a time-limited summary with a doctor (24h expiry). Revoke anytime.</p>
          <form onSubmit={createShare} className="mt-4 flex gap-2">
            <input required placeholder="Recipient label (e.g. Clinic Visit)" value={shareRecipient} onChange={(e) => setShareRecipient(e.target.value)} className="input-field text-xs" />
            <button type="submit" className="btn-primary py-2 px-3 text-xs shrink-0">Create Link</button>
          </form>

          {shareTokenOnce && (
            <div className="mt-3 rounded-md border border-forest/30 bg-sage-light p-3 text-xs">
              <p className="font-medium text-forest">One-time share token (copy now):</p>
              <p className="mt-1 break-all font-mono text-[11px] text-ink">{shareTokenOnce}</p>
            </div>
          )}

          <ul className="mt-4 divide-y divide-line text-xs">
            {data.shares.map((s) => (
              <li key={s.id} className="flex items-center justify-between py-2.5">
                <div>
                  <p className="font-medium text-ink">{s.recipient_label}</p>
                  <p className="text-ink-secondary">
                    {s.revoked_at ? 'Revoked' : `Expires ${formatIndianDate(s.expires_at)}`}
                  </p>
                </div>
                {!s.revoked_at && (
                  <button type="button" onClick={() => revokeShare(s.id)} className="text-status-error hover:underline">
                    Revoke
                  </button>
                )}
              </li>
            ))}
          </ul>
        </section>
      </div>
    </div>
  );
}
