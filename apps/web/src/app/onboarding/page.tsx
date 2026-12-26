'use client';

import React, { useState } from 'react';
import { useRouter } from 'next/navigation';
import {
  AlertCircle,
  ArrowLeft,
  ArrowRight,
  CheckCircle2,
  Loader2,
  Plus,
  ShieldAlert,
  Sparkles,
} from 'lucide-react';
import { BrandLogo } from '@/components/BrandMark';
import { useAuth } from '@/components/AuthProvider';
import { apiFetch } from '@/lib/api';
import {
  BLOOD_GROUP_OPTIONS,
  FOOD_BUDGET_TIERS,
  INDIA_STATES_AND_UTS,
  REGIONAL_CUISINE_OPTIONS,
  RELIGION_OPTIONS,
  WELLNESS_GOAL_OPTIONS,
} from '@/lib/india';

interface PlanSummary {
  influencing_factors: string[];
  starter_recommendations: string[];
  food_expenditure?: {
    tier_label: string;
    monthly_inr: number;
    weekly_inr: number;
    daily_inr: number;
    note: string;
  };
  bmi_context?: {
    bmi: number | null;
    category: string | null;
    eligible_for_adult_bmi: boolean;
  };
  ai_analysis?: string | null;
  method: string;
}

function calcSleepHours(bedtime: string, wakeTime: string): number {
  const toMin = (hhmm: string) => {
    const [h, m] = (hhmm || '00:00').split(':').map(Number);
    return (h || 0) * 60 + (m || 0);
  };
  const b = toMin(bedtime);
  const w = toMin(wakeTime);
  const diff = w <= b ? 1440 - b + w : w - b;
  return Math.round((diff / 60) * 10) / 10;
}

