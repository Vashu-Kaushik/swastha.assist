import Link from 'next/link';
import React from 'react';
import { BrandLogo } from '@/components/BrandMark';

export function PublicFooter() {
  return (
    <footer className="border-t border-forest-muted bg-forest text-ivory">
      <div className="mx-auto max-w-editorial px-5 py-14 lg:px-10">
        <div className="grid grid-cols-1 gap-10 md:grid-cols-12">
          <div className="md:col-span-5">
            <BrandLogo variant="light" showTagline />
            <p className="mt-4 max-w-sm text-sm leading-relaxed text-ivory/75">
              A healthier life, thoughtfully personalized. Bridging evidence-based preventive
              habits with India’s traditional practices of yoga, balanced food, and daily rhythm.
            </p>
            <p className="mt-4 max-w-sm text-xs leading-relaxed text-ivory/60">
              Swastha Assist provides educational wellness tools only and does not replace
              qualified healthcare professionals. For emergencies in India, dial 112.
            </p>
          </div>

          <div className="md:col-span-2">
            <h3 className="text-xs font-semibold uppercase tracking-wider text-ivory/60">
              Platform
            </h3>
            <ul className="mt-4 space-y-2.5 text-sm text-ivory/85">
              <li><Link href="/#approach" className="hover:text-white">Our Approach</Link></li>
              <li><Link href="/#programs" className="hover:text-white">Wellness Programs</Link></li>
              <li><Link href="/library" className="hover:text-white">Health Library</Link></li>
              <li><Link href="/auth/register" className="hover:text-white">Get Started</Link></li>
            </ul>
          </div>

          <div className="md:col-span-2">
            <h3 className="text-xs font-semibold uppercase tracking-wider text-ivory/60">
              Wellness Pillars
            </h3>
            <ul className="mt-4 space-y-2.5 text-sm text-ivory/85">
              <li><Link href="/dashboard/routine" className="hover:text-white">Daily Routine</Link></li>
              <li><Link href="/dashboard/nutrition" className="hover:text-white">Indian Nutrition</Link></li>
              <li><Link href="/dashboard/fitness" className="hover:text-white">Fitness & Yoga</Link></li>
              <li><Link href="/dashboard/mental-wellness" className="hover:text-white">Mental Wellness</Link></li>
            </ul>
          </div>

          <div className="md:col-span-3">
            <h3 className="text-xs font-semibold uppercase tracking-wider text-ivory/60">
              Trust & Policies
            </h3>
            <ul className="mt-4 space-y-2.5 text-sm text-ivory/85">
              <li><Link href="/legal/privacy" className="hover:text-white">Privacy Policy</Link></li>
              <li><Link href="/legal/terms" className="hover:text-white">Terms of Use</Link></li>
              <li><Link href="/legal/medical-disclaimer" className="hover:text-white">Medical Disclaimer</Link></li>
              <li><Link href="/legal/accessibility" className="hover:text-white">Accessibility Statement</Link></li>
              <li><Link href="/legal/contact" className="hover:text-white">Contact & Support</Link></li>
            </ul>
            <div className="mt-4 space-y-1 text-xs text-ivory/70">
              <p className="font-semibold text-ivory/90">Vashu Kaushik</p>
              <p>
                <a href="tel:+918791201151" className="hover:text-white">+91 87912 01151</a>
              </p>
              <p>
                <a href="mailto:vashu.kaushik2004@gmail.com" className="break-all hover:text-white">
                  vashu.kaushik2004@gmail.com
                </a>
              </p>
            </div>
          </div>
        </div>

        <div className="mt-12 flex flex-col items-start justify-between gap-4 border-t border-ivory/15 pt-6 text-xs text-ivory/60 sm:flex-row sm:items-center">
          <p>© {new Date().getFullYear()} Swastha Assist. Demonstration & educational release.</p>
          <p>English &amp; हिंदी · IST (Asia/Kolkata) · Privacy-first architecture</p>
        </div>
      </div>
    </footer>
  );
}
