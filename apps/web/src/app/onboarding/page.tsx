'use client';

import React, { useState } from 'react';
import { useRouter } from 'next/navigation';
import { ArrowLeft, ArrowRight, CheckCircle2, ShieldAlert } from 'lucide-react';
import { BrandLogo } from '@/components/BrandMark';
import { useAuth } from '@/components/AuthProvider';
import { apiFetch } from '@/lib/api';

const GOALS = [
  'Improve daily routine',
  'Improve sleep',
  'Improve nutrition',
  'Improve fitness',
  'Manage stress',
  'Build healthy habits',
  'Maintain health records',
  'General wellness',
];

export default function OnboardingPage() {
  const router = useRouter();
  const { user, refreshUser } = useAuth();
  const [step, setStep] = useState(1);
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [planSummary, setPlanSummary] = useState<{
    influencing_factors: string[];
    starter_recommendations: string[];
    method: string;
  } | null>(null);

  const [form, setForm] = useState({
    full_name: user?.full_name || '',
    age_years: '',
    language: 'en',
    gender: '',
    region: '',
    profession: '',
    work_status: 'working',
    work_hours_per_day: '8',
    shift_work: false,
    wake_time: '06:30',
    bedtime: '22:30',
    activity_level: 'moderate',
    fitness_experience: 'beginner',
    height_cm: '',
    weight_kg: '',
    allergies_text: '',
    conditions_text: '',
    medications_text: '',
    physical_limitations: '',
    dietary_preference: 'vegetarian',
    regional_cuisine: 'North Indian',
    cooking_availability: '30_45_min',
    food_budget: 'moderate',
    wellness_goals_json: ['Improve daily routine', 'Improve sleep'] as string[],
    guardian_consent_confirmed: false,
    guardian_name: '',
    ai_context_consent: false,
    create_starter_routine: true,
  });

  const isMinor = Number(form.age_years) > 0 && Number(form.age_years) < 18;

  const toggleGoal = (goal: string) => {
    setForm((prev) => ({
      ...prev,
      wellness_goals_json: prev.wellness_goals_json.includes(goal)
        ? prev.wellness_goals_json.filter((g) => g !== goal)
        : [...prev.wellness_goals_json, goal],
    }));
  };

  const finishSetup = async () => {
    setError('');
    setSubmitting(true);
    try {
      const payload = {
        full_name: form.full_name || undefined,
        age_years: form.age_years ? Number(form.age_years) : undefined,
        language: form.language,
        gender: form.gender || undefined,
        region: form.region || undefined,
        profession: form.profession || undefined,
        work_status: form.work_status,
        work_hours_per_day: form.work_hours_per_day ? Number(form.work_hours_per_day) : undefined,
        shift_work: form.shift_work,
        wake_time: form.wake_time,
        bedtime: form.bedtime,
        activity_level: form.activity_level,
        fitness_experience: form.fitness_experience,
        height_cm: form.height_cm ? Number(form.height_cm) : undefined,
        weight_kg: form.weight_kg ? Number(form.weight_kg) : undefined,
        allergies: form.allergies_text.split(',').map((s) => s.trim()).filter(Boolean),
        existing_conditions: form.conditions_text.split(',').map((s) => s.trim()).filter(Boolean),
        medications: form.medications_text.split(',').map((s) => s.trim()).filter(Boolean),
        physical_limitations: form.physical_limitations || undefined,
        dietary_preference: form.dietary_preference,
        regional_cuisine: form.regional_cuisine,
        cooking_availability: form.cooking_availability,
        food_budget: form.food_budget,
        wellness_goals_json: form.wellness_goals_json,
        guardian_consent_confirmed: form.guardian_consent_confirmed,
        guardian_name: form.guardian_name || undefined,
        ai_context_consent: form.ai_context_consent,
        create_starter_routine: form.create_starter_routine,
      };
      const res = await apiFetch<{
        plan_summary: { influencing_factors: string[]; starter_recommendations: string[]; method: string };
      }>('/onboarding/complete', {
        method: 'POST',
        body: JSON.stringify(payload),
      });
      await refreshUser();
      setPlanSummary(res.plan_summary);
      setStep(6);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to save setup.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-ivory px-5 py-10">
      <div className="mx-auto max-w-2xl">
        <div className="flex items-center justify-between">
          <BrandLogo />
          <span className="text-xs font-medium text-ink-secondary">Step {step} of 6</span>
        </div>

        <div className="mt-4 h-1.5 w-full overflow-hidden rounded-full bg-line">
          <div className="h-full bg-forest transition-all" style={{ width: `${(step / 6) * 100}%` }} />
        </div>

        <div className="surface-card mt-8 p-7 sm:p-10">
          {error && (
            <div role="alert" className="mb-5 rounded-md border border-status-error/30 bg-red-50 px-4 py-3 text-sm text-status-error">
              {error}
            </div>
          )}

          {step === 1 && (
            <div className="space-y-5">
              <div>
                <h1 className="font-serif text-3xl font-semibold text-ink">Tell us a little about you</h1>
                <p className="mt-1 text-sm text-ink-secondary">Optional fields can be skipped and updated anytime in Settings.</p>
              </div>
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                <div>
                  <label className="label-text">Name</label>
                  <input value={form.full_name} onChange={(e) => setForm({ ...form, full_name: e.target.value })} className="input-field" />
                </div>
                <div>
                  <label className="label-text">Age (years)</label>
                  <input type="number" min={5} max={120} value={form.age_years} onChange={(e) => setForm({ ...form, age_years: e.target.value })} className="input-field" placeholder="e.g. 26" />
                </div>
                <div>
                  <label className="label-text">Preferred language</label>
                  <select value={form.language} onChange={(e) => setForm({ ...form, language: e.target.value })} className="input-field">
                    <option value="en">English</option>
                    <option value="hi">हिंदी (Hindi)</option>
                  </select>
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
                <div className="sm:col-span-2">
                  <label className="label-text">Broad region (optional)</label>
                  <input value={form.region} onChange={(e) => setForm({ ...form, region: e.target.value })} className="input-field" placeholder="e.g. North India, Maharashtra, Bengaluru" />
                </div>
              </div>
            </div>
          )}

          {step === 2 && (
            <div className="space-y-5">
              <div>
                <h1 className="font-serif text-3xl font-semibold text-ink">Your everyday rhythm</h1>
                <p className="mt-1 text-sm text-ink-secondary">Helps us suggest a realistic routine template around your commitments.</p>
              </div>
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                <div>
                  <label className="label-text">Status</label>
                  <select value={form.work_status} onChange={(e) => setForm({ ...form, work_status: e.target.value })} className="input-field">
                    <option value="working">Working professional</option>
                    <option value="remote">Remote worker</option>
                    <option value="student">Student</option>
                    <option value="homemaker">Homemaker</option>
                    <option value="retired">Retired / Senior citizen</option>
                  </select>
                </div>
                <div>
                  <label className="label-text">Profession / field (optional)</label>
                  <input value={form.profession} onChange={(e) => setForm({ ...form, profession: e.target.value })} className="input-field" placeholder="e.g. Teacher, Engineer, Student" />
                </div>
                <div>
                  <label className="label-text">Typical wake-up time</label>
                  <input type="time" value={form.wake_time} onChange={(e) => setForm({ ...form, wake_time: e.target.value })} className="input-field" />
                </div>
                <div>
                  <label className="label-text">Typical bedtime</label>
                  <input type="time" value={form.bedtime} onChange={(e) => setForm({ ...form, bedtime: e.target.value })} className="input-field" />
                </div>
                <div>
                  <label className="label-text">Current activity level</label>
                  <select value={form.activity_level} onChange={(e) => setForm({ ...form, activity_level: e.target.value })} className="input-field">
                    <option value="sedentary">Mostly seated / sedentary</option>
                    <option value="light">Lightly active</option>
                    <option value="moderate">Moderately active</option>
                    <option value="active">Very active</option>
                  </select>
                </div>
                <div>
                  <label className="label-text">Fitness experience</label>
                  <select value={form.fitness_experience} onChange={(e) => setForm({ ...form, fitness_experience: e.target.value })} className="input-field">
                    <option value="beginner">Beginner</option>
                    <option value="intermediate">Intermediate</option>
                    <option value="advanced">Advanced</option>
                  </select>
                </div>
                <label className="flex items-center gap-2.5 text-sm text-ink sm:col-span-2">
                  <input type="checkbox" checked={form.shift_work} onChange={(e) => setForm({ ...form, shift_work: e.target.checked })} className="h-4 w-4 rounded border-line text-forest" />
                  I work rotating or night shifts
                </label>
              </div>
            </div>
          )}

          {step === 3 && (
            <div className="space-y-5">
              <div>
                <h1 className="font-serif text-3xl font-semibold text-ink">Health profile (optional)</h1>
                <p className="mt-1 text-sm text-ink-secondary">
                  Height and weight are used only for adult BMI context (never applied to minors under 18). Allergies help flag foods to avoid.
                </p>
              </div>

              {isMinor && (
                <div className="rounded-md border border-status-warning/40 bg-terracotta-light p-4 text-sm text-ink">
                  <div className="flex items-center gap-2 font-medium text-status-warning">
                    <ShieldAlert className="h-4 w-4" /> Minor privacy safeguard active
                  </div>
                  <p className="mt-1 text-xs leading-relaxed text-ink-secondary">
                    Because you entered an age under 18, guardian consent confirmation is required before storing sensitive health details.
                    Adult BMI labels and restrictive diets are automatically disabled.
                  </p>
                  <div className="mt-3 space-y-2">
                    <input value={form.guardian_name} onChange={(e) => setForm({ ...form, guardian_name: e.target.value })} placeholder="Parent / guardian name" className="input-field bg-white" />
                    <label className="flex items-center gap-2 text-xs">
                      <input type="checkbox" checked={form.guardian_consent_confirmed} onChange={(e) => setForm({ ...form, guardian_consent_confirmed: e.target.checked })} />
                      Guardian consents to storing optional health fields
                    </label>
                  </div>
                </div>
              )}

              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                <div>
                  <label className="label-text">Height (cm)</label>
                  <input type="number" value={form.height_cm} onChange={(e) => setForm({ ...form, height_cm: e.target.value })} className="input-field" placeholder="e.g. 170" />
                </div>
                <div>
                  <label className="label-text">Weight (kg)</label>
                  <input type="number" value={form.weight_kg} onChange={(e) => setForm({ ...form, weight_kg: e.target.value })} className="input-field" placeholder="e.g. 66" />
                </div>
                <div>
                  <label className="label-text">Allergies (comma-separated)</label>
                  <input value={form.allergies_text} onChange={(e) => setForm({ ...form, allergies_text: e.target.value })} className="input-field" placeholder="e.g. Peanuts, Dust" />
                </div>
                <div>
                  <label className="label-text">Existing conditions (optional)</label>
                  <input value={form.conditions_text} onChange={(e) => setForm({ ...form, conditions_text: e.target.value })} className="input-field" placeholder="e.g. Asthma" />
                </div>
                <div className="sm:col-span-2">
                  <label className="label-text">Current medications (optional)</label>
                  <input value={form.medications_text} onChange={(e) => setForm({ ...form, medications_text: e.target.value })} className="input-field" placeholder="Stored privately in your Health Card" />
                </div>
              </div>
            </div>
          )}

          {step === 4 && (
            <div className="space-y-5">
              <div>
                <h1 className="font-serif text-3xl font-semibold text-ink">Food &amp; kitchen preferences</h1>
                <p className="mt-1 text-sm text-ink-secondary">Used to filter practical Indian meals and grocery suggestions.</p>
              </div>
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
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
                  <label className="label-text">Regional cuisine</label>
                  <select value={form.regional_cuisine} onChange={(e) => setForm({ ...form, regional_cuisine: e.target.value })} className="input-field">
                    <option value="North Indian">North Indian</option>
                    <option value="South Indian">South Indian</option>
                    <option value="West Indian">West Indian</option>
                    <option value="East Indian">East Indian</option>
                    <option value="Mixed / Pan-India">Mixed / Pan-India</option>
                  </select>
                </div>
                <div>
                  <label className="label-text">Cooking time available</label>
                  <select value={form.cooking_availability} onChange={(e) => setForm({ ...form, cooking_availability: e.target.value })} className="input-field">
                    <option value="under_20_min">Quick meals (under 20 min)</option>
                    <option value="30_45_min">Standard (30–45 min)</option>
                    <option value="flexible">Flexible home cooking</option>
                  </select>
                </div>
                <div>
                  <label className="label-text">Typical grocery budget</label>
                  <select value={form.food_budget} onChange={(e) => setForm({ ...form, food_budget: e.target.value })} className="input-field">
                    <option value="budget">Budget-conscious</option>
                    <option value="moderate">Moderate</option>
                    <option value="flexible">Flexible</option>
                  </select>
                </div>
              </div>
            </div>
          )}

          {step === 5 && (
            <div className="space-y-5">
              <div>
                <h1 className="font-serif text-3xl font-semibold text-ink">Choose your wellness focus</h1>
                <p className="mt-1 text-sm text-ink-secondary">Select one or more goals — you can adjust them anytime.</p>
              </div>
              <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-2">
                {GOALS.map((g) => {
                  const selected = form.wellness_goals_json.includes(g);
                  return (
                    <button
                      key={g}
                      type="button"
                      onClick={() => toggleGoal(g)}
                      className={`rounded-md border px-4 py-3 text-left text-sm transition-colors ${
                        selected ? 'border-forest bg-forest-light font-medium text-forest' : 'border-line bg-white text-ink hover:bg-ivory-muted'
                      }`}
                    >
                      {g}
                    </button>
                  );
                })}
              </div>
              <div className="space-y-2.5 border-t border-line pt-4 text-sm text-ink">
                <label className="flex items-center gap-2.5">
                  <input type="checkbox" checked={form.create_starter_routine} onChange={(e) => setForm({ ...form, create_starter_routine: e.target.checked })} />
                  Create a starter daily routine tailored to my profile
                </label>
                <label className="flex items-center gap-2.5">
                  <input type="checkbox" checked={form.ai_context_consent} onChange={(e) => setForm({ ...form, ai_context_consent: e.target.checked })} />
                  Allow Swastha AI to read my basic profile preferences when I ask (optional)
                </label>
              </div>
            </div>
          )}

          {step === 6 && planSummary && (
            <div className="space-y-6">
              <div className="flex items-center gap-3 text-status-success">
                <CheckCircle2 className="h-7 w-7" />
                <h1 className="font-serif text-3xl font-semibold text-ink">Your workspace is ready</h1>
              </div>
              <p className="text-xs text-ink-secondary">{planSummary.method}</p>
              <div className="rounded-md border border-line bg-ivory p-5">
                <h2 className="text-xs font-semibold uppercase tracking-wider text-ink-secondary">What influenced your starter plan</h2>
                <ul className="mt-3 space-y-1.5 text-sm text-ink">
                  {planSummary.influencing_factors.map((f, i) => <li key={i}>• {f}</li>)}
                </ul>
              </div>
              <div className="rounded-md border border-line bg-white p-5">
                <h2 className="text-xs font-semibold uppercase tracking-wider text-forest">Starter recommendations</h2>
                <ul className="mt-3 space-y-2 text-sm text-ink">
                  {planSummary.starter_recommendations.map((r, i) => <li key={i}>{r}</li>)}
                </ul>
              </div>
              <button type="button" onClick={() => router.push('/dashboard')} className="btn-primary w-full py-3">
                Go to My Dashboard <ArrowRight className="h-4 w-4" />
              </button>
            </div>
          )}

          {step < 6 && (
            <div className="mt-8 flex items-center justify-between border-t border-line pt-6">
              {step > 1 ? (
                <button type="button" onClick={() => setStep(step - 1)} className="btn-secondary">
                  <ArrowLeft className="h-4 w-4" /> Back
                </button>
              ) : (
                <span />
              )}
              {step < 5 ? (
                <button type="button" onClick={() => setStep(step + 1)} className="btn-primary">
                  Continue <ArrowRight className="h-4 w-4" />
                </button>
              ) : (
                <button type="button" onClick={finishSetup} disabled={submitting} className="btn-primary">
                  {submitting ? 'Setting up...' : 'Generate Starter Plan'}
                </button>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
