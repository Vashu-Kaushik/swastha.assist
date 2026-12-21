'use client';

import React, { createContext, useCallback, useContext, useEffect, useState } from 'react';
import { apiFetch } from '@/lib/api';
import { type Locale, translations } from '@/lib/i18n';

export interface UserProfileData {
  date_of_birth?: string | null;
  age_years?: number | null;
  gender?: string | null;
  region?: string | null;
  profession?: string | null;
  work_status?: string | null;
  work_hours_per_day?: number | null;
  shift_work?: boolean;
  wake_time?: string | null;
  bedtime?: string | null;
  activity_level?: string | null;
  fitness_experience?: string | null;
  dietary_preference?: string | null;
  regional_cuisine?: string | null;
  cooking_availability?: string | null;
  food_budget?: string | null;
  physical_limitations?: string | null;
  is_minor?: boolean;
  guardian_consent_confirmed?: boolean;
  guardian_name?: string | null;
  wellness_goals_json?: string[];
  bio?: string | null;
  avatar_url?: string | null;
  height_cm?: number | null;
  weight_kg?: number | null;
}

export interface UserData {
  id: string;
  email: string;
  full_name: string;
  role: string;
  is_verified: boolean;
  is_demo: boolean;
  onboarding_completed: boolean;
  profile: UserProfileData;
  preferences: {
    language: string;
    timezone: string;
    senior_mode: boolean;
    reduced_motion: boolean;
    ai_context_consent: boolean;
    spiritual_content_enabled: boolean;
    daily_hydration_goal_ml: number;
  };
}

interface AuthContextValue {
  user: UserData | null;
  loading: boolean;
  locale: Locale;
  seniorMode: boolean;
  t: (typeof translations)[Locale];
  refreshUser: () => Promise<UserData | null>;
  logout: () => Promise<void>;
  setLocale: (l: Locale) => void;
  toggleSeniorMode: () => void;
}

const AuthContext = createContext<AuthContextValue | null>(null);

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = useState<UserData | null>(null);
  const [loading, setLoading] = useState(true);
  const [locale, setLocaleState] = useState<Locale>('en');
  const [seniorMode, setSeniorMode] = useState(false);

  const refreshUser = useCallback(async (): Promise<UserData | null> => {
    try {
      const data = await apiFetch<UserData>('/auth/me');
      setUser(data);
      if (data.preferences?.language === 'hi' || data.preferences?.language === 'en') {
        setLocaleState(data.preferences.language);
      }
      if (typeof data.preferences?.senior_mode === 'boolean') {
        setSeniorMode(data.preferences.senior_mode);
      }
      return data;
    } catch {
      setUser(null);
      return null;
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    // Only non-sensitive UI preferences are persisted in localStorage
    try {
      const savedLang = localStorage.getItem('swastha_locale');
      if (savedLang === 'hi' || savedLang === 'en') setLocaleState(savedLang);
      const savedSenior = localStorage.getItem('swastha_senior_mode');
      if (savedSenior === 'true') setSeniorMode(true);
    } catch {
      // ignore storage errors
    }
    refreshUser();
  }, [refreshUser]);

  useEffect(() => {
    document.documentElement.classList.toggle('senior-mode', seniorMode);
    document.documentElement.lang = locale;
  }, [seniorMode, locale]);

  const setLocale = (l: Locale) => {
    setLocaleState(l);
    try {
      localStorage.setItem('swastha_locale', l);
    } catch {
      // ignore
    }
    if (user) {
      apiFetch('/profile', { method: 'PUT', body: JSON.stringify({ language: l }) }).catch(() => {});
    }
  };

  const toggleSeniorMode = () => {
    setSeniorMode((prev) => {
      const next = !prev;
      try {
        localStorage.setItem('swastha_senior_mode', String(next));
      } catch {
        // ignore
      }
      if (user) {
        apiFetch('/profile', { method: 'PUT', body: JSON.stringify({ senior_mode: next }) }).catch(() => {});
      }
      return next;
    });
  };

  const logout = async () => {
    try {
      await apiFetch('/auth/logout', { method: 'POST' });
    } catch {
      // ignore
    }
    setUser(null);
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        loading,
        locale,
        seniorMode,
        t: translations[locale],
        refreshUser,
        logout,
        setLocale,
        toggleSeniorMode,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const ctx = useContext(AuthContext);
  if (!ctx) throw new Error('useAuth must be used inside AuthProvider');
  return ctx;
}