export default function OnboardingPage() {
  const router = useRouter();
  const { user, refreshUser } = useAuth();
  const [step, setStep] = useState(1);
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const [customGoal, setCustomGoal] = useState('');
  const [planSummary, setPlanSummary] = useState<PlanSummary | null>(null);

  const [form, setForm] = useState({
    // Step 1
    full_name: user?.full_name || '',
    age_years: '',
    language: 'en',
    gender: '',
    blood_group: '',
    religion: '',
    region: '',
    // Step 2
    work_status: 'working',
    profession: '',
    shift_work: false,
    wake_time: '06:30',
    bedtime: '22:30',
    activity_level: '',
    fitness_experience: '',
    // Step 3
    height_cm: '',
    weight_kg: '',
    allergies_text: '',
    no_known_allergies: false,
    conditions_text: '',
    no_existing_conditions: false,
    medications_text: '',
    no_current_medications: false,
    guardian_consent_confirmed: false,
    guardian_name: '',
    // Step 4
    dietary_preference: '',
    regional_cuisine: '',
    cooking_availability: '',
    food_budget: '',
    monthly_food_budget_inr: '',
    // Step 5
    wellness_goals_json: [] as string[],
    ai_context_consent: true,
    create_starter_routine: true,
  });

  const ageNum = Number(form.age_years);
  const isMinor = ageNum > 0 && ageNum < 18;
  const sleepHours = calcSleepHours(form.bedtime, form.wake_time);

  const availableGoals = WELLNESS_GOAL_OPTIONS.filter((g) => !(isMinor && g.adultOnly));

  const toggleGoal = (goal: string) => {
    setForm((prev) => ({
      ...prev,
      wellness_goals_json: prev.wellness_goals_json.includes(goal)
        ? prev.wellness_goals_json.filter((g) => g !== goal)
        : [...prev.wellness_goals_json, goal],
    }));
  };

  const addCustomGoal = () => {
    const clean = customGoal.trim();
    if (!clean) return;
    if (!form.wellness_goals_json.includes(clean)) {
      setForm((prev) => ({
        ...prev,
        wellness_goals_json: [...prev.wellness_goals_json, clean],
      }));
    }
    setCustomGoal('');
  };

  const validateStep = (s: number): string | null => {
    if (s === 1) {
      if (!form.full_name.trim() || form.full_name.trim().length < 2) return 'Please enter your full name.';
      if (!form.age_years || ageNum < 5 || ageNum > 120) return 'Please enter a valid age between 5 and 120.';
      if (!form.language) return 'Please select your preferred language.';
      if (!form.gender) return 'Please select your gender (or "Prefer not to say").';
      if (!form.blood_group) return 'Please select your blood group (or "Unknown / Not tested yet").';
      if (!form.religion) return 'Please select your religion / cultural background (or "Prefer not to say").';
      if (!form.region) return 'Please select your State or Union Territory in India.';
    }
    if (s === 2) {
      if (!form.work_status) return 'Please select your current status.';
      if (!form.wake_time) return 'Please enter your typical wake-up time.';
      if (!form.bedtime) return 'Please enter your typical bedtime.';
      if (!form.activity_level) return 'Please select your current activity level.';
      if (!form.fitness_experience) return 'Please select your fitness experience level.';
    }
    if (s === 3) {
      if (isMinor && (!form.guardian_consent_confirmed || !form.guardian_name.trim())) {
        return 'Because you are under 18, parent/guardian name and consent confirmation are required before saving health details.';
      }
      const h = Number(form.height_cm);
      const w = Number(form.weight_kg);
      if (!form.height_cm || h < 50 || h > 250) return 'Please enter a valid height in cm (50–250).';
      if (!form.weight_kg || w < 15 || w > 300) return 'Please enter a valid weight in kg (15–300).';
      if (!form.no_known_allergies && !form.allergies_text.trim()) {
        return 'Please enter any allergies or check "No known allergies".';
      }
      if (!form.no_existing_conditions && !form.conditions_text.trim()) {
        return 'Please enter existing conditions or check "None".';
      }
      if (!form.no_current_medications && !form.medications_text.trim()) {
        return 'Please enter current medications or check "None / Not taking any".';
      }
    }
    if (s === 4) {
      if (!form.dietary_preference) return 'Please select your dietary preference.';
      if (!form.regional_cuisine) return 'Please select your preferred State / Regional cuisine.';
      if (!form.cooking_availability) return 'Please select your available cooking time.';
      if (!form.food_budget) return 'Please select your typical monthly grocery budget.';
    }
    if (s === 5) {
      if (form.wellness_goals_json.length === 0) {
        return 'Please select at least one wellness focus (or add your own custom goal).';
      }
    }
    return null;
  };

  const handleNext = () => {
    const err = validateStep(step);
    if (err) {
      setError(err);
      return;
    }
    setError('');
    setStep((s) => s + 1);
  };

  const finishSetup = async () => {
    for (let s = 1; s <= 5; s++) {
      const err = validateStep(s);
      if (err) {
        setStep(s);
        setError(err);
        return;
      }
    }
    setError('');
    setSubmitting(true);
    try {
      const payload = {
        full_name: form.full_name.trim(),
        age_years: Number(form.age_years),
        language: form.language,
        gender: form.gender,
        blood_group: form.blood_group,
        religion: form.religion,
        region: form.region,
        work_status: form.work_status,
        profession: form.profession.trim() || undefined,
        shift_work: form.shift_work,
        wake_time: form.wake_time,
        bedtime: form.bedtime,
        activity_level: form.activity_level,
        fitness_experience: form.fitness_experience,
        height_cm: Number(form.height_cm),
        weight_kg: Number(form.weight_kg),
        allergies: form.no_known_allergies
          ? []
          : form.allergies_text.split(',').map((s) => s.trim()).filter(Boolean),
        no_known_allergies: form.no_known_allergies,
        existing_conditions: form.no_existing_conditions
          ? []
          : form.conditions_text.split(',').map((s) => s.trim()).filter(Boolean),
        no_existing_conditions: form.no_existing_conditions,
        medications: form.no_current_medications
          ? []
          : form.medications_text.split(',').map((s) => s.trim()).filter(Boolean),
        no_current_medications: form.no_current_medications,
        dietary_preference: form.dietary_preference,
        regional_cuisine: form.regional_cuisine,
        cooking_availability: form.cooking_availability,
        food_budget: form.food_budget,
        monthly_food_budget_inr: form.monthly_food_budget_inr
          ? Number(form.monthly_food_budget_inr)
          : undefined,
        wellness_goals_json: form.wellness_goals_json,
        guardian_consent_confirmed: form.guardian_consent_confirmed,
        guardian_name: form.guardian_name.trim() || undefined,
        ai_context_consent: form.ai_context_consent,
        create_starter_routine: form.create_starter_routine,
        strict_validation: true,
      };
      const res = await apiFetch<{ plan_summary: PlanSummary }>('/onboarding/complete', {
        method: 'POST',
        body: JSON.stringify(payload),
      });
      await refreshUser();
      setPlanSummary(res.plan_summary);
      setStep(6);
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to save setup. Please review your details.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="min-h-screen bg-ivory px-5 py-10">
      <div className="mx-auto max-w-2xl">
        <div className="flex items-center justify-between">
          <BrandLogo />
          <span className="text-xs font-semibold text-ink-secondary">Step {step} of 6</span>
        </div>

        <div className="mt-4 h-1.5 w-full overflow-hidden rounded-full bg-line">
          <div className="h-full bg-forest transition-all duration-300" style={{ width: `${(step / 6) * 100}%` }} />
        </div>

        <div className="surface-card mt-8 p-7 sm:p-10">
          {error && (
            <div
              role="alert"
              className="mb-5 flex items-start gap-2 rounded-md border border-status-error/30 bg-red-50 px-4 py-3 text-sm text-status-error"
            >
              <AlertCircle className="mt-0.5 h-4 w-4 shrink-0" />
              <span>{error}</span>
            </div>
          )}

          {step === 1 && (
            <div className="space-y-5">
              <div>
                <h1 className="font-serif text-3xl font-semibold text-ink">Tell us about you</h1>
                <p className="mt-1 text-sm text-ink-secondary">
                  All fields marked <span className="font-semibold text-status-error">*</span> are required to build your personalized plan and Digital Health Card.
                </p>
              </div>
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                <div className="sm:col-span-2">
                  <label className="label-text">Full Name <span className="text-status-error">*</span></label>
                  <input
                    required
                    value={form.full_name}
                    onChange={(e) => setForm({ ...form, full_name: e.target.value })}
                    className="input-field"
                    placeholder="e.g. Aarav Mehta"
                  />
                </div>
                <div>
                  <label className="label-text">Age (years) <span className="text-status-error">*</span></label>
                  <input
                    required
                    type="number"
                    min={5}
                    max={120}
                    value={form.age_years}
                    onChange={(e) => setForm({ ...form, age_years: e.target.value })}
                    className="input-field"
                    placeholder="e.g. 24"
                  />
                </div>
                <div>
                  <label className="label-text">Preferred Language <span className="text-status-error">*</span></label>
                  <select
                    required
                    value={form.language}
                    onChange={(e) => setForm({ ...form, language: e.target.value })}
                    className="input-field"
                  >
                    <option value="en">English</option>
                    <option value="hi">हिंदी (Hindi)</option>
                  </select>
                </div>
                <div>
                  <label className="label-text">Gender <span className="text-status-error">*</span></label>
                  <select
                    required
                    value={form.gender}
                    onChange={(e) => setForm({ ...form, gender: e.target.value })}
                    className="input-field"
                  >
                    <option value="">Select gender...</option>
                    <option value="female">Female</option>
                    <option value="male">Male</option>
                    <option value="other">Other</option>
                    <option value="prefer_not_to_say">Prefer not to say</option>
                  </select>
                </div>
                <div>
                  <label className="label-text">Blood Group <span className="text-status-error">*</span></label>
                  <select
                    required
                    value={form.blood_group}
                    onChange={(e) => setForm({ ...form, blood_group: e.target.value })}
                    className="input-field"
                  >
                    <option value="">Select blood group...</option>
                    {BLOOD_GROUP_OPTIONS.map((bg) => (
                      <option key={bg} value={bg}>{bg}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="label-text">Religion / Cultural Tradition <span className="text-status-error">*</span></label>
                  <select
                    required
                    value={form.religion}
                    onChange={(e) => setForm({ ...form, religion: e.target.value })}
                    className="input-field"
                  >
                    <option value="">Select option...</option>
                    {RELIGION_OPTIONS.map((rel) => (
                      <option key={rel} value={rel}>{rel}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="label-text">State / UT (India) <span className="text-status-error">*</span></label>
                  <select
                    required
                    value={form.region}
                    onChange={(e) => setForm({ ...form, region: e.target.value })}
                    className="input-field"
                  >
                    <option value="">Select state or UT...</option>
                    {INDIA_STATES_AND_UTS.map((st) => (
                      <option key={st} value={st}>{st}</option>
                    ))}
                  </select>
                </div>
              </div>
            </div>
          )}

          {step === 2 && (
            <div className="space-y-5">
              <div>
                <h1 className="font-serif text-3xl font-semibold text-ink">Your everyday rhythm</h1>
                <p className="mt-1 text-sm text-ink-secondary">
                  Your wake-up and bedtime automatically shift your starter daily routine.
                </p>
              </div>
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                <div>
                  <label className="label-text">Status <span className="text-status-error">*</span></label>
                  <select
                    required
                    value={form.work_status}
                    onChange={(e) => setForm({ ...form, work_status: e.target.value })}
                    className="input-field"
                  >
                    <option value="working">Working professional</option>
                    <option value="remote">Remote worker</option>
                    <option value="student">Student</option>
                    <option value="homemaker">Homemaker</option>
                    <option value="retired">Retired / Senior citizen</option>
                  </select>
                </div>
                <div>
                  <label className="label-text">Profession / field (optional)</label>
                  <input
                    value={form.profession}
                    onChange={(e) => setForm({ ...form, profession: e.target.value })}
                    className="input-field"
                    placeholder="e.g. Teacher, Engineer, Designer"
                  />
                </div>
                <div>
                  <label className="label-text">Typical wake-up time <span className="text-status-error">*</span></label>
                  <input
                    required
                    type="time"
                    value={form.wake_time}
                    onChange={(e) => setForm({ ...form, wake_time: e.target.value })}
                    className="input-field"
                  />
                </div>
                <div>
                  <label className="label-text">Typical bedtime <span className="text-status-error">*</span></label>
                  <input
                    required
                    type="time"
                    value={form.bedtime}
                    onChange={(e) => setForm({ ...form, bedtime: e.target.value })}
                    className="input-field"
                  />
                </div>
                <div className="sm:col-span-2 rounded-md border border-line bg-sage-light/50 px-3.5 py-2 text-xs text-forest">
                  Planned sleep window: <strong>{sleepHours} hours</strong>
                  {sleepHours < 7 ? ' — slightly below the typical 7–9 hour adult recommendation.' : ' — healthy foundation.'}
                </div>
                <div>
                  <label className="label-text">Current activity level <span className="text-status-error">*</span></label>
                  <select
                    required
                    value={form.activity_level}
                    onChange={(e) => setForm({ ...form, activity_level: e.target.value })}
                    className="input-field"
                  >
                    <option value="">Select activity level...</option>
                    <option value="sedentary">Mostly seated / sedentary</option>
                    <option value="light">Lightly active</option>
                    <option value="moderate">Moderately active</option>
                    <option value="active">Very active</option>
                  </select>
                </div>
                <div>
                  <label className="label-text">Fitness experience <span className="text-status-error">*</span></label>
                  <select
                    required
                    value={form.fitness_experience}
                    onChange={(e) => setForm({ ...form, fitness_experience: e.target.value })}
                    className="input-field"
                  >
                    <option value="">Select experience...</option>
                    <option value="beginner">Beginner</option>
                    <option value="intermediate">Intermediate</option>
                    <option value="advanced">Advanced</option>
                  </select>
                </div>
                <label className="flex items-center gap-2.5 text-sm text-ink sm:col-span-2">
                  <input
                    type="checkbox"
                    checked={form.shift_work}
                    onChange={(e) => setForm({ ...form, shift_work: e.target.checked })}
                    className="h-4 w-4 rounded border-line text-forest"
                  />
                  I work rotating or night shifts
                </label>
              </div>
            </div>
          )}

          {step === 3 && (
            <div className="space-y-5">
              <div>
                <h1 className="font-serif text-3xl font-semibold text-ink">Health Profile (Required)</h1>
                <p className="mt-1 text-sm text-ink-secondary">
                  Automatically saved privately to your <strong>Digital Health Card</strong>. Stored securely outside public access — never marked clinically verified until reviewed by a doctor.
                </p>
              </div>

              {isMinor && (
                <div className="rounded-md border border-status-warning/40 bg-terracotta-light p-4 text-sm text-ink">
                  <div className="flex items-center gap-2 font-medium text-status-warning">
                    <ShieldAlert className="h-4 w-4" /> Minor privacy safeguard active
                  </div>
                  <p className="mt-1 text-xs leading-relaxed text-ink-secondary">
                    Because your age is under 18, parent/guardian consent confirmation is required. Adult BMI labels and restrictive calorie targets are automatically disabled.
                  </p>
                  <div className="mt-3 space-y-2">
                    <input
                      value={form.guardian_name}
                      onChange={(e) => setForm({ ...form, guardian_name: e.target.value })}
                      placeholder="Parent / guardian full name *"
                      className="input-field bg-white"
                    />
                    <label className="flex items-center gap-2 text-xs">
                      <input
                        type="checkbox"
                        checked={form.guardian_consent_confirmed}
                        onChange={(e) => setForm({ ...form, guardian_consent_confirmed: e.target.checked })}
                      />
                      Guardian consents to storing health details privately *
                    </label>
                  </div>
                </div>
              )}

              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                <div>
                  <label className="label-text">Height (cm) <span className="text-status-error">*</span></label>
                  <input
                    required
                    type="number"
                    min={50}
                    max={250}
                    value={form.height_cm}
                    onChange={(e) => setForm({ ...form, height_cm: e.target.value })}
                    className="input-field"
                    placeholder="e.g. 170"
                  />
                </div>
                <div>
                  <label className="label-text">Weight (kg) <span className="text-status-error">*</span></label>
                  <input
                    required
                    type="number"
                    min={15}
                    max={300}
                    value={form.weight_kg}
                    onChange={(e) => setForm({ ...form, weight_kg: e.target.value })}
                    className="input-field"
                    placeholder="e.g. 66"
                  />
                </div>

                <div className="sm:col-span-2 space-y-1.5">
                  <div className="flex items-center justify-between">
                    <label className="label-text mb-0">Allergies (comma-separated) <span className="text-status-error">*</span></label>
                    <label className="flex items-center gap-1.5 text-xs font-medium text-forest">
                      <input
                        type="checkbox"
                        checked={form.no_known_allergies}
                        onChange={(e) =>
                          setForm({ ...form, no_known_allergies: e.target.checked, allergies_text: '' })
                        }
                      />
                      No known allergies
                    </label>
                  </div>
                  <input
                    disabled={form.no_known_allergies}
                    value={form.allergies_text}
                    onChange={(e) => setForm({ ...form, allergies_text: e.target.value })}
                    className="input-field disabled:bg-ivory-muted"
                    placeholder={form.no_known_allergies ? 'None reported' : 'e.g. Peanuts, Dust, Dairy'}
                  />
                </div>

                <div className="sm:col-span-2 space-y-1.5">
                  <div className="flex items-center justify-between">
                    <label className="label-text mb-0">Existing Conditions (comma-separated) <span className="text-status-error">*</span></label>
                    <label className="flex items-center gap-1.5 text-xs font-medium text-forest">
                      <input
                        type="checkbox"
                        checked={form.no_existing_conditions}
                        onChange={(e) =>
                          setForm({ ...form, no_existing_conditions: e.target.checked, conditions_text: '' })
                        }
                      />
                      None
                    </label>
                  </div>
                  <input
                    disabled={form.no_existing_conditions}
                    value={form.conditions_text}
                    onChange={(e) => setForm({ ...form, conditions_text: e.target.value })}
                    className="input-field disabled:bg-ivory-muted"
                    placeholder={form.no_existing_conditions ? 'None reported' : 'e.g. Mild hypertension, Asthma'}
                  />
                </div>

                <div className="sm:col-span-2 space-y-1.5">
                  <div className="flex items-center justify-between">
                    <label className="label-text mb-0">Current Medications (comma-separated) <span className="text-status-error">*</span></label>
                    <label className="flex items-center gap-1.5 text-xs font-medium text-forest">
                      <input
                        type="checkbox"
                        checked={form.no_current_medications}
                        onChange={(e) =>
                          setForm({ ...form, no_current_medications: e.target.checked, medications_text: '' })
                        }
                      />
                      None / Not taking any
                    </label>
                  </div>
                  <input
                    disabled={form.no_current_medications}
                    value={form.medications_text}
                    onChange={(e) => setForm({ ...form, medications_text: e.target.value })}
                    className="input-field disabled:bg-ivory-muted"
                    placeholder={form.no_current_medications ? 'None reported' : 'e.g. Vitamin D3 weekly'}
                  />
                </div>
              </div>
            </div>
          )}

          {step === 4 && (
            <div className="space-y-5">
              <div>
                <h1 className="font-serif text-3xl font-semibold text-ink">Food &amp; kitchen preferences</h1>
                <p className="mt-1 text-sm text-ink-secondary">
                  Used to personalize Indian meals, State cuisines, prep times, and monthly grocery expenditure estimates.
                </p>
              </div>
              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                <div>
                  <label className="label-text">Dietary preference <span className="text-status-error">*</span></label>
                  <select
                    required
                    value={form.dietary_preference}
                    onChange={(e) => setForm({ ...form, dietary_preference: e.target.value })}
                    className="input-field"
                  >
                    <option value="">Select diet preference...</option>
                    <option value="vegetarian">Vegetarian</option>
                    <option value="vegan">Vegan</option>
                    <option value="eggetarian">Eggetarian</option>
                    <option value="non_vegetarian">Non-vegetarian</option>
                    <option value="jain">Jain food</option>
                    <option value="other">Other</option>
                  </select>
                </div>
                <div>
                  <label className="label-text">Regional cuisine (all States &amp; UTs) <span className="text-status-error">*</span></label>
                  <select
                    required
                    value={form.regional_cuisine}
                    onChange={(e) => setForm({ ...form, regional_cuisine: e.target.value })}
                    className="input-field"
                  >
                    <option value="">Select state cuisine...</option>
                    {REGIONAL_CUISINE_OPTIONS.map((c) => (
                      <option key={c} value={c}>{c}</option>
                    ))}
                  </select>
                </div>
                <div>
                  <label className="label-text">Cooking time available <span className="text-status-error">*</span></label>
                  <select
                    required
                    value={form.cooking_availability}
                    onChange={(e) => setForm({ ...form, cooking_availability: e.target.value })}
                    className="input-field"
                  >
                    <option value="">Select cooking time...</option>
                    <option value="under_20_min">Quick meals (under 20 min)</option>
                    <option value="30_45_min">Standard (30–45 min)</option>
                    <option value="flexible">Flexible home cooking</option>
                  </select>
                </div>
                <div>
                  <label className="label-text">Typical grocery budget <span className="text-status-error">*</span></label>
                  <select
                    required
                    value={form.food_budget}
                    onChange={(e) => setForm({ ...form, food_budget: e.target.value })}
                    className="input-field"
                  >
                    <option value="">Select budget tier...</option>
                    {FOOD_BUDGET_TIERS.map((t) => (
                      <option key={t.value} value={t.value}>{t.label}</option>
                    ))}
                  </select>
                </div>
                <div className="sm:col-span-2">
                  <label className="label-text">Exact monthly grocery budget in ₹ (optional)</label>
                  <input
                    type="number"
                    min={500}
                    max={200000}
                    value={form.monthly_food_budget_inr}
                    onChange={(e) => setForm({ ...form, monthly_food_budget_inr: e.target.value })}
                    className="input-field max-w-xs"
                    placeholder="e.g. 4500"
                  />
                </div>
              </div>
            </div>
          )}

          {step === 5 && (
            <div className="space-y-5">
              <div>
                <h1 className="font-serif text-3xl font-semibold text-ink">Choose your wellness focus</h1>
                <p className="mt-1 text-sm text-ink-secondary">
                  Select <strong>one or more</strong> areas to personalize your routine, nutrition, fitness, mental wellness &amp; Swastha AI.
                </p>
              </div>
              <div className="grid grid-cols-1 gap-2.5 sm:grid-cols-2">
                {availableGoals.map((g) => {
                  const selected = form.wellness_goals_json.includes(g.label);
                  return (
                    <button
                      key={g.label}
                      type="button"
                      onClick={() => toggleGoal(g.label)}
                      className={`rounded-md border px-3.5 py-2.5 text-left text-xs font-medium transition-colors ${
                        selected
                          ? 'border-forest bg-forest-light font-semibold text-forest'
                          : 'border-line bg-white text-ink hover:bg-ivory-muted'
                      }`}
                    >
                      {selected ? '✓ ' : ''}{g.label}
                    </button>
                  );
                })}
              </div>

              <div className="flex gap-2">
                <input
                  value={customGoal}
                  onChange={(e) => setCustomGoal(e.target.value)}
                  onKeyDown={(e) => {
                    if (e.key === 'Enter') {
                      e.preventDefault();
                      addCustomGoal();
                    }
                  }}
                  placeholder="Add your own focus (e.g. Run 5K, Cook millet dinners)..."
                  className="input-field flex-1 text-xs"
                />
                <button type="button" onClick={addCustomGoal} className="btn-secondary shrink-0 px-3 py-2 text-xs">
                  <Plus className="h-3.5 w-3.5" /> Add
                </button>
              </div>

              {form.wellness_goals_json.length > 0 && (
                <p className="text-xs text-forest font-medium">
                  {form.wellness_goals_json.length} focus area(s) selected
                </p>
              )}

              <div className="space-y-2.5 border-t border-line pt-4 text-sm text-ink">
                <label className="flex items-center gap-2.5">
                  <input
                    type="checkbox"
                    checked={form.create_starter_routine}
                    onChange={(e) => setForm({ ...form, create_starter_routine: e.target.checked })}
                  />
                  Generate a starter daily routine anchored to my wake-up time ({form.wake_time})
                </label>
                <label className="flex items-center gap-2.5">
                  <input
                    type="checkbox"
                    checked={form.ai_context_consent}
                    onChange={(e) => setForm({ ...form, ai_context_consent: e.target.checked })}
                  />
                  Allow Swastha AI (Gemini) to analyze my profile for recommendations across all 4 pillars
                </label>
              </div>
            </div>
          )}

          {step === 6 && planSummary && (
            <div className="space-y-5">
              <div className="flex items-center gap-3 text-status-success">
                <CheckCircle2 className="h-7 w-7" />
                <h1 className="font-serif text-3xl font-semibold text-ink">Your personalized plan is ready</h1>
              </div>
              <p className="text-xs text-ink-secondary">{planSummary.method}</p>

              {planSummary.ai_analysis && (
                <div className="rounded-md border border-forest/30 bg-sage-light/40 p-5">
                  <p className="inline-flex items-center gap-1.5 text-xs font-bold uppercase tracking-wider text-forest">
                    <Sparkles className="h-3.5 w-3.5 text-terracotta" /> Gemini AI Profile Analysis
                  </p>
                  <p className="mt-2 whitespace-pre-line text-sm leading-relaxed text-ink">
                    {planSummary.ai_analysis}
                  </p>
                </div>
              )}

              {planSummary.food_expenditure && (
                <div className="grid grid-cols-3 gap-3 text-center">
                  <div className="rounded-md border border-line bg-ivory p-3">
                    <p className="text-[11px] uppercase text-ink-secondary">Est. Daily</p>
                    <p className="mt-1 font-serif text-xl font-semibold text-forest">
                      ₹{planSummary.food_expenditure.daily_inr.toLocaleString('en-IN')}
                    </p>
                  </div>
                  <div className="rounded-md border border-line bg-ivory p-3">
                    <p className="text-[11px] uppercase text-ink-secondary">Est. Weekly</p>
                    <p className="mt-1 font-serif text-xl font-semibold text-forest">
                      ₹{planSummary.food_expenditure.weekly_inr.toLocaleString('en-IN')}
                    </p>
                  </div>
                  <div className="rounded-md border border-line bg-ivory p-3">
                    <p className="text-[11px] uppercase text-ink-secondary">Est. Monthly</p>
                    <p className="mt-1 font-serif text-xl font-semibold text-forest">
                      ₹{planSummary.food_expenditure.monthly_inr.toLocaleString('en-IN')}
                    </p>
                  </div>
                </div>
              )}

              <div className="rounded-md border border-line bg-ivory p-5">
                <h2 className="text-xs font-semibold uppercase tracking-wider text-ink-secondary">
                  What shaped your plan &amp; Health Card
                </h2>
                <ul className="mt-3 space-y-1.5 text-sm text-ink">
                  {planSummary.influencing_factors.map((f, i) => <li key={i}>• {f}</li>)}
                </ul>
              </div>

              <div className="rounded-md border border-line bg-white p-5">
                <h2 className="text-xs font-semibold uppercase tracking-wider text-forest">
                  Starter recommendations
                </h2>
                <ul className="mt-3 space-y-2 text-sm text-ink">
                  {planSummary.starter_recommendations.map((r, i) => <li key={i}>• {r}</li>)}
                </ul>
              </div>

              <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
                <button type="button" onClick={() => router.push('/dashboard/health-card')} className="btn-secondary w-full py-3">
                  View My Health Card
                </button>
                <button type="button" onClick={() => router.push('/dashboard')} className="btn-primary w-full py-3">
                  Go to My Dashboard <ArrowRight className="h-4 w-4" />
                </button>
              </div>
            </div>
          )}

          {step < 6 && (
            <div className="mt-8 flex items-center justify-between border-t border-line pt-6">
              {step > 1 ? (
                <button
                  type="button"
                  disabled={submitting}
                  onClick={() => {
                    setError('');
                    setStep(step - 1);
                  }}
                  className="btn-secondary"
                >
                  <ArrowLeft className="h-4 w-4" /> Back
                </button>
              ) : (
                <span />
              )}
              {step < 5 ? (
                <button type="button" onClick={handleNext} className="btn-primary">
                  Continue <ArrowRight className="h-4 w-4" />
                </button>
              ) : (
                <button type="button" onClick={finishSetup} disabled={submitting} className="btn-primary">
                  {submitting ? (
                    <>
                      <Loader2 className="h-4 w-4 animate-spin" /> Analyzing with AI...
                    </>
                  ) : (
                    <>
                      Generate Starter Plan <Sparkles className="h-4 w-4" />
                    </>
                  )}
                </button>
              )}
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
