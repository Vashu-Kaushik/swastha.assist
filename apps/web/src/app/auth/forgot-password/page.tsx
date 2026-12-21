'use client';

import React, { useState } from 'react';
import Link from 'next/link';
import { BrandLogo } from '@/components/BrandMark';
import { apiFetch } from '@/lib/api';

export default function ForgotPasswordPage() {
  const [email, setEmail] = useState('');
  const [devToken, setDevToken] = useState('');
  const [newPassword, setNewPassword] = useState('');
  const [message, setMessage] = useState('');
  const [error, setError] = useState('');
  const [step, setStep] = useState<'request' | 'confirm' | 'done'>('request');

  const requestReset = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    try {
      const res = await apiFetch<{ message: string; dev_reset_token?: string }>(
        '/auth/password-reset/request',
        { method: 'POST', body: JSON.stringify({ email }) }
      );
      setMessage(res.message);
      if (res.dev_reset_token) setDevToken(res.dev_reset_token);
      setStep('confirm');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to request reset.');
    }
  };

  const confirmReset = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    try {
      const res = await apiFetch<{ message: string }>('/auth/password-reset/confirm', {
        method: 'POST',
        body: JSON.stringify({ email, reset_token: devToken, new_password: newPassword }),
      });
      setMessage(res.message);
      setStep('done');
    } catch (err) {
      setError(err instanceof Error ? err.message : 'Unable to reset password.');
    }
  };

  return (
    <div className="flex min-h-screen flex-col items-center justify-center bg-ivory px-5 py-12">
      <Link href="/" className="mb-8"><BrandLogo showTagline /></Link>
      <div className="surface-card w-full max-w-md p-8">
        <h1 className="font-serif text-3xl font-semibold text-ink">Reset password</h1>
        {message && <p className="mt-3 rounded-md border border-line bg-sage-light p-3 text-xs text-forest">{message}</p>}
        {error && <p className="mt-3 rounded-md border border-status-error/30 bg-red-50 p-3 text-xs text-status-error">{error}</p>}

        {step === 'request' && (
          <form onSubmit={requestReset} className="mt-6 space-y-4">
            <div>
              <label htmlFor="email" className="label-text">Account email</label>
              <input id="email" type="email" required value={email} onChange={(e) => setEmail(e.target.value)} className="input-field" />
            </div>
            <button type="submit" className="btn-primary w-full">Send reset token</button>
          </form>
        )}

        {step === 'confirm' && (
          <form onSubmit={confirmReset} className="mt-6 space-y-4">
            <div>
              <label htmlFor="tok" className="label-text">Reset token</label>
              <input id="tok" required value={devToken} onChange={(e) => setDevToken(e.target.value)} className="input-field" />
            </div>
            <div>
              <label htmlFor="np" className="label-text">New password</label>
              <input id="np" type="password" required minLength={8} value={newPassword} onChange={(e) => setNewPassword(e.target.value)} className="input-field" />
            </div>
            <button type="submit" className="btn-primary w-full">Update Password</button>
          </form>
        )}

        {step === 'done' && (
          <div className="mt-6">
            <Link href="/auth/login" className="btn-primary w-full">Return to Sign In</Link>
          </div>
        )}

        <p className="mt-6 text-center text-sm text-ink-secondary">
          <Link href="/auth/login" className="text-forest hover:underline">Back to Sign In</Link>
        </p>
      </div>
    </div>
  );
}
