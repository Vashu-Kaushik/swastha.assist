'use client';

import React, { useEffect, useState } from 'react';
import Link from 'next/link';
import { usePathname, useRouter } from 'next/navigation';
import {
  Activity,
  BarChart3,
  Bell,
  BookOpen,
  CalendarClock,
  ChefHat,
  ClipboardCheck,
  Compass,
  FileHeart,
  Globe,
  HeartPulse,
  LayoutDashboard,
  Leaf,
  LogOut,
  Menu,
  MessageSquareHeart,
  NotebookPen,
  ScrollText,
  Settings,
  Shield,
  Sparkles,
  Type,
  UserCircle2,
  Users,
  Utensils,
  X,
} from 'lucide-react';
import { BrandLogo } from '@/components/BrandMark';
import { useAuth } from '@/components/AuthProvider';
import { UserAvatar } from '@/components/UserAvatar';
import { cn } from '@/lib/utils';

export default function DashboardLayout({ children }: { children: React.ReactNode }) {
  const { user, loading, logout, locale, setLocale, seniorMode, toggleSeniorMode, t } = useAuth();
  const pathname = usePathname();
  const router = useRouter();
  const [mobileOpen, setMobileOpen] = useState(false);

  useEffect(() => {
    if (!loading && !user) {
      router.replace('/auth/login');
    }
  }, [loading, user, router]);

  if (loading || !user) {
    return (
      <div className="flex min-h-screen items-center justify-center bg-ivory text-sm text-ink-secondary">
        Loading your workspace...
      </div>
    );
  }

  const navGroups = [
    {
      label: '',
      items: [{ href: '/dashboard', label: t.sidebar.overview, icon: LayoutDashboard }],
    },
    {
      label: t.sidebar.dailyWellness,
      items: [
        { href: '/dashboard/routine', label: t.sidebar.myRoutine, icon: CalendarClock },
        { href: '/dashboard/nutrition', label: t.sidebar.nutrition, icon: Utensils },
        { href: '/dashboard/fitness', label: t.sidebar.fitness, icon: HeartPulse },
        { href: '/dashboard/mental-wellness', label: t.sidebar.mentalWellness, icon: Leaf },
      ],
    },
    {
      label: t.sidebar.myHealth,
      items: [
        { href: '/dashboard/assessments', label: t.sidebar.assessments, icon: ClipboardCheck },
        { href: '/dashboard/health-card', label: t.sidebar.healthCard, icon: FileHeart },
        { href: '/dashboard/journal', label: t.sidebar.healthJournal, icon: NotebookPen },
        { href: '/dashboard/insights', label: t.sidebar.insights, icon: BarChart3 },
      ],
    },
    {
      label: t.sidebar.explore,
      items: [
        { href: '/dashboard/healthy-kitchen', label: t.sidebar.healthyKitchen, icon: ChefHat },
        { href: '/dashboard/charaka', label: t.sidebar.charakaSamhita, icon: ScrollText },
        { href: '/dashboard/know-yourself', label: t.sidebar.knowYourself, icon: Compass },
        { href: '/dashboard/advice-corner', label: t.sidebar.adviceCorner, icon: Activity },
        { href: '/dashboard/library', label: t.sidebar.healthLibrary, icon: BookOpen },
        { href: '/dashboard/community', label: t.sidebar.community, icon: Users },
      ],
    },
    {
      label: t.sidebar.support,
      items: [
        { href: '/dashboard/assistant', label: t.sidebar.swasthaAI, icon: MessageSquareHeart },
        { href: '/dashboard/profile', label: 'My Profile', icon: UserCircle2 },
        { href: '/dashboard/settings', label: t.sidebar.settings, icon: Settings },
        ...(['admin', 'moderator', 'content_editor'].includes(user.role)
          ? [{ href: '/dashboard/admin', label: t.sidebar.admin, icon: Shield }]
          : []),
      ],
    },
  ];

  const handleLogout = async () => {
    await logout();
    router.push('/');
  };

  const renderNavLinks = (onNavigate?: () => void) => (
    <div className="space-y-5 px-3 py-4">
      {navGroups.map((group, gi) => (
        <div key={gi}>
          {group.label && (
            <p className="mb-1.5 px-3 text-[11px] font-bold uppercase tracking-wider text-ink-secondary">
              {group.label}
            </p>
          )}
          <div className="space-y-0.5">
            {group.items.map((item) => {
              const Icon = item.icon;
              const active = pathname === item.href;
              return (
                <Link
                  key={item.href}
                  href={item.href}
                  onClick={onNavigate}
                  className={cn(
                    'flex items-center gap-2.5 rounded-md px-3 py-2 text-sm transition-colors',
                    active
                      ? 'bg-forest text-white font-semibold'
                      : 'font-medium text-ink-secondary hover:bg-ivory-muted hover:text-ink'
                  )}
                >
                  <Icon className="h-4 w-4 shrink-0" aria-hidden="true" />
                  <span className="truncate">{item.label}</span>
                </Link>
              );
            })}
          </div>
        </div>
      ))}
    </div>
  );

  return (
    <div className="min-h-screen bg-ivory flex">
      {/* Desktop Left Sidebar */}
      <aside className="no-print hidden lg:flex lg:w-64 lg:shrink-0 lg:flex-col border-r border-line bg-white sticky top-0 h-screen">
        <div className="flex h-16 items-center border-b border-line px-5">
          <Link href="/dashboard"><BrandLogo /></Link>
        </div>
        <div className="flex-1 overflow-y-auto">{renderNavLinks()}</div>
        <div className="border-t border-line p-3">
          <button
            type="button"
            onClick={handleLogout}
            className="flex w-full items-center gap-2.5 rounded-md px-3 py-2 text-sm text-ink-secondary transition-colors hover:bg-ivory-muted hover:text-status-error"
          >
            <LogOut className="h-4 w-4" />
            <span>{t.sidebar.signOut}</span>
          </button>
        </div>
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 flex lg:hidden">
          <div className="fixed inset-0 bg-ink/30" onClick={() => setMobileOpen(false)} />
          <aside className="relative z-10 flex w-72 max-w-[82vw] flex-col bg-white h-full border-r border-line">
            <div className="flex h-16 items-center justify-between border-b border-line px-5">
              <BrandLogo />
              <button type="button" onClick={() => setMobileOpen(false)} className="p-1.5 text-ink" aria-label="Close menu">
                <X className="h-5 w-5" />
              </button>
            </div>
            <div className="flex-1 overflow-y-auto">{renderNavLinks(() => setMobileOpen(false))}</div>
            <div className="border-t border-line p-3">
              <button
                type="button"
                onClick={handleLogout}
                className="flex w-full items-center gap-2.5 rounded-md px-3 py-2 text-sm text-status-error"
              >
                <LogOut className="h-4 w-4" /> {t.sidebar.signOut}
              </button>
            </div>
          </aside>
        </div>
      )}

      {/* Main Content Area */}
      <div className="flex min-w-0 flex-1 flex-col">
        <header className="no-print sticky top-0 z-30 flex h-16 items-center justify-between border-b border-line bg-ivory/95 px-4 backdrop-blur-sm sm:px-6 lg:px-8">
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => setMobileOpen(true)}
              className="inline-flex rounded-md border border-line bg-white p-2 text-ink lg:hidden"
              aria-label="Open navigation menu"
            >
              <Menu className="h-5 w-5" />
            </button>
            <Link href="/dashboard" className="lg:hidden"><BrandLogo className="[&_svg]:h-7 [&_svg]:w-7 [&_span.font-serif]:text-base" /></Link>
            <p className="hidden text-xs text-ink-secondary lg:block">
              Personal preventive wellness workspace · Not a substitute for medical advice
            </p>
          </div>

          <div className="flex items-center gap-2">
            <button
              type="button"
              onClick={toggleSeniorMode}
              title="Toggle larger text for readability"
              className={cn(
                'inline-flex items-center gap-1 rounded-md border px-2.5 py-1.5 text-xs font-medium',
                seniorMode ? 'border-forest bg-forest-light text-forest' : 'border-line bg-white text-ink-secondary'
              )}
            >
              <Type className="h-3.5 w-3.5" /> A+
            </button>
            <button
              type="button"
              onClick={() => setLocale(locale === 'en' ? 'hi' : 'en')}
              className="inline-flex items-center gap-1 rounded-md border border-line bg-white px-2.5 py-1.5 text-xs font-medium text-ink-secondary hover:text-ink"
            >
              <Globe className="h-3.5 w-3.5" /> {t.common.language}
            </button>
            <Link
              href="/dashboard/settings#notifications"
              className="rounded-md border border-line bg-white p-2 text-ink-secondary hover:text-ink"
              aria-label="Notifications"
            >
              <Bell className="h-4 w-4" />
            </Link>
            <Link
              href="/dashboard/profile"
              className="inline-flex items-center gap-2 rounded-md border border-line bg-white py-1 pl-1 pr-2.5 text-xs font-medium text-ink transition-colors hover:border-forest"
              aria-label="Open my profile"
            >
              <UserAvatar name={user.full_name} avatarUrl={user.profile.avatar_url} size="sm" />
              <span className="hidden sm:inline">{user.full_name.split(' ')[0]}</span>
            </Link>
          </div>
        </header>

        {user.is_demo && (
          <div className="no-print border-b border-status-warning/25 bg-terracotta-light px-4 py-2 text-xs text-ink sm:px-6 lg:px-8">
            <span className="inline-flex items-center gap-1.5 font-medium text-status-warning">
              <Sparkles className="h-3.5 w-3.5" /> Demonstration Account:
            </span>{' '}
            This profile displays explicitly labeled synthetic records so you can explore every feature safely.
          </div>
        )}

        <main className="mx-auto w-full max-w-[1280px] flex-1 px-4 py-7 pb-24 sm:px-6 lg:px-8 lg:pb-12">
          {children}
        </main>
      </div>

      {/* Mobile Bottom Navigation */}
      <nav
        aria-label="Mobile navigation"
        className="no-print fixed bottom-0 left-0 right-0 z-30 flex items-center justify-around border-t border-line bg-white px-2 py-2 lg:hidden"
      >
        {[
          { href: '/dashboard', label: 'Home', icon: LayoutDashboard },
          { href: '/dashboard/routine', label: 'Routine', icon: CalendarClock },
          { href: '/dashboard/nutrition', label: 'Food', icon: Utensils },
          { href: '/dashboard/health-card', label: 'Card', icon: FileHeart },
          { href: '/dashboard/assistant', label: 'Guide', icon: MessageSquareHeart },
        ].map((item) => {
          const Icon = item.icon;
          const active = pathname === item.href;
          return (
            <Link
              key={item.href}
              href={item.href}
              className={cn(
                'flex flex-col items-center gap-1 rounded-md px-3 py-1 text-[11px]',
                active ? 'text-forest font-medium' : 'text-ink-secondary'
              )}
            >
              <Icon className="h-4 w-4" />
              <span>{item.label}</span>
            </Link>
          );
        })}
      </nav>
    </div>
  );
}
