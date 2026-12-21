'use client';

import React, { useState } from 'react';
import Link from 'next/link';
import { useRouter } from 'next/navigation';
import { BrandLogo } from '@/components/BrandMark';
import { useAuth } from '@/components/AuthProvider';
import { apiFetch } from '@/lib/api';

export default function LoginPage() {
  const router = useRouter();
  const { refreshUser } = useAuth();
  const [email, setEmail] = useState('');
  const [password, setPassword] = useState('');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      await apiFetch('/auth/login', {
        method: 'POST',
        body: JSON.stringify({ email, password }),
      });
      const user = await refreshUser();
      if (user && !user.onboarding_completed) {
        router.push('/onboarding');
      } else {
        router.push('/dashboard');
      }
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to sign in.');
    } finally {
      setSubmitting(false);
    }
  };

  const fillDemo = (kind: 'user' | 'admin') => {
    if (kind === 'user') {
      setEmail('demo@swastha-assist.local');
      setPassword('SwasthaDemo!2026');
    } else {
      setEmail('admin@swastha-assist.local');
      setPassword('SwasthaAdmin!2026');
    }
  };

  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-ivory px-5 py-12">
      <Link href="/" className="mb-8"><BrandLogo showTagline /></Link>

      <div className="surface-card w-full max-w-md p-8">
        <h1 className="font-serif text-3xl font-semibold text-ink">Welcome back</h1>
        <p className="mt-2 text-sm text-ink-secondary">
          Sign in to continue your daily routine, nutrition, and health workspace.
        </p>

        {error && (
          <div role="alert" className="mt-5 rounded-md border border-status-error/30 bg-red-50 px-4 py-3 text-sm text-status-error">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="mt-6 space-y-4">
          <div>
            <label htmlFor="email" className="label-text">Email address</label>
            <input
              id="email"
              type="email"
              required
              autoComplete="email"
              value={email}
              onChange={(e) => setEmail(e.target.value)}
              className="input-field"
              placeholder="you@example.com"
            />
          </div>
          <div>
            <div className="flex items-center justify-between">
              <label htmlFor="password" className="label-text">Password</label>
              <Link href="/auth/forgot-password" className="text-xs text-forest hover:underline">
                Forgot password?
              </Link>
            </div>
            <input
              id="password"
              type="password"
              required
              autoComplete="current-password"
              value={password}
              onChange={(e) => setPassword(e.target.value)}
              className="input-field"
              placeholder="Enter your password"
            />
          </div>
          <button type="submit" disabled={submitting} className="btn-primary w-full py-2.5">
            {submitting ? 'Signing in...' : 'Sign In'}
          </button>
        </form>

        <div className="mt-6 border-t border-line pt-5">
          <p className="text-xs font-medium text-ink-secondary">Explore with synthetic demonstration accounts:</p>
          <div className="mt-2.5 grid grid-cols-2 gap-2">
            <button type="button" onClick={() => fillDemo('user')} className="btn-secondary py-2 text-xs">
              Fill Demo User
            </button>
            <button type="button" onClick={() => fillDemo('admin')} className="btn-secondary py-2 text-xs">
              Fill Demo Admin
            </button>
          </div>
          <p className="mt-2 text-[11px] text-ink-secondary">
            Demo accounts contain clearly labeled synthetic records for testing only.
          </p>
        </div>

        <p className="mt-6 text-center text-sm text-ink-secondary">
          New to Swastha Assist?{' '}
          <Link href="/auth/register" className="font-medium text-forest hover:underline">
            Create an account
          </Link>
        </p>
      </div>
    </div>
  );
}
