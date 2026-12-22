'use client';

import React, { useState } from 'react';
import Link from 'next/link';
import {
  ArrowRight,
  CalendarClock,
  ChevronDown,
  FileHeart,
  HeartPulse,
  Leaf,
  Lock,
  ShieldCheck,
  Utensils,
} from 'lucide-react';
import { PublicNav } from '@/components/PublicNav';
import { PublicFooter } from '@/components/PublicFooter';
import {
  ParallaxTiltFrame,
  RevealOnScroll,
  SpotlightCard,
} from '@/components/MotionPrimitives';

const PILLARS = [
  {
    number: '01',
    title: 'Personalized Daily Routine',
    description:
      'Build schedules tailored to school, university, office, remote, night-shift, homemaker, or senior routines. Spot overlapping blocks, check daily balance, and export directly to your calendar.',
    href: '/dashboard/routine',
    icon: CalendarClock,
  },
  {
    number: '02',
    title: 'Indian Nutrition & Healthy Kitchen',
    description:
      'Plan practical, budget-conscious Indian meals grounded in local dals, millets, vegetables, and spices. Explore Healthy Kitchen guidance and traditional Satvik, Rajsik, and Tamsik context respectfully.',
    href: '/dashboard/nutrition',
    icon: Utensils,
  },
  {
    number: '03',
    title: 'Physical Fitness & Yoga Academy',
    description:
      'Follow beginner, intermediate, and advanced workouts alongside structured multi-day yoga lessons with Sanskrit names, clear instructions, rest timers, precautions, and contraindications.',
    href: '/dashboard/fitness',
    icon: HeartPulse,
  },
  {
    number: '04',
    title: 'Mental Wellness & Know Yourself',
    description:
      'Track daily mood, stress, and energy privately. Practice guided breathing and optional traditional contemplative exercises, and reflect deeply inside the Know Yourself workspace.',
    href: '/dashboard/mental-wellness',
    icon: Leaf,
  },
];

const FAQS = [
  {
    q: 'Is Swastha Assist a replacement for doctors or medical care?',
    a: 'No. Swastha Assist is a preventive lifestyle and personal health-organization platform. It does not diagnose medical conditions, prescribe medicines, or claim that traditional practices cure diseases. Always consult a qualified healthcare professional for medical decisions.',
  },
  {
    q: 'How are traditional concepts like Satvik, Rajsik, and Tamsik presented?',
    a: 'They are presented respectfully as cultural and philosophical traditions from classical Indian texts, clearly distinguished from scientifically established nutrition science. No food choice makes a person morally superior or inferior.',
  },
  {
    q: 'Do core features work without paid AI API credentials?',
    a: 'Yes. Routine planning, meal planning, fitness, yoga, assessments, Know Yourself reflections, analytics, and the Digital Health Card work completely using deterministic, transparent rules. When no external LLM key is configured, Swastha AI honestly uses its grounded rule-based fallback.',
  },
  {
    q: 'Are my health card documents and mental wellness entries private?',
    a: 'Yes. Uploaded documents sit in private storage outside public web folders and download only through short-lived signed tokens. Mental wellness logs and reflections are never shared automatically with family members or administrators.',
  },
  {
    q: 'Is Swastha Assist integrated with ABHA or ABDM?',
    a: 'Not currently. We never claim government or clinical integrations unless formally authorized and implemented. Your records stay isolated inside your account and can be exported or deleted at any time.',
  },
];

