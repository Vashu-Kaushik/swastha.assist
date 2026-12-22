'use client';

import Link from 'next/link';
import React, { useState } from 'react';
import { Menu, X, Globe, Type } from 'lucide-react';
import { BrandLogo } from '@/components/BrandMark';
import { useAuth } from '@/components/AuthProvider';
import { ScrollProgressBar } from '@/components/MotionPrimitives';

export function PublicNav() {
  const { user, locale, setLocale, seniorMode, toggleSeniorMode, t } = useAuth();
  const [open, setOpen] = useState(false);

  const navLinks = [
    { href: '/', label: t.nav.home },
    { href: '/#approach', label: t.nav.approach },
    { href: '/#programs', label: t.nav.programs },
    { href: '/library', label: t.nav.library },
    { href: '/#privacy', label: t.nav.about },
  ];

  return (
    <>
      <header className="sticky top-0 z-40 border-b border-line bg-ivory/95 backdrop-blur-sm">
        <div className="mx-auto flex h-16 max-w-editorial items-center justify-between px-5 lg:px-10">
          <Link href="/" className="shrink-0 transition-opacity hover:opacity-85" aria-label="Swastha Assist home">
            <BrandLogo />
          </Link>

          <nav className="hidden items-center gap-6 lg:flex" aria-label="Primary navigation">
            {navLinks.map((item) => (
              <Link
                key={item.href}
                href={item.href}
                className="nav-glide-link whitespace-nowrap text-sm font-medium text-ink-secondary transition-colors hover:text-forest"
              >
                {item.label}
              </Link>
            ))}
          </nav>

        <div className="hidden items-center gap-2.5 lg:flex">
          <button
            type="button"
            onClick={toggleSeniorMode}
            title="Toggle larger senior-friendly text"
            className={`inline-flex items-center gap-1.5 rounded-md border px-2.5 py-1.5 text-xs font-medium transition-colors ${
              seniorMode
                ? 'border-forest bg-forest-light text-forest'
                : 'border-line bg-white text-ink-secondary hover:text-ink'
            }`}
          >
            <Type className="h-3.5 w-3.5" />
            <span>A+</span>
          </button>
          <button
            type="button"
            onClick={() => setLocale(locale === 'en' ? 'hi' : 'en')}
            className="inline-flex items-center gap-1.5 rounded-md border border-line bg-white px-2.5 py-1.5 text-xs font-medium text-ink-secondary transition-colors hover:text-ink"
            aria-label="Switch language"
          >
            <Globe className="h-3.5 w-3.5" />
            <span>{t.common.language}</span>
          </button>
          {user ? (
            <Link href="/dashboard" className="btn-primary py-2 px-4">
              Open Dashboard
            </Link>
          ) : (
            <>
              <Link href="/auth/login" className="px-3 py-2 text-sm font-medium text-ink hover:text-forest">
                {t.nav.signIn}
              </Link>
              <Link href="/auth/register" className="btn-primary py-2 px-4">
                {t.nav.getStarted}
              </Link>
            </>
          )}
        </div>

        <button
          type="button"
          className="inline-flex items-center justify-center rounded-md border border-line bg-white p-2 text-ink lg:hidden"
          onClick={() => setOpen((v) => !v)}
          aria-label="Toggle menu"
          aria-expanded={open}
        >
          {open ? <X className="h-5 w-5" /> : <Menu className="h-5 w-5" />}
        </button>
      </div>

      {open && (
        <div className="border-t border-line bg-white px-5 py-4 lg:hidden">
          <nav className="flex flex-col gap-3">
            {navLinks.map((item) => (
              <Link
                key={item.href}
                href={item.href}
                onClick={() => setOpen(false)}
                className="py-1.5 text-sm font-medium text-ink hover:text-forest"
              >
                {item.label}
              </Link>
            ))}
            <div className="my-2 border-t border-line" />
            <div className="flex items-center gap-2">
              <button
                type="button"
                onClick={() => setLocale(locale === 'en' ? 'hi' : 'en')}
                className="btn-secondary flex-1 py-2 text-xs"
              >
                <Globe className="h-3.5 w-3.5" /> {t.common.language}
              </button>
              <button
                type="button"
                onClick={toggleSeniorMode}
                className="btn-secondary flex-1 py-2 text-xs"
              >
                <Type className="h-3.5 w-3.5" /> {t.common.seniorMode}
              </button>
            </div>
            {user ? (
              <Link href="/dashboard" onClick={() => setOpen(false)} className="btn-primary w-full">
                Open Dashboard
              </Link>
            ) : (
              <div className="flex gap-2">
                <Link href="/auth/login" onClick={() => setOpen(false)} className="btn-secondary flex-1">
                  {t.nav.signIn}
                </Link>
                <Link href="/auth/register" onClick={() => setOpen(false)} className="btn-primary flex-1">
                  {t.nav.getStarted}
                </Link>
              </div>
            )}
          </nav>
        </div>
      )}
      </header>
      <ScrollProgressBar />
    </>
  );
}
