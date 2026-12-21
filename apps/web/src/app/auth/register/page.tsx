'use client';

import React, { useState } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { BrandLogo } from '@/components/BrandMark';
import { useAuth } from '@/components/AuthProvider';
import { apiFetch } from '@/lib/api';

export default function RegisterPage() {
  const router = useRouter();
  const { refreshUser } = useAuth();
  const [fullName, setFullName] = useState('');
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      await apiFetch('/auth/register', {
        method: 'POST',
        body: JSON.stringify({ full_name: fullName, email, password }),
      });
      await refreshUser();
      router.push('/onboarding');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to create account.');
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-ivory px-5 py-12">
      <Link href="/" className="mb-8"><BrandLogo showTagline /></Link>

      <div className="surface-card w-full max-w-md p-8">
        <h1 className="font-serif text-3xl font-semibold text-ink">Create your account</h1>
        <p className="mt-2 text-sm text-ink-secondary">
          Start with a blank, private wellness workspace tailored around your routine and preferences.
        </p>

        {error && (
          <div role="alert" className="mt-5 rounded-md border border-status-error/30 bg-red-50 px-4 py-3 text-sm text-status-error">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="mt-6 space-y-4">
          <div>
            <label htmlFor="name" className="label-text">Full name</label>
            <input
              id="name"
              type="text"
              required
              minLength={2}
              value={fullName}
              onChange={(e) => setFullName(e.target.value)}
              className="input-field"
              placeholder="Your name"
            />
          </div>
          <div>
            <label htmlFor="email" className="label-text">Email address</label>
            <input
              id="email"
              type="email"
              required
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="input-field"
              placeholder="you@example.com"
            />
          </div>
          <div>
            <label htmlFor="password" className="label-text">Password</label>
            <input
              id="password"
              type="password"
              required
              minLength={8}
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="input-field"
              placeholder="Minimum 8 characters"
            />
          </div>
          <button type="submit" disabled={submitting} className="btn-primary w-full py-2.5">
            {submitting ? 'Creating account...' : 'Create Account & Continue'}
          </button>
        </form>

        <p className="mt-5 text-[11px] leading-relaxed text-ink-secondary">
          By registering, you acknowledge our{' '}
          <Link href="/legal/privacy" className="underline">Privacy Policy</Link> and{' '}
          <Link href="/legal/medical-disclaimer" className="underline">Medical Disclaimer</Link>.
        </p>

        <p className="mt-5 text-center text-sm text-ink-secondary">
          Already have an account?{' '}
          <Link href="/auth/login" className="font-medium text-forest hover:underline">Sign In</Link>
        </p>
      </div>
    </div>
  );
}