export default function LandingPage() {
  const [openFaq, setOpenFaq] = useState<number | null>(0);
  const heroGlowRef = React.useRef<HTMLDivElement | null>(null);

  const handleHeroMove = (e: React.MouseEvent<HTMLElement>) => {
    const glow = heroGlowRef.current;
    if (!glow) return;
    const rect = e.currentTarget.getBoundingClientRect();
    const x = ((e.clientX - rect.left) / rect.width) * 100;
    const y = ((e.clientY - rect.top) / rect.height) * 100;
    glow.style.opacity = '1';
    glow.style.background = `radial-gradient(640px circle at ${x.toFixed(1)}% ${y.toFixed(1)}%, rgba(120, 150, 129, 0.11), rgba(183, 121, 76, 0.05) 38%, transparent 70%)`;
  };

  const handleHeroLeave = () => {
    if (heroGlowRef.current) {
      heroGlowRef.current.style.opacity = '0';
    }
  };

  return (
    <div className="min-h-screen bg-ivory text-ink overflow-x-clip">
      <PublicNav />

      {/* 1. Editorial Split-Layout Hero with cursor-glide aura & living hero image */}
      <section
        onMouseMove={handleHeroMove}
        onMouseLeave={handleHeroLeave}
        className="relative mx-auto max-w-editorial px-5 pb-16 pt-12 lg:px-10 lg:pb-24 lg:pt-20"
      >
        {/* Whisper-soft sunlit cursor-glide aura (editorial, never flashy) */}
        <div
          ref={heroGlowRef}
          aria-hidden="true"
          className="pointer-events-none absolute inset-0 opacity-0 transition-opacity duration-500"
        />

        <div className="relative z-10 grid grid-cols-1 items-center gap-12 lg:grid-cols-12 lg:gap-14">
          <div className="lg:col-span-6">
            <p className="hero-rise text-xs font-bold uppercase tracking-[0.14em] text-terracotta">
              Ancient wisdom. Modern wellness.
            </p>
            <h1 className="hero-rise hero-delay-1 mt-4 font-serif text-4xl font-semibold leading-[1.1] tracking-tight text-ink sm:text-5xl lg:text-[3.6rem]">
              Good health begins with the way you live.
            </h1>
            <p className="hero-rise hero-delay-2 mt-6 max-w-xl text-base font-medium leading-relaxed text-ink-secondary sm:text-lg">
              Build healthier routines, discover balanced nutrition, strengthen your body and care
              for your mind — with guidance shaped around your life.
            </p>
            <div className="hero-rise hero-delay-3 mt-9 flex flex-col gap-3 sm:flex-row sm:items-center">
              <Link href="/auth/register" className="btn-primary group px-6 py-3">
                Start Your Wellness Journey
                <ArrowRight className="h-4 w-4 transition-transform duration-300 group-hover:translate-x-1" />
              </Link>
              <a href="#approach" className="btn-secondary px-6 py-3">
                Explore Swastha Assist
              </a>
            </div>
            <p className="hero-rise hero-delay-4 mt-5 text-xs text-ink-secondary">
              Free demonstration workspace · English &amp; हिंदी · No credit card required
            </p>
          </div>

          <div className="lg:col-span-6">
            <ParallaxTiltFrame
              src="/images/hero-wellness.jpg"
              alt="Woman preparing morning herbal tea in a sunlit contemporary Indian kitchen with tulsi plant and brass kettle"
              imgClassName="aspect-[4/3]"
              breathing
              scrollParallax
              priorityReveal
              maxTilt={3.5}
            />
            <p className="hero-rise hero-delay-4 mt-2.5 text-right text-xs text-ink-secondary">
              Quiet morning habits grounded in everyday Indian living.
            </p>
          </div>
        </div>
      </section>

      {/* 2. Four Wellness Pillars (Varied horizontal editorial bands) */}
      <section id="approach" className="border-y border-line bg-white">
        <div className="mx-auto max-w-editorial px-5 py-20 lg:px-10">
          <RevealOnScroll className="max-w-2xl">
            <p className="text-xs font-semibold uppercase tracking-[0.14em] text-forest">
              Our Approach
            </p>
            <h2 className="mt-3 font-serif text-3xl font-semibold tracking-tight text-ink sm:text-4xl">
              Four foundations of steady, everyday well-being.
            </h2>
            <p className="mt-4 text-base leading-relaxed text-ink-secondary">
              Rather than chasing quick fixes or isolated trackers, Swastha Assist brings daily
              rhythm, practical food, sustainable movement, and reflective mental health together in
              one calm workspace.
            </p>
          </RevealOnScroll>

          <div className="mt-14 divide-y divide-line border-y border-line">
            {PILLARS.map((pillar, idx) => {
              const Icon = pillar.icon;
              return (
                <RevealOnScroll key={pillar.number} delay={idx * 70}>
                  <div className="pillar-row group grid grid-cols-1 items-start gap-6 rounded-sm py-8 md:grid-cols-12 md:items-center">
                    <div className="flex items-center gap-4 md:col-span-4">
                      <span className="font-serif text-2xl font-semibold text-terracotta transition-transform duration-300 group-hover:scale-110">
                        {pillar.number}
                      </span>
                      <Icon
                        className="h-5 w-5 text-forest transition-transform duration-300 group-hover:-translate-y-0.5"
                        aria-hidden="true"
                      />
                      <h3 className="text-lg font-semibold text-ink transition-colors duration-200 group-hover:text-forest">
                        {pillar.title}
                      </h3>
                    </div>
                    <p className="text-sm leading-relaxed text-ink-secondary md:col-span-6">
                      {pillar.description}
                    </p>
                    <div className="md:col-span-2 md:text-right">
                      <Link
                        href={pillar.href}
                        className="inline-flex items-center gap-1.5 text-sm font-medium text-forest hover:underline"
                      >
                        Explore{' '}
                        <ArrowRight className="h-3.5 w-3.5 transition-transform duration-300 group-hover:translate-x-1" />
                      </Link>
                    </div>
                  </div>
                </RevealOnScroll>
              );
            })}
          </div>
        </div>
      </section>

      {/* 3. Stages of Life */}
      <section id="programs" className="mx-auto max-w-editorial px-5 py-20 lg:px-10">
        <div className="grid grid-cols-1 items-end gap-6 lg:grid-cols-12">
          <RevealOnScroll className="lg:col-span-7" variant="left">
            <p className="text-xs font-semibold uppercase tracking-[0.14em] text-terracotta">
              Life Stages
            </p>
            <h2 className="mt-3 font-serif text-3xl font-semibold tracking-tight text-ink sm:text-4xl">
              Thoughtful guidance across every chapter of life.
            </h2>
          </RevealOnScroll>
          <RevealOnScroll className="lg:col-span-5" variant="right" delay={90}>
            <p className="text-sm leading-relaxed text-ink-secondary">
              Personalization respects age, work hours, shift schedules, dietary preferences, and
              accessibility needs — without stereotyping ability or imposing restrictive targets.
            </p>
          </RevealOnScroll>
        </div>

        <div className="mt-12 grid grid-cols-1 gap-8 md:grid-cols-3">
          <RevealOnScroll as="article" className="group flex flex-col" delay={0}>
            <ParallaxTiltFrame
              src="/images/student-routine.jpg"
              alt="Indian university student studying and journaling beside a sunlit window"
              imgClassName="aspect-[16/10]"
              maxTilt={3.5}
            />
            <h3 className="mt-5 font-serif text-xl font-medium text-ink transition-colors duration-200 group-hover:text-forest">
              Adolescents &amp; Students
            </h3>
            <p className="mt-2 text-sm leading-relaxed text-ink-secondary">
              Study-life pacing, sleep support, menstrual &amp; reproductive health education, and
              protective safeguards that prevent restrictive diets or adult BMI labels for minors.
            </p>
          </RevealOnScroll>

          <RevealOnScroll as="article" className="group flex flex-col" delay={110}>
            <ParallaxTiltFrame
              src="/images/yoga-movement.jpg"
              alt="Indian adult practicing calm seated yoga twist on a natural jute mat"
              imgClassName="aspect-[16/10]"
              maxTilt={3.5}
            />
            <h3 className="mt-5 font-serif text-xl font-medium text-ink transition-colors duration-200 group-hover:text-forest">
              Working Adults &amp; Homemakers
            </h3>
            <p className="mt-2 text-sm leading-relaxed text-ink-secondary">
              Practical desk-reset mobility, night-shift circadian schedules, realistic meal prep
              with everyday Indian staples, and structured stress check-ins.
            </p>
          </RevealOnScroll>

          <RevealOnScroll as="article" className="group flex flex-col" delay={220}>
            <ParallaxTiltFrame
              src="/images/senior-walk.jpg"
              alt="Indian senior couple enjoying a calm morning walk on a leafy park path"
              imgClassName="aspect-[16/10]"
              maxTilt={3.5}
            />
            <h3 className="mt-5 font-serif text-xl font-medium text-ink transition-colors duration-200 group-hover:text-forest">
              Senior Citizens
            </h3>
            <p className="mt-2 text-sm leading-relaxed text-ink-secondary">
              Gentle chair yoga, fall-prevention education, organized medication records, social
              well-being reminders, and a one-click larger-text accessibility mode.
            </p>
          </RevealOnScroll>
        </div>
      </section>

      {/* 4. How it works (Quiet horizontal strip) */}
      <section className="border-y border-line bg-sage-light/60">
        <div className="mx-auto max-w-editorial px-5 py-16 lg:px-10">
          <RevealOnScroll>
            <h2 className="font-serif text-2xl font-semibold text-ink sm:text-3xl">
              How Swastha Assist works
            </h2>
          </RevealOnScroll>
          <div className="mt-10 grid grid-cols-1 gap-8 md:grid-cols-3">
            {[
              {
                step: 'Step 1',
                title: 'Share what shapes your day',
                text: 'Complete a gentle 6-step setup covering schedule, regional food preferences, and goals. Skip any optional field and update anytime.',
              },
              {
                step: 'Step 2',
                title: 'Start with transparent plans',
                text: 'Receive a rule-based routine, balanced Indian meal plan, and beginner-safe movement path showing exactly what influenced each recommendation.',
              },
              {
                step: 'Step 3',
                title: 'Track, reflect & organize',
                text: 'Log sleep, mood, hygiene assessments, and medical documents inside your private workspace — reviewing real trends at your own pace.',
              },
            ].map((item, idx) => (
              <RevealOnScroll key={item.step} delay={idx * 90}>
                <div className="group border-t border-forest/20 pt-5 transition-all duration-300 hover:border-forest hover:-translate-y-0.5">
                  <p className="text-xs font-semibold uppercase tracking-wider text-forest">{item.step}</p>
                  <h3 className="mt-2 text-base font-medium text-ink transition-colors group-hover:text-forest">
                    {item.title}
                  </h3>
                  <p className="mt-2 text-sm leading-relaxed text-ink-secondary">{item.text}</p>
                </div>
              </RevealOnScroll>
            ))}
          </div>
        </div>
      </section>

      {/* 5. Healthy Kitchen & Indian Nutrition */}
      <section className="mx-auto max-w-editorial px-5 py-20 lg:px-10">
        <div className="grid grid-cols-1 items-center gap-12 lg:grid-cols-12">
          <div className="grid grid-cols-2 gap-4 lg:col-span-6">
            <RevealOnScroll className="col-span-2" variant="scale">
              <ParallaxTiltFrame
                src="/images/wellness-bowl.jpg"
                alt="Colorful homemade Indian whole-food lunch bowl with turmeric khichdi, sprouted moong salad, and ginger-tulsi tea"
                imgClassName="aspect-[16/9]"
                maxTilt={3}
              />
            </RevealOnScroll>
            <RevealOnScroll className="col-span-2 sm:col-span-1" delay={100} variant="up">
              <ParallaxTiltFrame
                src="/images/morning-sunrise.jpg"
                alt="Serene early-morning Indian courtyard filled with golden sunlight and greenery"
                imgClassName="aspect-[16/10]"
                maxTilt={3.5}
              />
            </RevealOnScroll>
            <RevealOnScroll className="col-span-2 sm:col-span-1" delay={180} variant="up">
              <SpotlightCard className="surface-card flex h-full flex-col justify-center p-5">
                <p className="text-xs font-bold uppercase tracking-wider text-terracotta">
                  Track &amp; Reflect
                </p>
                <p className="mt-2 font-serif text-lg font-semibold text-ink">Food Diary &amp; Macro Ring</p>
                <p className="mt-1.5 text-xs leading-relaxed text-ink-secondary">
                  Log Indian meals in one tap, monitor protein, carbs, fats &amp; fiber, and explore Satvik living practices.
                </p>
              </SpotlightCard>
            </RevealOnScroll>
          </div>

          <RevealOnScroll className="lg:col-span-6" variant="right" delay={80}>
            <p className="text-xs font-semibold uppercase tracking-[0.14em] text-forest">
              Healthy Kitchen
            </p>
            <h2 className="mt-3 font-serif text-3xl font-semibold tracking-tight text-ink sm:text-4xl">
              Everyday Indian meals, sensibly planned.
            </h2>
            <p className="mt-4 text-base leading-relaxed text-ink-secondary">
              Plan breakfasts, lunches, snacks, and dinners around affordable staples you already
              cook at home. Swap meals in one click, generate weekly grocery lists, and learn
              practical storage, hygiene, and waste-reduction habits.
            </p>
            <ul className="mt-6 space-y-2.5 text-sm text-ink">
              <li className="flex items-start gap-2.5 transition-transform duration-200 hover:translate-x-1">
                <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-terracotta" />
                Food composition entries clearly cite ICMR-NIN IFCT reference context.
              </li>
              <li className="flex items-start gap-2.5 transition-transform duration-200 hover:translate-x-1">
                <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-terracotta" />
                Vegetarian, vegan, eggetarian, Jain, and regional Indian dish filters.
              </li>
              <li className="flex items-start gap-2.5 transition-transform duration-200 hover:translate-x-1">
                <span className="mt-1.5 h-1.5 w-1.5 shrink-0 rounded-full bg-terracotta" />
                Spices and herbs include interaction warnings — never unverified cure claims.
              </li>
            </ul>
            <Link href="/dashboard/healthy-kitchen" className="btn-secondary group mt-8">
              Visit Healthy Kitchen{' '}
              <ArrowRight className="h-4 w-4 transition-transform duration-300 group-hover:translate-x-1" />
            </Link>
          </RevealOnScroll>
        </div>
      </section>

      {/* 6. Digital Health Card & Assessments */}
      <section className="border-y border-line bg-white">
        <div className="mx-auto max-w-editorial px-5 py-20 lg:px-10">
          <div className="grid grid-cols-1 items-center gap-12 lg:grid-cols-12">
            <RevealOnScroll className="lg:col-span-6" variant="left">
              <p className="text-xs font-semibold uppercase tracking-[0.14em] text-forest">
                Digital Health Card
              </p>
              <h2 className="mt-3 font-serif text-3xl font-semibold tracking-tight text-ink sm:text-4xl">
                Keep your measurements and reports organized, on your terms.
              </h2>
              <p className="mt-4 text-base leading-relaxed text-ink-secondary">
                Store blood pressure, glucose, heart rate, allergies, medications, prescriptions,
                and lab PDFs inside a private vault. Share selected items with a doctor via
                time-limited, revocable access links backed by audit logs.
              </p>
              <div className="mt-7 grid grid-cols-2 gap-4 text-sm">
                <div className="border-l-2 border-forest pl-3.5 transition-transform duration-200 hover:translate-x-1">
                  <p className="font-medium text-ink">No public QR codes</p>
                  <p className="mt-1 text-xs text-ink-secondary">Every download uses an expiring signed token.</p>
                </div>
                <div className="border-l-2 border-terracotta pl-3.5 transition-transform duration-200 hover:translate-x-1">
                  <p className="font-medium text-ink">Honest labeling</p>
                  <p className="mt-1 text-xs text-ink-secondary">Self-entered values are never marked clinically verified.</p>
                </div>
              </div>
              <Link href="/dashboard/health-card" className="btn-primary group mt-8">
                Explore Health Card{' '}
                <FileHeart className="h-4 w-4 transition-transform duration-300 group-hover:scale-110" />
              </Link>
            </RevealOnScroll>

            <RevealOnScroll className="lg:col-span-6" variant="scale" delay={100}>
              <SpotlightCard tilt className="rounded-lg border border-line bg-ivory p-6 sm:p-8">
                <div className="flex items-center justify-between border-b border-line pb-4">
                  <div>
                    <p className="text-xs font-semibold uppercase tracking-wider text-ink-secondary">
                      Structural Preview
                    </p>
                    <p className="mt-1 font-serif text-xl text-ink">Personal Health Record</p>
                  </div>
                  <span className="inline-flex items-center gap-1.5 rounded-md border border-line bg-white px-2.5 py-1 text-xs font-medium text-forest">
                    <Lock className="h-3 w-3" /> Private Vault
                  </span>
                </div>
                <div className="mt-5 grid grid-cols-2 gap-4 sm:grid-cols-3">
                  {[
                    { label: 'Allergies', value: 'Recorded by you' },
                    { label: 'Medications', value: 'Active list & notes' },
                    { label: 'Emergency', value: 'Designated contact' },
                  ].map((item) => (
                    <div
                      key={item.label}
                      className="rounded-md border border-line bg-white p-3.5 transition-all duration-200 hover:-translate-y-0.5 hover:border-forest/35"
                    >
                      <p className="text-xs text-ink-secondary">{item.label}</p>
                      <p className="mt-1 text-sm font-medium text-ink">{item.value}</p>
                    </div>
                  ))}
                </div>
                <div className="mt-5 space-y-2.5 text-sm">
                  <div className="flex items-center justify-between rounded-md border border-line bg-white px-4 py-3 transition-transform duration-200 hover:translate-x-1">
                    <span>Healthy Sleep &amp; Hygiene Worksheets</span>
                    <span className="text-xs text-forest">Versioned</span>
                  </div>
                  <div className="flex items-center justify-between rounded-md border border-line bg-white px-4 py-3 transition-transform duration-200 hover:translate-x-1">
                    <span>Time-Limited Doctor Share Links</span>
                    <span className="text-xs text-terracotta">Revocable</span>
                  </div>
                  <div className="flex items-center justify-between rounded-md border border-line bg-white px-4 py-3 transition-transform duration-200 hover:translate-x-1">
                    <span>PDF/PNG Vault &amp; Audit History</span>
                    <span className="text-xs text-ink-secondary">Up to 10 MB</span>
                  </div>
                </div>
              </SpotlightCard>
            </RevealOnScroll>
          </div>
        </div>
      </section>

      {/* 7. Swastha AI & 8. Privacy */}
      <section id="privacy" className="mx-auto max-w-editorial px-5 py-20 lg:px-10">
        <div className="grid grid-cols-1 gap-8 lg:grid-cols-2">
          <RevealOnScroll delay={0}>
            <SpotlightCard className="surface-card h-full p-8">
              <p className="text-xs font-semibold uppercase tracking-[0.14em] text-terracotta">
                Supportive Assistant
              </p>
              <h2 className="mt-3 font-serif text-2xl font-semibold text-ink sm:text-3xl">
                Swastha AI — grounded, cautious, and optional.
              </h2>
              <p className="mt-4 text-sm leading-relaxed text-ink-secondary">
                Swastha AI retrieves relevant guidance from the Swastha Assist library, respects
                explicit context consent, escalates urgent or crisis language directly to verified
                Indian helplines (112, Tele-MANAS 14416), and requires confirmation before proposing
                changes to your plans.
              </p>
              <p className="mt-3 text-sm leading-relaxed text-ink-secondary">
                Supports Google Gemini API or Amazon Bedrock when configured — and clearly labels its
                deterministic rule-based fallback when no external AI key is supplied.
              </p>
            </SpotlightCard>
          </RevealOnScroll>

          <RevealOnScroll delay={120}>
            <SpotlightCard className="surface-card h-full p-8">
              <div className="flex items-center gap-2 text-forest">
                <ShieldCheck className="h-5 w-5" />
                <p className="text-xs font-semibold uppercase tracking-[0.14em]">
                  Privacy &amp; Responsibility
                </p>
              </div>
              <h2 className="mt-3 font-serif text-2xl font-semibold text-ink sm:text-3xl">
                Designed around dignity, consent, and clear boundaries.
              </h2>
              <p className="mt-4 text-sm leading-relaxed text-ink-secondary">
                Export your complete account data as JSON or delete your account permanently at any
                time. Sensitive health records are never kept in browser localStorage, and
                administrators do not receive unrestricted access to personal journals or health cards.
              </p>
              <p className="mt-3 text-sm leading-relaxed text-ink-secondary">
                Health Library articles cite public WHO, ICMR, NIN, and MoHFW sources and honestly
                indicate when content awaits clinical review.
              </p>
            </SpotlightCard>
          </RevealOnScroll>
        </div>
      </section>

      {/* 9. FAQ */}
      <section className="border-t border-line bg-white">
        <div className="mx-auto max-w-3xl px-5 py-20 lg:px-10">
          <RevealOnScroll>
            <h2 className="text-center font-serif text-3xl font-semibold text-ink">
              Frequently asked questions
            </h2>
          </RevealOnScroll>
          <div className="mt-10 divide-y divide-line border-y border-line">
            {FAQS.map((item, idx) => {
              const isOpen = openFaq === idx;
              return (
                <RevealOnScroll key={item.q} delay={idx * 45}>
                  <button
                    type="button"
                    onClick={() => setOpenFaq(isOpen ? null : idx)}
                    className="group flex w-full items-center justify-between gap-4 py-5 text-left text-base font-medium text-ink transition-colors hover:text-forest"
                    aria-expanded={isOpen}
                  >
                    <span>{item.q}</span>
                    <ChevronDown
                      className={`h-4 w-4 shrink-0 text-ink-secondary transition-transform duration-300 ${
                        isOpen ? 'rotate-180 text-forest' : 'group-hover:text-forest'
                      }`}
                    />
                  </button>
                  <div className={`faq-content ${isOpen ? 'is-open' : ''}`}>
                    <div>
                      <p className="pb-5 text-sm leading-relaxed text-ink-secondary">{item.a}</p>
                    </div>
                  </div>
                </RevealOnScroll>
              );
            })}
          </div>
        </div>
      </section>

      {/* 10. Final CTA */}
      <section className="border-t border-line bg-ivory">
        <RevealOnScroll className="mx-auto flex max-w-editorial flex-col items-start justify-between gap-6 px-5 py-16 lg:flex-row lg:items-center lg:px-10">
          <div>
            <h2 className="font-serif text-3xl font-semibold text-ink">
              Begin with one steady habit today.
            </h2>
            <p className="mt-2 text-sm text-ink-secondary">
              Create your private account or sign in with the clearly labeled demonstration workspace.
            </p>
          </div>
          <div className="flex flex-wrap gap-3">
            <Link href="/auth/register" className="btn-primary group px-6 py-3">
              Create Free Account
              <ArrowRight className="h-4 w-4 transition-transform duration-300 group-hover:translate-x-1" />
            </Link>
            <Link href="/auth/login" className="btn-secondary px-6 py-3">
              Sign In
            </Link>
          </div>
        </RevealOnScroll>
      </section>

      <PublicFooter />
    </div>
  );
}
